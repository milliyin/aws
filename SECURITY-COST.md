# Security and Cost Guardrails

## Security rules

- Verify account/Region; no cloud mutation without authorization.
- Use SSO/profile, CloudShell identity, or roles. No credentials in source, public JS, ZIP, logs, screenshots, or reports.
- Least privilege: exact actions/resources/prefixes. Never use `AdministratorAccess` as a fix.
- Enforce authentication/ownership server-side; hiding controls is not authorization.
- Separate public site, private files, deployment artifacts, and model artifacts.
- Encrypt in transit. S3 website endpoints are HTTP only; never create browser mixed content.
- Validate server-side; calculate bills server-side; use conditional transactions for conflicts.
- Do not log tokens, secrets, full sensitive payloads, or personal data.
- Pickle/joblib can execute code: only trusted, allowlisted, checksum-verified admin artifacts.
- Preview destructive changes; preserve data by default; cleanup by exact stack/tag/resource.

| Risk | Control |
|---|---|
| Leaked credentials | roles/SSO, secret scan, redaction |
| Public API abuse | auth where required, validation, throttling/logs |
| Cross-user access | ownership checks and scoped S3 prefixes |
| Injection | no eval/exec; parameterized SQL; fixed tables/expressions |
| Duplicate booking/order | conditional transaction/idempotency key |
| Upload abuse | type/size/key validation; private bucket |
| CSV formula injection | neutralize cells starting `=`, `+`, `-`, `@` |
| Broad CORS | exact origin/method/header; no wildcard with credentials |
| Supply chain/model | locked versions/hashes; trusted matching artifact |
| Accidental deletion | preview/confirm/retain/export/unique prefix |

## Cost-first choices

Prefer Lambda, feature-compatible HTTP API, DynamoDB on-demand for small variable labs, short log retention, and only required hosting. REST API is justified for features such as API keys/usage plans, request validation, WAF integration, or private API. Avoid NAT Gateway, RDS, continuously running EC2, unattached Elastic IPs, and provisioned capacity unless required. Prices/free offers vary by account/Region/date; use AWS Pricing Calculator and console estimates.

| Resource | Cost trigger | Action |
|---|---|---|
| EC2/EBS | runtime; storage persists when stopped | smallest approved type; stop/delete; inspect volumes |
| NAT Gateway | hourly and data | avoid in basic public-subnet lab |
| RDS | instance/storage/backups/snapshots | opt-in only; inspect snapshots |
| Lambda/API | request/duration/memory/data | bound payload/runtime; choose needed API |
| DynamoDB | reads/writes/storage/backups | on-demand for low variable use; avoid scans |
| S3 | storage/requests/transfer | lifecycle temporary artifacts |
| CloudWatch | ingestion/storage/custom metrics | retention; avoid payload logging |
| IPv4/EIP | address usage may charge | release unused addresses |
| KMS/Secrets | keys/calls/secrets | include when required and estimated |

Before deploy: confirm budget/services/Region; inspect change set and retention; scan ZIP for secrets; ensure no NAT/RDS/public DB/global SSH; confirm public bucket/auth posture; apply `Project=<PREFIX>` and approved owner/environment tags. Budgets alert but do not inherently stop resources.

```bash
aws cloudformation list-stack-resources --stack-name <STACK> --region <REGION> --profile <PROFILE>
aws resourcegroupstaggingapi get-resources --tag-filters Key=Project,Values=<PREFIX> --region <REGION> --profile <PROFILE>
aws ec2 describe-volumes --filters Name=tag:Project,Values=<PREFIX> --region <REGION> --profile <PROFILE>
aws ec2 describe-addresses --region <REGION> --profile <PROFILE>
aws rds describe-db-instances --region <REGION> --profile <PROFILE>
```

Tag APIs omit some resources. Also inspect S3, logs, snapshots, ENIs, artifacts, and retained stack resources.

Use precise status words: **generated**, **planned**, **deployed**, **verified**, or **not tested**. CloudFormation acceptance is not completion; SNS publish is not email delivery; availability reads are not booking locks; local simulation is not a cloud concurrency test.

## Current status

No AWS credentials were used, no resources were changed, and no deliberate AWS charges occurred. The pre-existing toolkit implementation was not modified or cloud-tested by this documentation-only task; consult README.md and ACCEPTANCE.md for its recorded capabilities and local test status.
