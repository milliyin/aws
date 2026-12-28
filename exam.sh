#!/usr/bin/env bash
set -euo pipefail

usage(){
  echo "Usage: ./exam.sh <config.json> [--deploy]"
  echo "Without --deploy: generate, test, plan and package locally."
  echo "With --deploy: also create/update the AWS backend after confirmation."
}

[[ $# -ge 1 ]] || { usage; exit 2; }
CONFIG=$1
MODE=${2:-}
[[ -f "$CONFIG" ]] || { echo "Config not found: $CONFIG" >&2; exit 2; }
[[ -z "$MODE" || "$MODE" == "--deploy" ]] || { usage; exit 2; }

readarray -t VALUES < <(python3 - "$CONFIG" <<'PY'
import json,sys
with open(sys.argv[1],encoding="utf-8") as f: data=json.load(f)
print(data["name"])
print(data.get("region","us-east-1"))
print(data.get("resource","items"))
PY
)
PROJECT=${VALUES[0]}
REGION=${VALUES[1]}
RESOURCE=${VALUES[2]}
STACK="aws-lab-$PROJECT"

echo "Project:  $PROJECT"
echo "Region:   $REGION"
echo "Resource: /$RESOURCE"
python3 lab.py generate "$CONFIG" --overwrite
python3 lab.py test
python3 lab.py plan "$PROJECT"
python3 lab.py export "$PROJECT"

if [[ "$MODE" != "--deploy" ]]; then
  echo "Prepared locally. Deploy later with: ./exam.sh $CONFIG --deploy"
  exit 0
fi

command -v aws >/dev/null || { echo "AWS CLI is required" >&2; exit 2; }
export AWS_PAGER=""
ACCOUNT=$(aws sts get-caller-identity --query Account --output text --no-cli-pager)
ARN=$(aws sts get-caller-identity --query Arn --output text --no-cli-pager)
BUCKET="aws-lab-artifacts-$ACCOUNT-$REGION"
STAMP=$(date -u +%Y%m%d%H%M%S)
KEY="aws-lab/$PROJECT/backend-$STAMP.zip"

echo "AWS identity: $ARN"
echo "Stack:        $STACK"
echo "Bucket:       $BUCKET"
echo "This creates or updates billable AWS resources. Type DEPLOY to continue:"
read -r CONFIRM
[[ "$CONFIRM" == "DEPLOY" ]] || { echo "Cancelled"; exit 1; }

mkdir -p build
python3 - "$PROJECT" <<'PY'
import pathlib,sys,zipfile
project=sys.argv[1]
source=pathlib.Path("output")/project/"backend"/"app.py"
target=pathlib.Path("build")/(project+"-backend.zip")
with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z: z.write(source,"app.py")
print(target)
PY

if ! aws s3api head-bucket --bucket "$BUCKET" --no-cli-pager 2>/dev/null; then
  if [[ "$REGION" == "us-east-1" ]]; then
    aws s3api create-bucket --bucket "$BUCKET" --region "$REGION" --no-cli-pager
  else
    aws s3api create-bucket --bucket "$BUCKET" --region "$REGION" --create-bucket-configuration "LocationConstraint=$REGION" --no-cli-pager
  fi
fi
aws s3api put-public-access-block --bucket "$BUCKET" --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true --no-cli-pager
aws s3api put-bucket-versioning --bucket "$BUCKET" --versioning-configuration Status=Enabled --no-cli-pager
aws s3 cp "build/$PROJECT-backend.zip" "s3://$BUCKET/$KEY" --region "$REGION" --sse AES256 --no-cli-pager
aws cloudformation validate-template --template-body "file://output/$PROJECT/infrastructure/template.yml" --region "$REGION" --no-cli-pager >/dev/null
aws cloudformation deploy --template-file "output/$PROJECT/infrastructure/template.yml" --stack-name "$STACK" --parameter-overrides ArtifactBucket="$BUCKET" ArtifactKey="$KEY" --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset --region "$REGION" --no-cli-pager

API_URL=$(aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' --output text --no-cli-pager)
export API_URL PROJECT
python3 - <<'PY'
import os,pathlib,time
p=pathlib.Path("output")/os.environ["PROJECT"]/"frontend"/"config.js"
p.write_text('window.APP={api:%r,version:%r};\n'%(os.environ["API_URL"],str(int(time.time()))),encoding="utf-8")
PY
python3 - "$PROJECT" <<'PY'
import pathlib,sys,zipfile
project=sys.argv[1]
root=pathlib.Path("output")/project/"frontend"
target=pathlib.Path("output")/project/(project+"-frontend.zip")
with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
    for name in ("index.html","style.css","script.js","config.js"): z.write(root/name,name)
print(target)
PY

echo "Testing $API_URL/$RESOURCE"
curl --fail --show-error --silent "$API_URL/$RESOURCE"
echo
echo "DEPLOYMENT READY"
echo "API:      $API_URL"
FRONTEND_ZIP=$(realpath "output/$PROJECT/$PROJECT-frontend.zip")
echo "Frontend ZIP: $FRONTEND_ZIP"
echo "Download: CloudShell Actions > Download file > paste the Frontend ZIP path above."
echo "Then: Amplify > Create new app > Deploy without Git > upload that ZIP."
