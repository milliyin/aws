# Exam-Day Runbook

Confirm prepared material is allowed. Open config, generated README, terminal/CloudShell, console, and report. Never use live AI, expose credentials, or claim unrun tests.

```bash
aws sts get-caller-identity --profile <PROFILE>
aws configure get region --profile <PROFILE>
cd AWS-Lab-Kit && python lab.py --help
```

If `lab.py` is absent, this documentation-only delivery has no implementation; use [MANUAL-DEPLOYMENT.md](MANUAL-DEPLOYMENT.md) and disclose that limitation.

## 60–90 minute sequence

1. Extract entities, keys, routes, validation, persistence, architecture, screenshots.
2. Choose the closest **supported** preset; change prefix/Region/fields/rules and only required modules.
3. Generate; inspect files and absence of disabled features.
4. Run local tests; label them local, not cloud.
5. Plan; verify security/cost; obtain deployment approval.
6. Deploy to confirmed account/Region; record real outputs.
7. Curl API, inspect database, then test frontend. Include success and rejection.
8. Inspect logs/stored data; capture real redacted screenshots.
9. Export standalone source/report and checksum.
10. Status/cleanup as instructed; preserve evidence/data if required.

**Same account:** approved existing resources only; unique prefix. **Fresh account:** expect missing roles/PassRole/public-hosting restrictions; prefer minimal serverless CRUD and identify exact missing permissions. Never weaken account controls.

For `AccessDenied`, record action, resource ARN, Region, request ID, and identity. Ask the authorized admin for that exact permission (for example `iam:PassRole` on one role). If blocked, provide local evidence and mark cloud tests **not run**.

Minimum proof: real healthy state; GET; valid persistent POST; rejected duplicate/invalid input; database record; frontend refresh; matching sanitized log; architecture/report matching reality.

```bash
python lab.py status <PROJECT>
python lab.py test
python lab.py export <PROJECT>
sha256sum output/<PROJECT>.zip
unzip -l output/<PROJECT>.zip | head -50
```

State limitations explicitly: unavailable credentials, unsupported feature, skipped concurrency test, HTTP-only site, unauthenticated API, or unverified model packaging.
