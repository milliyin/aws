# Troubleshooting

Use this order: **identity/Region → package → IAM → network → service → application → browser**. Never solve permission errors with administrator access.

```bash
aws sts get-caller-identity --profile <PROFILE>
aws configure list --profile <PROFILE>
aws cloudformation describe-stack-events --stack-name <STACK> --region <REGION> --profile <PROFILE> --max-items 20
aws logs tail /aws/lambda/<FUNCTION> --since 15m --region <REGION> --profile <PROFILE>
curl -i '<API_URL>/health'
```

| Symptom | Check | Safe fix |
|---|---|---|
| Wrong account/Region | STS, CLI config, console Region | select approved profile/Region; do not recreate blindly |
| Expired credentials | STS fails | `aws sso login --profile <PROFILE>` or restart CloudShell |
| `AccessDenied` | action/resource in error or CloudTrail | admin grants exact action/resource; inspect SCP/boundary |
| `iam:PassRole` | deployer and role ARN | exact approved role permission; verify role trust separately |
| Lambda cannot assume role | Trust relationships | principal `lambda.amazonaws.com` |
| API cannot invoke Lambda | Lambda Permissions | narrow `lambda:InvokeFunction` source ARN |
| CloudFormation rollback | first failing stack event | fix root event; preserve retained data |
| Stale output | stack outputs, browser Network, digest | replace endpoint; redeploy; hard-refresh |

## Lambda

- `Runtime.ImportModuleError`: handler mismatch, missing dependency, or extra ZIP parent. Handler file belongs at ZIP root.
- Native import/`Exec format`: rebuild for Lambda Linux, runtime, and selected `x86_64`/`arm64`, or use compatible layer/container.
- Timeout/OOM: inspect duration/max memory, bound work, optimize, then tune deliberately.
- 502/malformed proxy: integer `statusCode`, string `body`, headers; normalize REST v1/HTTP v2 events.
- Decimal JSON error: deliberate conversion; use integer minor units/exact decimal for money.

```bash
aws lambda get-function-configuration --function-name <FUNCTION> --region <REGION> --profile <PROFILE>
unzip -l output/<PROJECT>/backend.zip | head -40
```

## API and browser

- `403 Missing Authentication Token`: wrong stage/path/method, undeployed REST stage, or authorization.
- `404`: absent route or record—inspect logs.
- `502`: integration exception or malformed response—inspect Lambda logs.
- CORS: send preflight with Origin. HTTP API CORS is gateway-managed; REST proxy generally needs `OPTIONS` and backend headers.
- Mixed content: HTTPS cannot call plain HTTP. Use compatible HTTPS services or an approved all-HTTP nonsensitive classroom design.

## DynamoDB

`ValidationException` usually means key name/type mismatch. Compare `describe-table` with code. `ResourceNotFoundException` often means wrong Region/table env. Transaction cancellation can be expected `409`; inspect condition failures safely. Paginate with `LastEvaluatedKey`. Query requires key condition; scans are limited/costly.

## S3

For `AccessDenied`, separate identity policy, bucket policy, ownership, KMS, and Block Public Access. Never disable account-wide protection. Object names are case-sensitive. Use website endpoint for hosting, not REST/object URL. Private objects require roles/presigned URLs; expiry, Region, and signed headers must match.

```bash
aws s3api get-public-access-block --bucket <SITE_BUCKET> --profile <PROFILE>
aws s3api get-bucket-website --bucket <SITE_BUCKET> --profile <PROFILE>
```

## EC2/network

Verify running state, public IP, subnet setting, attached IGW, `0.0.0.0/0` route and association, SG source/port, and NACL. Then:

```bash
sudo cloud-init status --long
sudo tail -n 200 /var/log/cloud-init-output.log
sudo systemctl status <SERVICE> --no-pager
sudo journalctl -u <SERVICE> -n 100 --no-pager
sudo ss -lntp
curl -i http://127.0.0.1:<PORT>/health
```

Local success plus remote failure suggests localhost binding or network controls. Package failure may mean wrong OS package manager/no egress/DNS. Stop/start may change public IP.

## Optional services

- Cognito: callback URL must exactly match; verify issuer Region, JWKS/signature, expiry, token use, and client/audience.
- SNS: email subscription must be confirmed; API acceptance is not delivery.
- SQS: duplicates are normal; extend visibility and make processing idempotent; delete only after success.
- RDS: private routes, app-SG-to-DB-SG rule, port, DNS, secret, TLS, and connections. Never make it public as a shortcut.
- Prediction: fixed key, S3 permission, trusted SHA-256, compatible library/runtime, exact feature order/types, memory. Never load an untrusted pickle to inspect it.

## Partial deployment and cleanup

Read stack events and actual outputs. Stack deletion may fail on non-empty buckets, deletion protection, or dependencies. Retained buckets/tables/logs/snapshots/EIPs/volumes may keep costing. Inventory by stack/tags, but do not delete by name substring or touch shared resources.
