# Start Here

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

1. Run `python lab.py test`.
2. Run `python lab.py generate presets/serverless-crud.json` (add `--overwrite` only after reviewing an existing output).
3. Run `python lab.py plan serverless-crud`.
4. Run the offline API: `cd output/serverless-crud && python local_demo.py`.
5. In another terminal run `python -m http.server 8000 -d output/serverless-crud/frontend` and open `http://127.0.0.1:8000`.
6. Export with `python lab.py export serverless-crud`.

`python lab.py update <config> --overwrite` performs a clean replacement after explicit acknowledgement; it never merges stale generated files.

For the builder UI run `python lab.py ui`, open `http://127.0.0.1:8765`, edit JSON, preview, then generate. The service binds only to loopback.

Before AWS work, confirm the authorized account, identity, Region, required role, public-access policy, and possible charges. `deploy` is intentionally non-mutating in this core; follow the generated project README and inspect CloudFormation first.
