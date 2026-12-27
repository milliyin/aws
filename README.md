# AWS Lab Kit

Deterministic, local-first project builder for small AWS labs. It uses Python's standard library, validates every configuration server-side, assembles only enabled modules, and produces standalone source plus a reproducible ZIP. It never contacts AWS during generation or tests.

## Start

```bash
python lab.py test
python lab.py setup
python lab.py generate presets/serverless-crud.json
python lab.py export serverless-crud
python lab.py ui
```

Open `http://127.0.0.1:8765`. Generated files are in `output/<name>/`; the recommended first artifact is `output/serverless-crud.zip`.

## Capability matrix

| Capability | Status |
|---|---|
| Lambda/Python + DynamoDB CRUD | Generated with HTTP/REST API Gateway; AWS untested |
| Booking/cancellation room-night transactions | Generated with REST API Gateway; local concurrency model tested; AWS untested |
| Inventory conditional decrement | Generated; local contention tested; AWS untested |
| EC2 Express + DynamoDB | Reusable AL2023/EC2 workflow, boot updater, EIP, and S3 HTTP website generated; locally tested, AWS untested |
| S3 frontend | Express stack provisions a separate public-read website bucket; Lambda frontend remains manual |
| Search, billing/refunds, analytics, CSV export | Disabled and rejected |
| RDS, auth, files, SNS, SQS, prediction | Disabled and rejected |
| Cloud mutation | Guarded; core refuses automated deploy/cleanup without a verified deployment record |

Generated Lambda infrastructure creates protected DynamoDB table(s), Lambda, scoped IAM, and selective API Gateway routes with CORS. Artifact upload and public website hosting still require reviewed manual integration.

For Express, edit `presets/todo-express.json`, run one-time `./scripts/ec2-setup.sh <config>`, then each update is one edit plus `./ec2.sh <config>`. Both scripts support `--dry-run`; setup requires typing `CREATE-EC2`. The update command reboots the instance so the boot updater reads only `aws-lab/<project>/backend/current.zip`, validates/stages it, and retains the working release on failure. See `START-HERE.md` and `AWS-SETUP.md`.

No AWS credentials, package installs, external network calls, or live deployments were used. Python 3.13 is the generated Lambda runtime choice as of this implementation; verify current regional runtime availability before deployment.

After the separately maintained documentation is complete, create the master archive outside this directory with `python scripts/package_master.py ..\AWS-Lab-Kit-master.zip`. This command was provided but intentionally not run.
