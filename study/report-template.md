# AWS Practical Report Template

> Replace every bracketed prompt with observed facts. Never fabricate IDs, screenshots, logs, or success.

## 1. Submission metadata

| Field | Value |
|---|---|
| Assignment/scenario | `[title]` |
| Student | `[name/id permitted by policy]` |
| Date/time | `[UTC/local and zone]` |
| AWS account | `[redacted/last four if required]` |
| Region | `[actual Region]` |
| Project prefix/stack | `[actual]` |
| Toolkit/config version | `[digest/commit/file checksum]` |
| Deployment status | `[not attempted/planned/deployed/verified/failed]` |

## 2. Requirements checklist

| Requirement | Implementation/resource | Evidence | Status/limitation |
|---|---|---|---|
| `[requirement]` | `[file/service]` | `[test/screenshot]` | `[pass/fail/not run]` |

Explicitly list excluded/unsupported features and assumptions.

## 3. Architecture

```mermaid
flowchart LR
  U[User] --> H[Frontend host]
  U --> A[API]
  A --> C[Compute]
  C --> D[(Datastore)]
  C --> L[Logs]
```

Replace with actual services, trust boundaries, protocols, Region/AZ choices, and public/private status. Explain each request path in 3–6 sentences.

## 4. Resource inventory

| Service | Actual name/ID (redact as needed) | Purpose | Region | Access/security | Cost state |
|---|---|---|---|---|---|
| `[service]` | `[actual]` | `[purpose]` | `[Region/global]` | `[role/SG/public/private]` | `[running/stopped/deleted]` |

## 5. Configuration and deployment

Record commands actually run and meaningful output (sanitize secrets):

```text
[command]
[observed result]
```

| Placeholder | Actual value/source |
|---|---|
| API URL | `[stack output]` |
| Table/key schema | `[actual]` |
| Handler/runtime/architecture | `[actual]` |
| Frontend endpoint | `[actual]` |

## 6. Tests and results

| ID | Layer | Preconditions/input | Expected | Actual status/body/state | Pass? | Evidence |
|---|---|---|---|---|---|---|
| T01 | Local/API | valid create | `201`, persisted | `[actual]` | `[Y/N/not run]` | `[log/screenshot]` |
| T02 | API | missing required field | `400` | `[actual]` |  |  |
| T03 | Data | duplicate/conflict | `409`, no duplicate | `[actual]` |  |  |
| T04 | Auth | unauthenticated/forbidden | `401/403` | `[actual]` |  |  |
| T05 | UI | reload after create | record remains | `[actual]` |  |  |
| T06 | Integration | log + datastore match request | correlated evidence | `[actual]` |  |  |

Record separate local and AWS results. For concurrency, state whether it used real DynamoDB or only simulation.

## 7. Screenshots

1. `[S01 architecture]`
2. `[S02 identity/Region, safely redacted]`
3. `[S03 stack/resources/status]`
4. `[S04 IAM trust and scoped permission]`
5. `[S05 API routes/stage]`
6. `[S06 compute config and successful log]`
7. `[S07 datastore schema and dummy item]`
8. `[S08 frontend success]`
9. `[S09 negative case]`
10. `[S10 final status/cleanup]`

For each: caption, timestamp, what it proves, and what was redacted. Do not use illustrative screenshots as evidence.

## 8. Security, cost, cleanup

- Authentication/authorization: `[actual]`
- Least-privilege controls: `[actual policy scope]`
- Data classification/encryption/public access: `[actual]`
- CORS/network controls: `[actual]`
- Cost-sensitive resources: `[actual]`
- Cleanup/retention performed: `[commands/resources/result]`
- Resources intentionally retained and owner: `[list/reason]`

## 9. Problems and limitations

| Problem | Evidence/root cause | Resolution | Remaining impact |
|---|---|---|---|
| `[problem]` | `[event/log/error]` | `[action]` | `[none/limitation]` |

## 10. Conclusion

State what was genuinely built, tested, and not tested; whether AWS verification occurred; current cost/resource state; and the next required action.
