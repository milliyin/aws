#!/usr/bin/env bash
set -euo pipefail

usage(){ echo "Usage: ./scripts/ec2-setup.sh <config.json> [--dry-run]"; }
[[ $# -ge 1 && $# -le 2 ]] || { usage; exit 2; }
CONFIG=$1; MODE=${2:-}; [[ -f "$CONFIG" ]] || { echo "Config not found: $CONFIG" >&2; exit 2; }
[[ -z "$MODE" || "$MODE" == "--dry-run" ]] || { usage; exit 2; }
readarray -t V < <(python3 - "$CONFIG" <<'PY'
import json,sys
x=json.load(open(sys.argv[1],encoding="utf-8"));print(x["name"]);print(x.get("region","us-east-1"));print(x.get("backend","lambda"))
PY
)
PROJECT=${V[0]}; REGION=${V[1]}; BACKEND=${V[2]}; STACK="aws-lab-ec2-$PROJECT"; PREFIX="aws-lab/$PROJECT/backend"
[[ "$BACKEND" == "express" ]] || { echo "Setup requires backend=express" >&2; exit 2; }
if [[ "$MODE" == "--dry-run" ]]; then
  echo "DRY RUN - NO AWS MUTATIONS"
  echo "Would create/reuse a private artifact bucket, upload $PREFIX/current.zip before deploying $STACK, then save non-secret state."
  exit 0
fi
command -v aws >/dev/null || { echo "AWS CLI is required" >&2; exit 2; }; command -v zip >/dev/null || { echo "zip is required" >&2; exit 2; }
export AWS_PAGER=""
ACCOUNT=$(aws sts get-caller-identity --query Account --output text --no-cli-pager)
ARN=$(aws sts get-caller-identity --query Arn --output text --no-cli-pager)
BUCKET="aws-lab-artifacts-$ACCOUNT-$REGION"
if aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" --no-cli-pager >/dev/null 2>&1; then
  SET_AZ=false
  SUBNET=$(aws cloudformation describe-stack-resource --stack-name "$STACK" --logical-resource-id PublicSubnet --region "$REGION" --query 'StackResourceDetail.PhysicalResourceId' --output text --no-cli-pager)
  AZ=$(aws ec2 describe-subnets --subnet-ids "$SUBNET" --region "$REGION" --query 'Subnets[0].AvailabilityZone' --output text --no-cli-pager)
else
  SET_AZ=true
  AZ=$(aws ec2 describe-instance-type-offerings --region "$REGION" --location-type availability-zone --filters Name=instance-type,Values=t3.micro --query 'sort_by(InstanceTypeOfferings,&Location)[0].Location' --output text --no-cli-pager)
fi
[[ -n "$AZ" && "$AZ" != "None" ]] || { echo "No t3.micro offering is available in $REGION" >&2; exit 2; }
echo "Identity: $ARN"; echo "Stack: $STACK"; echo "Availability Zone: $AZ"; echo "This creates billable EC2, Elastic IP, DynamoDB, S3, VPC, and IAM resources. Type CREATE-EC2 to continue:"
read -r CONFIRM; [[ "$CONFIRM" == "CREATE-EC2" ]] || { echo "Cancelled"; exit 1; }
python3 lab.py generate "$CONFIG" --overwrite
mkdir -p build .ec2-state; rm -f "build/$PROJECT-backend.zip"
(cd "output/$PROJECT/backend" && zip -q -r "../../../build/$PROJECT-backend.zip" app.js package.json)
if ! aws s3api head-bucket --bucket "$BUCKET" --no-cli-pager 2>/dev/null; then
  if [[ "$REGION" == "us-east-1" ]]; then aws s3api create-bucket --bucket "$BUCKET" --region "$REGION" --no-cli-pager; else aws s3api create-bucket --bucket "$BUCKET" --region "$REGION" --create-bucket-configuration "LocationConstraint=$REGION" --no-cli-pager; fi
fi
aws s3api put-public-access-block --bucket "$BUCKET" --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true --no-cli-pager
aws s3api put-bucket-versioning --bucket "$BUCKET" --versioning-configuration Status=Enabled --no-cli-pager
aws s3 cp "build/$PROJECT-backend.zip" "s3://$BUCKET/$PREFIX/current.zip" --region "$REGION" --sse AES256 --no-cli-pager
aws cloudformation validate-template --template-body "file://output/$PROJECT/infrastructure/template.yml" --region "$REGION" --no-cli-pager >/dev/null
aws cloudformation deploy --template-file "output/$PROJECT/infrastructure/template.yml" --stack-name "$STACK" --parameter-overrides ArtifactBucket="$BUCKET" ArtifactPrefix="$PREFIX" DeploymentAz="$AZ" SetDeploymentAz="$SET_AZ" --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset --region "$REGION" --no-cli-pager
python3 - "$PROJECT" "$REGION" "$STACK" "$BUCKET" "$PREFIX" <<'PY'
import json,pathlib,sys
project,region,stack,bucket,prefix=sys.argv[1:]
path=pathlib.Path(".ec2-state")/(project+".json")
path.write_text(json.dumps({"project":project,"region":region,"stack":stack,"artifactBucket":bucket,"artifactPrefix":prefix},indent=2)+"\n",encoding="utf-8")
print("Saved non-secret state:",path)
PY
echo "Initial infrastructure is ready. Publish/configure frontend and verify with: ./ec2.sh $CONFIG"
