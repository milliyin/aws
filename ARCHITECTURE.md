# Architecture

These are intended reference designs, not deployed resources.

## Serverless

```mermaid
flowchart LR
  U[Browser] -->|HTTPS| H[Amplify or CloudFront]
  H --> S[(Static S3 origin)]
  U -->|HTTPS JSON| A[API Gateway REST v1 or HTTP v2]
  A --> L[Selected Lambda handlers]
  L --> D[(DynamoDB on-demand)]
  L -. optional .-> F[(Private files/models S3)]
  L -. optional .-> Q[SQS / SNS]
  C[Cognito optional] --> U
  C --> A
  L --> W[CloudWatch Logs]
```

API Gateway invocation permission and Lambda execution-role permissions are separate. HTTP API is suited to a smaller/cheaper feature set; use REST API when its extra features are required. Static and private object storage use separate buckets.

## EC2 classroom path

```mermaid
flowchart TB
  I[Internet] --> IGW[Internet Gateway]
  subgraph V[VPC 10.0.0.0/16]
    RT[Route table: 0.0.0.0/0 to IGW]
    subgraph P[Public subnet 10.0.1.0/24]
      SG[Scoped security group]
      E[EC2 Flask or Express + systemd]
    end
    RT --> P
    SG --> E
  end
  IGW --> RT
  B[Browser / approved HTTP site] --> E
  E --> D[(Supported datastore)]
  E --> CW[CloudWatch / service logs]
```

No NAT Gateway is required for this basic public-subnet design. SSH is not global. An HTTPS frontend requires an HTTPS backend/proxy.

## Booking consistency

```mermaid
sequenceDiagram
  participant UI as Browser
  participant API as API/Lambda
  participant DB as DynamoDB
  UI->>API: POST booking(resource,start,end)
  API->>API: Validate dates (billing is unsupported in the current core)
  API->>DB: Transaction: booking + conditional room-nights
  alt every room-night absent
    DB-->>API: Commit
    API-->>UI: 201 booking
  else overlap
    DB-->>API: Cancel transaction
    API-->>UI: 409 conflict
  end
```

Checkout is excluded, allowing same-day turnover. Availability is informational; only conditional transactions prevent races. Validate stay length against DynamoDB transaction limits.

## Contracts and trust boundaries

- Browser is untrusted; validate fields and totals server-side.
- API verifies tokens/ownership and returns bounded, paginated data.
- Runtime role accesses only project tables/bucket prefixes/topics/queues.
- Files/models remain private; callers do not choose arbitrary paths.
- Deployment and runtime identities are distinct.
- Logs contain sanitized diagnostics and request IDs.

Typical selected CRUD routes: `GET /items`, `GET /items/{id}`, `POST /items`, `PUT /items/{id}`, `DELETE /items/{id}`. Use `201`, `200`, `400`, `401/403`, `404`, `409`, and `500` appropriately. Generate only selected routes and use opaque pagination tokens.

## Honest boundary

These documents guide serverless CRUD, EC2 setup, booking consistency, private files, auth, messaging, and trusted inference concepts. They do not prove templates or modules exist, permissions permit deployment, or concurrency/HTTPS/model packaging works without tests. RDS and ML dependencies require explicit cost/runtime checks. No SageMaker, training, generative AI, or arbitrary model upload is included.
