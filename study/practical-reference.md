# AWS Practical Reference — Two-Sided A4

> Print at 9–10 pt, narrow margins, double-sided. Editable Markdown is authoritative; PDF tooling was not available/used. Verified **2026-12-27** against links below.

## SIDE A — Practical execution

### Safety and identity

```bash
aws sts get-caller-identity --profile <PROFILE>
aws configure get region --profile <PROFILE>
aws cloudformation validate-template --template-body file://<TEMPLATE> --region <REGION> --profile <PROFILE>
```

Never store keys. Confirm account, Region, permission, budget, prefix. Generate → local test → plan → approval → deploy → outputs → API → data → UI → logs → export → cleanup.

### Minimal serverless order

1. DynamoDB: exact String key; on-demand.
2. Lambda role: trust `lambda.amazonaws.com`; logs + exact data resources.
3. Lambda: matching runtime/architecture; handler at ZIP root; environment variables.
4. API Gateway: exact routes + proxy integration + Lambda invoke permission.
5. REST: CORS/`OPTIONS`, deploy stage. HTTP: configured CORS and stage.
6. Put actual invoke URL in frontend; deploy generated frontend only.

```bash
curl -i '<API_URL>/items'
curl -i -X POST '<API_URL>/items' -H 'content-type: application/json' -d '{"id":"p1","name":"Practice"}'
aws logs tail /aws/lambda/<FUNCTION> --since 10m --region <REGION> --profile <PROFILE>
```

Expected: create `201`; read/update `200`; invalid `400`; auth `401/403`; absent `404`; conflict `409`; unexpected `500`.

### EC2 network checklist

VPC → subnet → public IPv4 if approved → IGW attach → route `0.0.0.0/0` → subnet association → SG exact port/source → role/profile → matching AMI user data → systemd. SSH only `<YOUR_IP>/32` or SSM.

```bash
sudo cloud-init status --long
sudo systemctl status <SERVICE> --no-pager
sudo journalctl -u <SERVICE> -n 50 --no-pager
sudo ss -lntp
curl -i http://127.0.0.1:<PORT>/health
```

### Debug ladder

Identity/Region → stack event → role trust/policy/PassRole → route/stage/invoke permission → Lambda log/package → table key/env → CORS/preflight → browser mixed content/cache. Do not widen IAM/SG/public access as a shortcut.

### Evidence

Real architecture; resource list/status; IAM trust/scoped policy; API routes/stage; function config/log; table schema/item; curl success/rejection; frontend persistence; cleanup. Redact secrets/tokens/account identifiers as required.

---

## SIDE B — High-yield comparisons

| Need | Choose | Contrast |
|---|---|---|
| VM control | EC2 | Lambda is event/serverless |
| Containers | ECS; EKS for Kubernetes | Fargate supplies serverless compute |
| Object/block/shared file | S3 / EBS / EFS | S3 API objects; EBS AZ volume; EFS regional NFS |
| Relational/NoSQL | RDS/Aurora / DynamoDB | schema/joins vs key-value/document scale |
| Queue/fan-out | SQS / SNS | pull buffering vs push pub/sub |
| Metrics+logs/events | CloudWatch | CloudTrail records API activity; Config evaluates resource configuration |
| Stateful firewall | Security Group | NACL is stateless subnet control |
| Web exploits/DDoS | WAF / Shield | layer-7 rules vs DDoS protection |
| DNS/CDN | Route 53 / CloudFront | naming/routing vs edge caching |
| Users/workforce | Cognito / IAM Identity Center | app identities vs workforce access |
| Secrets/keys | Secrets Manager / KMS | rotation/storage vs cryptographic key control |
| Governance | Organizations/Control Tower | accounts/SCPs vs landing-zone orchestration |
| Migration discovery/transfer | Migration Evaluator, Application Discovery / DMS, DataSync, Snow Family | assess/discover vs DB, online files, offline data |

**Global:** IAM, Organizations, Route 53, CloudFront (edge network). **Regional design:** choose Region for compliance/latency/services/cost; use multiple AZs for high availability. Edge locations reduce delivery latency; they are not AZs.

**Shared responsibility:** AWS secures *of* cloud; customer secures *in* cloud. More managed services shift infrastructure work to AWS, never customer data/IAM/configuration responsibility.

**Well-Architected pillars:** Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, Sustainability. Prefer automation, least privilege, failure recovery tests, elastic/managed services, usage measurement, and efficient resources.

**Cost:** pay-as-you-go; Savings Plans/reservations for predictable eligible usage; Spot for interruption-tolerant workloads; right-size, scale, stop/delete, lifecycle storage, tag and budget. Pricing/free offers/support details change—verify current pages.

**Support:** Basic is included; paid plan names/features and response targets change. Verify current AWS Support comparison rather than memorizing old tiers.

### Timed mock lab: Community Equipment Loans (75 minutes)

Different from supplied presets. Build a serverless loan service: equipment `{id,name,total,available}`, loans `{loanid,itemid,student,due,status}`. Routes: list equipment, create loan, return loan. Creating a loan must atomically reject `available=0`; return must reject duplicate return and increment once. Plain frontend lists stock and has loan/return forms. No real student personal data.

| Minutes | Task |
|---:|---|
| 0–8 | requirements, keys, statuses, architecture, security assumptions |
| 8–18 | configure fields/modules/routes; generate and inspect |
| 18–28 | local tests: valid loan, no stock, duplicate return, invalid input |
| 28–35 | plan, identity/Region/budget/permission review |
| 35–52 | authorized deployment: DynamoDB, Lambda, HTTP API |
| 52–62 | wire frontend; CORS; persistence and refresh |
| 62–70 | logs, screenshots, negative test, actual outputs |
| 70–75 | report, ZIP/checksum, status/cleanup decision |

Practice once without AWS (mark cloud tests not run), then in an authorized lab account. Correct design uses conditional update or transaction—not read-then-write. Stop if toolkit cannot express this custom atomic logic; edit the documented customization hook and test it rather than claiming universal support.

## References

- https://docs.aws.amazon.com/whitepapers/latest/aws-overview/six-advantages-of-cloud-computing.html
- https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
- https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
- https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html
- https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html
- https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
- https://aws.amazon.com/premiumsupport/plans/
- Course context: https://skillbuilder.aws/learn/94T2BEN85A/aws-cloud-practitioner-essentials/8D79F3AVR7
