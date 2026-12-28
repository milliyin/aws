# Start Here

## No-editor wizard

In CloudShell, create an exam configuration by answering simple prompts:

```bash
python wizard.py
```

The wizard saves `config/ec2-exam.json` or `config/lambda-exam.json` and prints the exact deployment command. No text editor is required.

## Exam shortcut

Do not memorize the deployment commands. Copy a preset, edit its fields, and run one script:

```bash
cp presets/serverless-crud.json config/exam.json
nano config/exam.json
chmod +x exam.sh
./exam.sh config/exam.json --deploy
```

The script requires typing `DEPLOY` before any AWS mutation. It generates and tests the project, creates/reuses a private artifact bucket, deploys CloudFormation, tests the API, and creates `output/<project>/<project>-frontend.zip`. Upload that final ZIP in **Amplify → Create new app → Deploy without Git**.

Run `./exam.sh config/exam.json` without `--deploy` for local preparation only.

## Reusable EC2 Express path

Copy/edit `presets/todo-express.json`. One time, inspect `./scripts/ec2-setup.sh <config> --dry-run`, then run it and type `CREATE-EC2`. Thereafter the complete update is:

```bash
./ec2.sh <config>
```

It regenerates, packages and uploads the fixed private `current.zip`, syncs the existing website bucket, starts if needed and reboots the instance to run its boot updater, waits for `/health`, and prints the HTTP website URL. State in `.ec2-state/` contains names only, no credentials. S3 website and EC2 API are intentionally HTTP; do not present this as production hosting.

1. Run `python lab.py test`.
2. Run `python lab.py generate presets/serverless-crud.json` (add `--overwrite` only after reviewing an existing output).
3. Run `python lab.py plan serverless-crud`.
4. Run the offline API: `cd output/serverless-crud && python local_demo.py`.
5. In another terminal run `python -m http.server 8000 -d output/serverless-crud/frontend` and open `http://127.0.0.1:8000`.
6. Export with `python lab.py export serverless-crud`.

`python lab.py update <config> --overwrite` performs a clean replacement after explicit acknowledgement; it never merges stale generated files.

For the builder UI run `python lab.py ui`, open `http://127.0.0.1:8765`, edit JSON, preview, then generate. The service binds only to loopback.

Before AWS work, confirm the authorized account, identity, Region, required role, public-access policy, and possible charges. `deploy` is intentionally non-mutating in this core; follow the generated project README and inspect CloudFormation first.
