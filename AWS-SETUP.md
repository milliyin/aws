# AWS Setup Guide

> Documentation only: these are future authorized actions. No AWS changes were made. Console labels can change. Official sources were checked **2026-12-27**.

## One-page checklist

- [ ] Confirm prepared files and automation are allowed.
- [ ] Record `<PROFILE>`, `<REGION>`, `<ACCOUNT_ID>`, `<PREFIX>`, and budget.
- [ ] Decide: prepared account or fresh temporary account.
- [ ] Confirm AWS CLI/CloudShell and an approved existing role.
- [ ] Run `aws sts get-caller-identity --profile <PROFILE>`; check account and Region.
- [ ] Generate locally, inspect the plan, then obtain authorization before deploy.
- [ ] Upload generated artifacts only—not the master kit or secrets.
- [ ] Verify API, persistence, frontend, logs, and one negative case.
- [ ] Capture real, redacted screenshots; export; stop/delete approved resources.

## 1. Replacements and prerequisites

| Placeholder | Example only | Source |
|---|---|---|
| `<PROFILE>` | `lab` | approved CLI/SSO profile; omit in CloudShell |
| `<REGION>` | `us-east-1` | instructor-approved Region |
| `<ACCOUNT_ID>` | `123456789012` | STS command below |
| `<PREFIX>` / `<STACK>` | `ali-todo-01` | unique project name |
| `<TABLE>` / `<FUNCTION>` | generated names | stack outputs |
| `<API_ID>` / `<STAGE>` | actual values | API Gateway |
| `<API_URL>` | actual invoke URL | stack output |
| `<ROLE_ARN>` | actual ARN | IAM role summary |
| `<SITE_BUCKET>` | globally unique | stack output |
| `<PUBLIC_IP>` / `<PORT>` | actual values | EC2/application |

Fresh accounts may lack roles, quotas, and public-hosting permission. In a prepared account, reuse only explicitly approved resources and unique names. Prefer CloudShell identity or IAM Identity Center; never paste keys into code.

```powershell
aws --version
python --version
aws sts get-caller-identity --profile <PROFILE>
aws configure get region --profile <PROFILE>
aws configure list --profile <PROFILE>
```

For SSO: `aws configure sso --profile <PROFILE>` then `aws sso login --profile <PROFILE>`.

## 2. Generator and CloudShell

The generator pre-existed this documentation-only change. Use these commands with the current `lab.py`, `builder/`, and configs; consult `README.md` and `ACCEPTANCE.md` for supported capabilities and recorded tests:

```bash
cd AWS-Lab-Kit
test -f lab.py && test -d builder || { echo "Implementation absent"; exit 1; }
python lab.py --help
python lab.py setup
python lab.py generate config/app.json
python lab.py plan <PROJECT>
```

To use CloudShell: zip the kit locally; in the console choose the **CloudShell** icon → **Actions** → **Upload file** → upload `AWS-Lab-Kit.zip`:

```bash
mkdir -p ~/aws-lab && cd ~/aws-lab
unzip -q ~/AWS-Lab-Kit.zip
cd AWS-Lab-Kit
find . -maxdepth 2 -type f | sort | head -50
python lab.py --help
```

Optional approved private backup:

```bash
aws s3 cp AWS-Lab-Kit.zip s3://<ARTIFACT_BUCKET>/kit/AWS-Lab-Kit.zip --sse AES256 --region <REGION> --profile <PROFILE>
```

Config belongs in `config/app.json`; standalone projects in `output/<PROJECT>/`. Text such as `Generated output/todo` is an example, not evidence of a run.

## 3. Fastest authorized path

```bash
python lab.py generate config/app.json
python lab.py plan <PROJECT>              # should not mutate AWS
aws sts get-caller-identity --profile <PROFILE>
# Review resources/costs and obtain approval. Automated AWS mutation is
# intentionally disabled in this supported core; use the reviewed template
# and manual commands below.
python lab.py status <PROJECT>
python lab.py test
python lab.py export <PROJECT>
aws cloudformation describe-stacks --stack-name <STACK> --region <REGION> --profile <PROFILE> --query 'Stacks[0].Outputs' --output table
curl -i '<API_URL>/items'
```

Generation is not deployment. Claim success only after actual state, endpoint, datastore, and logs are verified.

## 4. Console fallback, service by service

### IAM

**IAM → Roles → Create role → AWS service → Lambda**. Name `<PREFIX>-lambda-role`. Trust principal: `lambda.amazonaws.com`. Add logging and a narrow policy (replace all placeholders):

```json
{"Version":"2012-10-17","Statement":[
 {"Effect":"Allow","Action":["dynamodb:GetItem","dynamodb:PutItem","dynamodb:UpdateItem","dynamodb:DeleteItem","dynamodb:Query","dynamodb:Scan","dynamodb:TransactWriteItems"],"Resource":["arn:aws:dynamodb:<REGION>:<ACCOUNT_ID>:table/<TABLE>","arn:aws:dynamodb:<REGION>:<ACCOUNT_ID>:table/<TABLE>/index/*"]},
 {"Effect":"Allow","Action":["logs:CreateLogGroup","logs:CreateLogStream","logs:PutLogEvents"],"Resource":"arn:aws:logs:<REGION>:<ACCOUNT_ID>:*"}
]}
```

API Gateway's Lambda resource permission differs from the execution role:

```bash
aws lambda add-permission --function-name <FUNCTION> --statement-id apigw-<PREFIX> --action lambda:InvokeFunction --principal apigateway.amazonaws.com --source-arn 'arn:aws:execute-api:<REGION>:<ACCOUNT_ID>:<API_ID>/*/*/*' --region <REGION> --profile <PROFILE>
```

For EC2 choose trusted service **EC2**, attach scoped policies, and associate its instance profile. CloudFormation-created IAM needs reviewed `CAPABILITY_IAM` or `CAPABILITY_NAMED_IAM`; use of an existing role may need exact `iam:PassRole`.

### DynamoDB

**DynamoDB → Tables → Create table**. Simple CRUD: partition key `id` (String), on-demand capacity. Guest-house exact schema: `Bookings` key `BookingID` (String); `RoomReservations` partition `RoomID` (String), sort `StayDate` (String). Set Lambda `TABLE_NAME=<TABLE>`. A booking availability read is not race protection; use conditional transactional writes.

```bash
aws dynamodb describe-table --table-name <TABLE> --region <REGION> --profile <PROFILE>
aws dynamodb scan --table-name <TABLE> --max-items 5 --region <REGION> --profile <PROFILE>
```

### Lambda

**Lambda → Functions → Create function → Author from scratch**. Choose the runtime and architecture tested by the package. AWS currently documents identifiers including Python 3.14 and Node.js 24, but do not blindly choose the newest. Select the role. Upload a ZIP created from `output/<PROJECT>/backend/` with `app.py` at ZIP root—not the kit. Upload that ZIP to the approved private artifact bucket and pass its bucket/key to the generated template. Set the generated handler (for example `app.lambda_handler`), begin around 256 MB/15 seconds, set generated environment variables, then **Deploy**.

```bash
(cd output/<PROJECT>/backend && zip -r ../backend.zip .)\nunzip -l output/<PROJECT>/backend.zip | head
aws lambda update-function-code --function-name <FUNCTION> --zip-file fileb://output/<PROJECT>/backend.zip --region <REGION> --profile <PROFILE>
printf '%s' '{"version":"2.0","rawPath":"/items","requestContext":{"http":{"method":"GET"}},"body":null}' > /tmp/lab-event.json
aws lambda invoke --function-name <FUNCTION> --payload fileb:///tmp/lab-event.json --cli-binary-format raw-in-base64-out response.json --region <REGION> --profile <PROFILE>
cat response.json
aws logs tail /aws/lambda/<FUNCTION> --since 10m --region <REGION> --profile <PROFILE>
```

### API Gateway

**REST v1:** **API Gateway → Create API → REST API → Build**; create resources/methods, choose Lambda proxy integration, create CORS/`OPTIONS`, then **Deploy API** to `<STAGE>`. Redeploy after changes.

**HTTP v2:** **Create API → HTTP API → Build**; add routes and Lambda integration, configure CORS, then use `$default` auto-deploy or an explicit stage. Configured HTTP API CORS answers preflight and may replace backend CORS headers.

```bash
curl -i '<API_URL>/items'
curl -i -X POST '<API_URL>/items' -H 'Content-Type: application/json' -d '{"id":"demo-1","name":"Practice"}'
curl -i -X OPTIONS '<API_URL>/items' -H 'Origin: https://<FRONTEND_HOST>' -H 'Access-Control-Request-Method: POST'
```

Expected when implemented: `201` create, `200` read, `400` invalid, `404` absent, `409` conflict.

### VPC and EC2

For the generated Express path, use `./scripts/ec2-setup.sh <config>` once and `./ec2.sh <config>` for updates. Setup uploads the initial fixed artifact **before** CloudFormation launches the instance. The stack creates only a VPC, public subnet/route/IGW, port-8080 security group, AL2023 SSM-resolved instance, EIP, protected DynamoDB table, scoped instance profile, and separate S3 website bucket. Boot runs a persistent oneshot updater before the app service; a failed download/install/validation never switches the `current` symlink. No SSH or static credentials are configured.

Cleanup is deliberately manual: first run `aws cloudformation list-stack-resources --stack-name aws-lab-ec2-<PROJECT>`. DynamoDB and website bucket have retention/deletion safeguards; disable table deletion protection and empty retained buckets only after explicit data/cost review, then delete the exact stack. Never script broad bucket or role deletion.

**VPC → Create VPC → VPC only**, CIDR `10.0.0.0/16`; **Subnets → Create**, `10.0.1.0/24`; enable public IPv4 only for an approved lab. Create/attach an Internet Gateway. Add route `0.0.0.0/0` to it and associate the subnet. Security group: app port only from required clients; SSH only from `<YOUR_PUBLIC_IP>/32`, or use approved SSM—never global SSH.

**EC2 → Launch instance**: approved current AMI/type, subnet, public IP if needed, SG, instance profile, and generated OS-matching user data. Ubuntu uses `apt`; Amazon Linux uses `dnf`/`yum`.

```bash
sudo cloud-init status --wait
sudo tail -n 200 /var/log/cloud-init-output.log
sudo systemctl status <SERVICE> --no-pager
sudo journalctl -u <SERVICE> -n 100 --no-pager
curl -i http://127.0.0.1:<PORT>/health
sudo ss -lntp
```

The service must listen on `0.0.0.0`. Test `http://<PUBLIC_IP>:<PORT>/health`. Stop/start may change the public IP; update/redeploy frontend. HTTPS pages cannot call plain HTTP APIs.

### S3 and Amplify

Upload only generated `index.html`, `style.css`, `script.js`, and config. **S3 → bucket → Properties → Static website hosting → Enable**, index `index.html`; use the website endpoint, not object URL. Public read requires deliberate bucket-level settings and policy; never disable account-wide controls. S3 website endpoints are HTTP only.

```bash
aws s3 sync output/<PROJECT>/frontend/ s3://<SITE_BUCKET>/ --delete --region <REGION> --profile <PROFILE>
aws s3api get-bucket-website --bucket <SITE_BUCKET> --region <REGION> --profile <PROFILE>
```

For HTTPS use Amplify Hosting or private S3 + CloudFront OAC. For Amplify manual deploy, zip frontend **contents at ZIP root**, then **Amplify → Create new app → Deploy without Git → upload ZIP → Save and deploy**. Private data/models use a separate private bucket and roles or short-lived presigned URLs.

### Optional services

- **Cognito:** User Pool, public client without secret, exact callback/logout URLs, authorization code + PKCE; validate issuer/signature/expiry/token use/audience server-side.
- **SNS:** create topic/email subscription and confirm email. Publish acceptance is not delivery proof.
- **SQS:** visibility timeout exceeds processing; delete after success; handle duplicates/idempotency; optional DLQ.
- **RDS PostgreSQL:** private multi-AZ subnets, DB subnet group, app-SG-to-DB-SG port 5432, approved secret storage, no public access; provision only with cost approval.
- **Prediction:** trusted private object, fixed configured key, checksum, matching framework/runtime. Never load anonymous pickle/joblib; deserialization executes code. EC2 suits larger dependencies.

## 5. Change map

| Change | Edit | Redeploy/check |
|---|---|---|
| API endpoint | generated frontend config | frontend/cache/CORS |
| Table name | Lambda env and IAM ARN | function/policy |
| Fields/routes | config then regenerate | backend, API, tests, frontend |
| Billing rules | structured server config | backend tests; never trust browser totals |
| Backend | config | infrastructure/package/endpoint |
| Module | config | routes/resources/IAM; preserve data |
| EC2 IP | frontend endpoint | frontend; consider approved stable endpoint |

## 6. End-to-end checks

Confirm identity/Region; stack `CREATE_COMPLETE` or `UPDATE_COMPLETE`; health/list curl; valid create persists; duplicate/malformed request rejects; table contains item; CloudWatch has sanitized request log; frontend survives reload; DevTools shows correct URL/status/CORS; private buckets deny anonymous listing. Booking tests: reject same-room overlap, permit another room and checkout-day turnover.

## 7. Update, backup, recovery, cleanup

Stop EC2 via **Instance state → Stop** (EBS can still cost). Read its new IP after restart. Redeploy Lambda ZIP and REST stage as applicable; sync frontend and hard-refresh. Preview obsolete resources; retain/export data before module removal.

```bash
sha256sum AWS-Lab-Kit.zip output/<PROJECT>.zip
aws s3 cp output/<PROJECT>.zip s3://<ARTIFACT_BUCKET>/exports/ --sse AES256 --region <REGION> --profile <PROFILE>
aws cloudformation list-stack-resources --stack-name <STACK> --region <REGION> --profile <PROFILE>
```

A fresh account needs account-specific roles/ARNs/buckets recreated. Before deleting a named stack, list its resources. Non-empty/retained S3, RDS snapshots, logs, IPv4/EIPs, NAT gateways, and EBS can survive and cost money. Never delete shared roles or unrelated buckets.

## Lab-day screenshot list

Identity (redacted), architecture, stack resources/status, role trust/policy, API routes/stage, Lambda config/test/log, table schema/item, website endpoint/UI, success and rejection response, status/cleanup. Never fabricate screenshots.

## Official references (verified 2026-12-27)

- https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html
- https://docs.aws.amazon.com/lambda/latest/dg/configuration-function-zip.html
- https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html
- https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-cors.html
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html
- https://docs.aws.amazon.com/AWSCloudFormation/latest/APIReference/API_CreateStack.html
- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html
- https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transactions.html
