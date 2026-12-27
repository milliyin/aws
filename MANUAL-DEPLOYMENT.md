# Manual Deployment Quick Recipes

No AWS action was performed. Replace placeholders from [AWS-SETUP.md](AWS-SETUP.md), confirm authorization/cost, and use generated files only.

## Serverless

1. Create on-demand DynamoDB `<TABLE>` with String key `id` (or exact generated schema).
2. Create Lambda role trusted by `lambda.amazonaws.com`; grant logs and scoped table permissions.
3. Lambda → **Create function**; matching runtime/architecture; zip `output/<PROJECT>/backend/` with `app.py` at ZIP root, upload that artifact to the approved private deployment bucket, and configure the generated template parameters; set handler and `TABLE_NAME`; **Deploy**.
4. API Gateway: create configured REST or HTTP API; add only generated routes and Lambda proxy integration.
5. REST: `OPTIONS`, backend CORS, deploy stage. HTTP: gateway CORS and stage/auto-deploy.
6. Put actual invoke URL in generated frontend; upload only generated frontend files.

```bash
aws sts get-caller-identity --profile <PROFILE>
aws dynamodb describe-table --table-name <TABLE> --region <REGION> --profile <PROFILE>
curl -i '<API_URL>/items'
curl -i -X POST '<API_URL>/items' -H 'content-type: application/json' -d '{"id":"practice-1","name":"Practice"}'
aws logs tail /aws/lambda/<FUNCTION> --since 10m --region <REGION> --profile <PROFILE>
```

## EC2

Create VPC `10.0.0.0/16`, public subnet `10.0.1.0/24`, IGW, default route, scoped SG, approved current AMI/type, generated OS-matching user data, and scoped instance profile. Upload `output/<PROJECT>/backend/` through an approved private path.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now <SERVICE>
sudo systemctl status <SERVICE> --no-pager
curl -i http://127.0.0.1:<PORT>/health
```

Then test `http://<PUBLIC_IP>:<PORT>/health`. Do not combine HTTPS frontend with HTTP backend.

## Hosting

**S3 classroom HTTP:** enable static hosting/index, deliberate scoped public read, sync generated frontend, use website endpoint. **Amplify HTTPS:** zip frontend contents at root → **Deploy without Git**. **Private S3 + CloudFront:** OAC, no public bucket.

```bash
(cd output/<PROJECT>/frontend && zip -r ../frontend.zip .)
aws s3 sync output/<PROJECT>/frontend s3://<SITE_BUCKET>/ --delete --region <REGION> --profile <PROFILE>
```

## CloudFormation alternative

```bash
aws cloudformation validate-template --template-body file://output/<PROJECT>/infrastructure/template.yml --region <REGION> --profile <PROFILE>
aws s3 cp output/<PROJECT>/backend.zip s3://<ARTIFACT_BUCKET>/<PREFIX>/backend.zip --region <REGION> --profile <PROFILE>
aws cloudformation deploy --template-file output/<PROJECT>/infrastructure/template.yml --stack-name <STACK> --parameter-overrides ArtifactBucket=<ARTIFACT_BUCKET> ArtifactKey=<PREFIX>/backend.zip --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset --region <REGION> --profile <PROFILE>
aws cloudformation describe-stacks --stack-name <STACK> --query 'Stacks[0].Outputs' --region <REGION> --profile <PROFILE>
```

Use `CAPABILITY_NAMED_IAM` only for reviewed named IAM resources. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) and [SECURITY-COST.md](SECURITY-COST.md).
