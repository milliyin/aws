#!/usr/bin/env bash
set -euo pipefail

usage(){ echo "Usage: ./ec2.sh <config.json> [--dry-run]"; }
[[ $# -ge 1 && $# -le 2 ]] || { usage; exit 2; }
CONFIG=$1; MODE=${2:-}
[[ -f "$CONFIG" ]] || { echo "Config not found: $CONFIG" >&2; exit 2; }
[[ -z "$MODE" || "$MODE" == "--dry-run" ]] || { usage; exit 2; }
readarray -t V < <(python3 - "$CONFIG" <<'PY'
import json,sys
x=json.load(open(sys.argv[1],encoding="utf-8"));print(x["name"]);print(x.get("region","us-east-1"));print(x.get("backend","lambda"))
PY
)
PROJECT=${V[0]}; REGION=${V[1]}; BACKEND=${V[2]}; STATE=".ec2-state/$PROJECT.json"
[[ "$BACKEND" == "express" ]] || { echo "EC2 workflow requires backend=express" >&2; exit 2; }

if [[ "$MODE" == "--dry-run" ]]; then
  echo "DRY RUN - NO AWS MUTATIONS"
  echo "Would generate $PROJECT, package backend, upload current.zip, sync frontend, start EC2 if stopped, and verify health."
  exit 0
fi
command -v aws >/dev/null || { echo "AWS CLI is required" >&2; exit 2; }
command -v zip >/dev/null || { echo "zip is required" >&2; exit 2; }
[[ -f "$STATE" ]] || { echo "Run ./scripts/ec2-setup.sh $CONFIG first" >&2; exit 2; }
export AWS_PAGER=""
readarray -t S < <(python3 - "$STATE" <<'PY'
import json,sys
x=json.load(open(sys.argv[1],encoding="utf-8"));print(x["stack"]);print(x["artifactBucket"]);print(x["artifactPrefix"])
PY
)
STACK=${S[0]}; BUCKET=${S[1]}; PREFIX=${S[2]}
python3 lab.py generate "$CONFIG" --overwrite
mkdir -p build
rm -f "build/$PROJECT-backend.zip"
(cd "output/$PROJECT/backend" && zip -q -r "../../../build/$PROJECT-backend.zip" app.js package.json)
aws s3 cp "build/$PROJECT-backend.zip" "s3://$BUCKET/$PREFIX/current.zip" --region "$REGION" --sse AES256 --no-cli-pager
readarray -t O < <(aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" --query 'Stacks[0].Outputs[].[OutputKey,OutputValue]' --output text --no-cli-pager | python3 -c 'import sys;d=dict(x.rstrip().split("\t",1) for x in sys.stdin if "\t" in x);print(d["InstanceId"]);print(d["ApiUrl"]);print(d["WebsiteBucket"]);print(d["WebsiteUrl"])')
INSTANCE=${O[0]}; API=${O[1]}; SITE=${O[2]}; WEBSITE=${O[3]}
export API PROJECT
python3 - <<'PY'
import os,pathlib,time
p=pathlib.Path("output")/os.environ["PROJECT"]/"frontend"/"config.js"
p.write_text('window.APP={api:%s,version:%s};\n'%(repr(os.environ["API"]),repr(str(int(time.time())))),encoding="utf-8")
PY
aws s3 sync "output/$PROJECT/frontend/" "s3://$SITE/" --delete --cache-control "no-cache, no-store, must-revalidate" --region "$REGION" --no-cli-pager
STATE_NOW=$(aws ec2 describe-instances --instance-ids "$INSTANCE" --region "$REGION" --query 'Reservations[0].Instances[0].State.Name' --output text --no-cli-pager)
if [[ "$STATE_NOW" == "stopping" ]]; then aws ec2 wait instance-stopped --instance-ids "$INSTANCE" --region "$REGION" --no-cli-pager; STATE_NOW=stopped; fi
if [[ "$STATE_NOW" == "stopped" ]]; then aws ec2 start-instances --instance-ids "$INSTANCE" --region "$REGION" --no-cli-pager >/dev/null; fi
aws ec2 wait instance-running --instance-ids "$INSTANCE" --region "$REGION" --no-cli-pager
aws ec2 reboot-instances --instance-ids "$INSTANCE" --region "$REGION" --no-cli-pager
for _ in $(seq 1 40); do curl --fail --silent --show-error --connect-timeout 3 "$API/health" && { echo; echo "Website: $WEBSITE"; exit 0; }; sleep 5; done
echo "Health check failed: $API/health" >&2
if aws ssm wait instance-online --instance-ids "$INSTANCE" --region "$REGION" --no-cli-pager 2>/dev/null; then
  COMMAND=$(aws ssm send-command --instance-ids "$INSTANCE" --document-name AWS-RunShellScript --parameters 'commands=["systemctl status labapp-update.service labapp.service --no-pager || true","journalctl -u labapp-update.service -u labapp.service -n 120 --no-pager || true"]' --region "$REGION" --query 'Command.CommandId' --output text --no-cli-pager)
  aws ssm wait command-executed --command-id "$COMMAND" --instance-id "$INSTANCE" --region "$REGION" --no-cli-pager 2>/dev/null || true
  aws ssm get-command-invocation --command-id "$COMMAND" --instance-id "$INSTANCE" --region "$REGION" --query '{Output:StandardOutputContent,Error:StandardErrorContent}' --output json --no-cli-pager >&2 || true
else
  echo "Session Manager is not online yet. Check EC2 console output and retry after the role update propagates." >&2
fi
exit 1
