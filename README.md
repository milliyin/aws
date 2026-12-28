# AWS Lab Kit

AWS Lab Kit is a deterministic CloudShell-friendly generator for small university AWS practicals. It creates plain HTML/CSS/JavaScript frontends and validated CRUD backends without live AI, external code generation, or frontend build tools.

The intended exam workflow is:

```text
Answer wizard questions -> run one deployment command -> open the existing website
```

## Tested architectures

| Lab requirement | Architecture | AWS status |
|---|---|---|
| Serverless/Lambda | Amplify HTTPS -> API Gateway HTTP API -> Python Lambda -> DynamoDB | Tested end to end |
| EC2/Node.js | S3 HTTP website -> EC2 Express on port 8080 -> DynamoDB | Tested end to end |

The EC2 environment uses a custom VPC, public subnet, Internet Gateway, route table, security group, Elastic IP, private S3 backend artifact, instance role, `systemd`, and boot-time updates. SSH is unnecessary; prefer Session Manager.

## Initial CloudShell setup

```bash
git clone https://github.com/milliyin/aws.git
cd aws
chmod +x exam.sh ec2.sh scripts/ec2-setup.sh
python lab.py test
```

For an existing checkout:

```bash
cd ~/aws
git restore exam.sh ec2.sh scripts/ec2-setup.sh
git pull
chmod +x exam.sh ec2.sh scripts/ec2-setup.sh
```

Generation and tests do not contact AWS. Deployment commands show a confirmation before creating resources. Use an authorized non-root role where possible, confirm the Region, and review possible charges.

## No-editor configuration wizard

Run entirely inside AWS CloudShell:

```bash
python wizard.py
```

The wizard asks:

| Prompt | Meaning | Example |
|---|---|---|
| Architecture | Backend platform | `lambda` or `ec2` |
| Application title | Heading shown on the webpage | `Cinema Booking System` |
| Resource route | Plural lowercase API path | `bookings` |
| Identifier key | Unique database key, no spaces | `id` |
| Identifier label | Human-readable form label | `Booking ID` |
| Add another field? | Continue adding inputs | only `y` or `n` |
| Field key | Internal JSON/database name | `customername` |
| Label | Text displayed on the page | `Customer Name` |
| Type | Input and validation type | `text`, `number`, `date`, `time`, `datetime`, `email`, `select`, `checkbox` |
| Required? | Whether empty input is rejected | only `y` or `n` |

For `select`, enter comma-separated choices such as:

```text
Batman,Inside Out 2,Avatar
```

The wizard validates field names and repeats yes/no questions after invalid input. It saves one of:

```text
config/lambda-exam.json
config/ec2-exam.json
```

These exam configurations are ignored by Git.

## Lambda workflow

### Deploy or update

```bash
python wizard.py
# Choose lambda and answer the prompts.
./exam.sh config/lambda-exam.json --deploy
```

Type `DEPLOY` when prompted. The script:

1. Validates and generates the standalone project.
2. Runs the local test suite.
3. Creates or reuses a private versioned artifact bucket.
4. Packages and uploads Lambda code.
5. Creates or updates CloudFormation resources.
6. Tests the real API.
7. Creates an Amplify-ready frontend ZIP.
8. Prints its absolute CloudShell download path.

Use **CloudShell Actions -> Download file**, paste the printed absolute path, then use **Amplify -> Create new app -> Deploy without Git** or update the existing Amplify app.

Generated serverless resources include DynamoDB, Lambda, a scoped execution role, API Gateway routes, CORS, invocation permission, and stack outputs.

## EC2 workflow

### One-time infrastructure setup

The reusable EC2 stack has already been tested. For a new account or deleted stack:

```bash
./scripts/ec2-setup.sh presets/todo-express.json --dry-run
./scripts/ec2-setup.sh presets/todo-express.json
```

Type `CREATE-EC2` when prompted. Setup creates:

- Minimal VPC `10.42.0.0/16`
- Public subnet and Internet Gateway route
- Security group for application port `8080`
- Amazon Linux 2023 `t3.micro` in an offered Availability Zone
- Elastic IP
- DynamoDB table with deletion protection
- Scoped instance role and Session Manager access
- Private S3 backend prefix
- Public-read S3 HTTP website bucket
- Boot updater and unprivileged `labapp` system service

The backend ZIP is uploaded before launch. On each start, EC2 downloads `current.zip`, validates it, installs dependencies, atomically switches releases, and preserves the previous release when an update fails.

### Exam-day EC2 update

```bash
python wizard.py
# Choose ec2 and answer the prompts.
./ec2.sh config/ec2-exam.json
```

That single command:

1. Generates Express and frontend source.
2. Uploads the current backend package to private S3.
3. Uploads website files with no-cache headers.
4. Starts EC2 if stopped.
5. Reboots it to run the update service.
6. Waits for `/health`.
7. Prints the permanent S3 website URL.
8. Prints `systemd` diagnostics through Session Manager if health fails.

The frontend and API intentionally use HTTP for this classroom architecture. Do not store real personal or sensitive data.

### Stop EC2 after practice

Find the current instance from the stack rather than memorizing its ID:

```bash
INSTANCE=$(aws cloudformation describe-stacks \
  --stack-name aws-lab-ec2-todo-express \
  --region us-east-1 \
  --query 'Stacks[0].Outputs[?OutputKey==`InstanceId`].OutputValue' \
  --output text --no-cli-pager)

aws ec2 stop-instances --instance-ids "$INSTANCE" --region us-east-1 --no-cli-pager
```

Stop, do not terminate. DynamoDB, S3, EBS, and the Elastic IP remain. Elastic IPv4 addresses may incur charges even while the instance is stopped.

## Reusable names versus wizard title

The wizard title changes the application UI and generated code. The predeployed AWS resource names intentionally remain stable, for example:

```text
Stack: aws-lab-ec2-todo-express
Artifact prefix: aws-lab/todo-express/backend
Website URL: unchanged between scenarios
```

CloudFormation may append physical-name suffixes to DynamoDB tables and buckets. This is normal. Stable infrastructure lets an exam scenario change from Todos to Students or Cinema without rebuilding networking. Use the stack output to identify the active table:

```bash
aws cloudformation describe-stacks \
  --stack-name aws-lab-ec2-todo-express \
  --region us-east-1 \
  --query 'Stacks[0].Outputs[?OutputKey==`TableName`].OutputValue' \
  --output text --no-cli-pager
```

Scenario-specific physical AWS names would require replacement resources and defeat fast predeployment.

## Supported scenarios

Generic CRUD is the most reliable path:

- Students and employees
- Books and library records
- Products and inventory records
- Patients and simple appointments
- Todos, visitors, complaints, contacts
- Cinema booking **records**

CRUD includes create, list, read by ID, update, delete, duplicate-ID rejection, required-field validation, CORS, and DynamoDB persistence.

The Cinema example records bookings but does not transactionally reserve individual seats or prevent two users selecting the same seat. The guest-house preset contains room-night transaction logic, but remains locally tested rather than fully cloud-verified. Billing/refunds are not implemented.

## Field rules

- Exactly one field must have `identifier: true`.
- Keys start with a lowercase letter and contain lowercase letters/numbers only.
- Labels may contain spaces and capitals.
- Use `select` for fixed choices and `checkbox` for Boolean values.
- Do not change the identifier key of an already deployed DynamoDB table without replacing or migrating that table.

## Demonstration checklist

1. Open the generated frontend.
2. Create a valid record (`201`).
3. Refresh and show persistence.
4. Read and update the record.
5. Submit a duplicate ID and show conflict (`409`).
6. Delete and show missing record (`404`).
7. Show the item in DynamoDB.
8. Show Lambda/API Gateway or EC2/VPC/service status.
9. Explain the architecture and least-privilege role.
10. Stop EC2 after the demonstration.

## Troubleshooting

### Old page or wrong API route

Generated pages use configuration-versioned scripts, and EC2 uploads use no-cache headers. After updating an older deployment:

```text
Ctrl+Shift+R
```

or open a private/incognito window. A JSON error beginning with `<!DOCTYPE` usually means an old cached script called a nonexistent route and received an HTML 404.

### EC2 health failure

Wait for both EC2 status checks, then rerun `ec2.sh`. The script retrieves service logs through Session Manager. Useful commands inside a Session Manager shell:

```bash
sudo systemctl status labapp labapp-update --no-pager
sudo journalctl -u labapp -u labapp-update -n 120 --no-pager
curl http://127.0.0.1:8080/health
```

Do not open SSH to `0.0.0.0/0`. If SSH is explicitly required, allow port 22 from **My IP** only and remove the rule afterward.

### Inspect EC2 code

```bash
sudo sed -n '1,240p' /opt/labapp/current/app.js
sudo cat /opt/labapp/current/package.json
sudo readlink -f /opt/labapp/current
```

Do not edit the active release. The next deployment replaces it from S3.

### CloudShell files

CloudShell home storage usually persists for the same account, identity, and Region, but GitHub is the source backup:

```bash
git clone https://github.com/milliyin/aws.git
```

Never commit generated output, ZIPs, `.ec2-state`, credentials, or exam-specific configurations.

## Unsupported modules

The generator explicitly rejects unsupported functionality instead of hiding incomplete code:

- Cognito authentication
- Private file upload workflows
- RDS
- Search
- Billing and refunds
- Analytics and CSV export
- SNS and SQS
- ML prediction and SageMaker

## Safe cleanup

Preview exact stack resources first:

```bash
aws cloudformation list-stack-resources \
  --stack-name <STACK> --region us-east-1 --output table --no-cli-pager
```

DynamoDB tables and website buckets have retention/deletion safeguards. Preserve required data, disable deletion protection only on the exact intended table, empty only the dedicated bucket, and then delete the named stack. Never delete unrelated tables, buckets, roles, or account-wide security controls.

## Local commands

```bash
python lab.py test                         # local test suite
python lab.py ui                           # loopback-only builder UI
python lab.py generate <config>            # generate standalone project
python lab.py plan <project>               # non-mutating plan
python lab.py export <project>             # standalone ZIP
python scripts/package_master.py ../AWS-Lab-Kit-master.zip
```

Detailed references are in [`AWS-SETUP.md`](AWS-SETUP.md), [`START-HERE.md`](START-HERE.md), [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md), [`SECURITY-COST.md`](SECURITY-COST.md), and [`ARCHITECTURE.md`](ARCHITECTURE.md).
