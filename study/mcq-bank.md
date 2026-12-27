# 150 Original Scenario-Based AWS Practice MCQs

> These are original practice questions, not copied course assessments and not actual exam questions. One best answer each. Service features, support plans, and prices can change. Official sources were checked **2026-12-27**.

## 1. A university team needs global object storage with lifecycle tiers. Which AWS option is the best fit?

A. Amazon S3
B. Amazon EBS
C. Amazon EFS
D. Instance store

**Answer: A ? Amazon S3.** S3 stores objects durably and applies lifecycle rules; EBS, EFS, and instance store are block/file/ephemeral storage.

## 2. A university team needs a block volume for one EC2 instance in an Availability Zone. Which AWS option is the best fit?

A. Amazon DynamoDB
B. Amazon EBS
C. Amazon S3
D. Amazon EFS

**Answer: B ? Amazon EBS.** EBS provides persistent block storage in an AZ and supports snapshots.

## 3. A university team needs a shared Linux file system mounted by EC2 instances across Availability Zones. Which AWS option is the best fit?

A. Amazon S3 Glacier Deep Archive
B. Amazon FSx for Windows File Server
C. Amazon EFS
D. Amazon EBS

**Answer: C ? Amazon EFS.** EFS is managed elastic NFS; EBS is AZ block storage.

## 4. A university team needs a managed relational database with SQL, joins, and automated backups. Which AWS option is the best fit?

A. Amazon DynamoDB
B. Amazon S3
C. Amazon ElastiCache
D. Amazon RDS

**Answer: D ? Amazon RDS.** RDS manages relational engines and operational tasks such as backups.

## 5. A university team needs a serverless key-value/document database with single-digit millisecond performance. Which AWS option is the best fit?

A. Amazon DynamoDB
B. Amazon RDS
C. Amazon Redshift
D. Amazon Neptune

**Answer: A ? Amazon DynamoDB.** DynamoDB is the managed serverless NoSQL key-value/document choice.

## 6. A university team needs decoupling producers from workers with buffered pull-based messages. Which AWS option is the best fit?

A. AWS Step Functions
B. Amazon SQS
C. Amazon SNS
D. Amazon EventBridge

**Answer: B ? Amazon SQS.** SQS queues buffer work for consumers; SNS primarily pushes to subscribers.

## 7. A university team needs fan-out of one event to email, Lambda, and several queues. Which AWS option is the best fit?

A. Amazon MQ
B. AWS Batch
C. Amazon SNS
D. Amazon SQS

**Answer: C ? Amazon SNS.** SNS topics push one publication to multiple subscribers.

## 8. A university team needs metrics, alarms, dashboards, and application logs. Which AWS option is the best fit?

A. AWS CloudTrail
B. AWS Config
C. Amazon Inspector
D. Amazon CloudWatch

**Answer: D ? Amazon CloudWatch.** CloudWatch handles operational metrics, alarms, dashboards, and logs.

## 9. A university team needs an audit history of AWS API activity. Which AWS option is the best fit?

A. AWS CloudTrail
B. Amazon CloudWatch
C. AWS Config
D. AWS X-Ray

**Answer: A ? AWS CloudTrail.** CloudTrail records API calls and account activity for auditing.

## 10. A university team needs resource configuration history and compliance rules. Which AWS option is the best fit?

A. AWS Artifact
B. AWS Config
C. AWS CloudTrail
D. Amazon CloudWatch

**Answer: B ? AWS Config.** Config records resource configuration and evaluates rules.

## 11. A university team needs stateful instance-level traffic filtering. Which AWS option is the best fit?

A. AWS WAF
B. Route tables
C. Security groups
D. Network ACLs

**Answer: C ? Security groups.** Security groups are stateful and attach to supported resources such as ENIs.

## 12. A university team needs stateless subnet-level allow and deny rules. Which AWS option is the best fit?

A. Security groups
B. AWS Shield
C. IAM policies
D. Network ACLs

**Answer: D ? Network ACLs.** NACLs are stateless subnet controls and support explicit deny rules.

## 13. A university team needs filtering SQL injection and cross-site scripting at layer 7. Which AWS option is the best fit?

A. AWS WAF
B. AWS Shield Standard
C. Network ACLs
D. Amazon GuardDuty

**Answer: A ? AWS WAF.** WAF applies web request rules; Shield focuses on DDoS protection.

## 14. A university team needs managed protection against distributed denial-of-service attacks. Which AWS option is the best fit?

A. Amazon Macie
B. AWS Shield
C. AWS WAF
D. AWS Firewall Manager

**Answer: B ? AWS Shield.** Shield provides DDoS protection; WAF filters application requests.

## 15. A university team needs authoritative DNS and health-check routing. Which AWS option is the best fit?

A. AWS Global Accelerator
B. Elastic Load Balancing
C. Amazon Route 53
D. Amazon CloudFront

**Answer: C ? Amazon Route 53.** Route 53 provides DNS registration/resolution and routing policies.

## 16. A university team needs caching static and dynamic content at edge locations. Which AWS option is the best fit?

A. Amazon Route 53
B. Amazon S3 Transfer Acceleration
C. AWS Direct Connect
D. Amazon CloudFront

**Answer: D ? Amazon CloudFront.** CloudFront is the CDN that caches content near users.

## 17. A university team needs running code on events without managing servers. Which AWS option is the best fit?

A. AWS Lambda
B. Amazon EC2
C. Amazon ECS on EC2
D. AWS Outposts

**Answer: A ? AWS Lambda.** Lambda is event-driven serverless compute billed by request/duration.

## 18. A university team needs full operating-system control for a long-running application. Which AWS option is the best fit?

A. Amazon API Gateway
B. Amazon EC2
C. AWS Lambda
D. Amazon S3

**Answer: B ? Amazon EC2.** EC2 provides virtual servers and OS-level control.

## 19. A university team needs running containers without managing EC2 hosts. Which AWS option is the best fit?

A. Amazon EKS on EC2
B. AWS Elastic Beanstalk
C. AWS Fargate
D. Amazon ECS on EC2

**Answer: C ? AWS Fargate.** Fargate supplies serverless compute for ECS/EKS tasks.

## 20. A university team needs managed Kubernetes control planes. Which AWS option is the best fit?

A. Amazon ECS
B. AWS Fargate
C. AWS Batch
D. Amazon EKS

**Answer: D ? Amazon EKS.** EKS is AWS managed Kubernetes; ECS uses an AWS-native orchestrator.

## 21. A university team needs distributing HTTP traffic across healthy targets in several AZs. Which AWS option is the best fit?

A. Application Load Balancer
B. Amazon Route 53 only
C. NAT Gateway
D. AWS Transit Gateway

**Answer: A ? Application Load Balancer.** ALB distributes layer-7 traffic and performs target health checks.

## 22. A university team needs outbound internet access for private-subnet IPv4 instances. Which AWS option is the best fit?

A. Gateway Load Balancer
B. NAT Gateway
C. Internet Gateway alone
D. VPC peering

**Answer: B ? NAT Gateway.** A NAT Gateway lets private instances initiate outbound IPv4 while blocking unsolicited inbound sessions.

## 23. A university team needs private dedicated connectivity from a data center to AWS. Which AWS option is the best fit?

A. Internet Gateway
B. VPC endpoint
C. AWS Direct Connect
D. AWS Site-to-Site VPN

**Answer: C ? AWS Direct Connect.** Direct Connect is a dedicated private network connection; VPN traverses the internet.

## 24. A university team needs private access from a VPC to supported AWS services without internet traversal. Which AWS option is the best fit?

A. NAT Gateway
B. Internet Gateway
C. Elastic IP
D. VPC endpoint

**Answer: D ? VPC endpoint.** VPC endpoints keep supported service traffic on the AWS network.

## 25. A university team needs central workforce access to multiple AWS accounts and applications. Which AWS option is the best fit?

A. AWS IAM Identity Center
B. Amazon Cognito
C. IAM users in every account
D. AWS Directory Service alone

**Answer: A ? AWS IAM Identity Center.** IAM Identity Center centrally manages workforce access across accounts/apps.

## 26. A university team needs sign-up and sign-in for customers of a web application. Which AWS option is the best fit?

A. AWS STS alone
B. Amazon Cognito
C. IAM Identity Center
D. AWS Organizations

**Answer: B ? Amazon Cognito.** Cognito supplies application user identity; Identity Center targets workforce access.

## 27. A university team needs creating and controlling encryption keys. Which AWS option is the best fit?

A. AWS Certificate Manager
B. Amazon Macie
C. AWS KMS
D. AWS Secrets Manager

**Answer: C ? AWS KMS.** KMS manages cryptographic keys and key-use permissions.

## 28. A university team needs storing and automatically rotating database credentials. Which AWS option is the best fit?

A. AWS KMS
B. AWS Systems Manager Inventory
C. Amazon Cognito
D. AWS Secrets Manager

**Answer: D ? AWS Secrets Manager.** Secrets Manager stores secrets and supports rotation; KMS manages keys.

## 29. A university team needs threat detection from logs and account activity. Which AWS option is the best fit?

A. Amazon GuardDuty
B. Amazon Inspector
C. Amazon Macie
D. AWS Config

**Answer: A ? Amazon GuardDuty.** GuardDuty analyzes telemetry for suspicious activity.

## 30. A university team needs finding software vulnerabilities on EC2 and container images. Which AWS option is the best fit?

A. AWS Shield
B. Amazon Inspector
C. Amazon GuardDuty
D. Amazon Macie

**Answer: B ? Amazon Inspector.** Inspector performs vulnerability management for supported compute workloads.

## 31. A university team needs discovering sensitive data such as PII in S3. Which AWS option is the best fit?

A. Amazon Detective
B. AWS Artifact
C. Amazon Macie
D. Amazon GuardDuty

**Answer: C ? Amazon Macie.** Macie uses data security capabilities to discover sensitive S3 data.

## 32. A university team needs downloading AWS compliance reports and agreements. Which AWS option is the best fit?

A. AWS Audit Manager
B. AWS Config
C. Amazon Inspector
D. AWS Artifact

**Answer: D ? AWS Artifact.** Artifact is the self-service portal for AWS compliance documents.

## 33. A university team needs centrally grouping accounts and applying service control policies. Which AWS option is the best fit?

A. AWS Organizations
B. AWS Control Tower only
C. IAM groups
D. AWS Resource Groups

**Answer: A ? AWS Organizations.** Organizations provides account hierarchy, consolidated billing, and SCP guardrails.

## 34. A university team needs setting up a governed multi-account landing zone. Which AWS option is the best fit?

A. AWS Systems Manager
B. AWS Control Tower
C. AWS Organizations alone
D. AWS Service Catalog

**Answer: B ? AWS Control Tower.** Control Tower orchestrates a landing zone with preventive/detective controls.

## 35. A university team needs estimating a proposed architecture before deployment. Which AWS option is the best fit?

A. AWS Budgets
B. AWS Cost and Usage Report
C. AWS Pricing Calculator
D. AWS Cost Explorer

**Answer: C ? AWS Pricing Calculator.** Pricing Calculator estimates planned workloads; Cost Explorer analyzes incurred/forecasted usage.

## 36. A university team needs analyzing historical spend and usage trends. Which AWS option is the best fit?

A. AWS Pricing Calculator
B. AWS Budgets
C. AWS Artifact
D. AWS Cost Explorer

**Answer: D ? AWS Cost Explorer.** Cost Explorer visualizes and forecasts account cost/usage.

## 37. A university team needs alerting when actual or forecasted cost crosses a threshold. Which AWS option is the best fit?

A. AWS Budgets
B. AWS Cost Explorer
C. AWS Pricing Calculator
D. Savings Plans

**Answer: A ? AWS Budgets.** Budgets supplies threshold alerts; it does not inherently stop resources.

## 38. A university team needs discounted compute pricing for a consistent usage commitment. Which AWS option is the best fit?

A. Dedicated Hosts
B. Savings Plans
C. Spot Instances
D. On-Demand pricing

**Answer: B ? Savings Plans.** Savings Plans exchange a usage commitment for eligible compute discounts.

## 39. A university team needs deep discounts for interruption-tolerant batch compute. Which AWS option is the best fit?

A. Dedicated Instances
B. On-Demand Capacity Reservations
C. EC2 Spot Instances
D. Reserved Instances

**Answer: C ? EC2 Spot Instances.** Spot uses spare capacity and may be interrupted.

## 40. A university team needs moving compatible databases with minimal downtime. Which AWS option is the best fit?

A. AWS DataSync
B. AWS Snowball Edge
C. AWS Application Migration Service
D. AWS Database Migration Service

**Answer: D ? AWS Database Migration Service.** DMS migrates databases using full load and ongoing change replication.

## 41. A university team needs online transfer of large file datasets to AWS storage. Which AWS option is the best fit?

A. AWS DataSync
B. AWS DMS
C. AWS Snow Family
D. AWS Storage Gateway

**Answer: A ? AWS DataSync.** DataSync automates online file/object transfer; Snow supports offline transfer.

## 42. A university team needs offline transfer where network bandwidth is insufficient. Which AWS option is the best fit?

A. Amazon Kinesis Data Firehose
B. AWS Snow Family
C. AWS DataSync
D. AWS Direct Connect

**Answer: B ? AWS Snow Family.** Snow devices move data physically when online transfer is impractical.

## 43. A university team needs lifting and shifting servers to AWS. Which AWS option is the best fit?

A. AWS Migration Hub only
B. AWS DataSync
C. AWS Application Migration Service
D. AWS DMS

**Answer: C ? AWS Application Migration Service.** Application Migration Service replicates source servers for lift-and-shift.

## 44. A university team needs a hybrid appliance exposing storage protocols backed by AWS. Which AWS option is the best fit?

A. AWS DataSync
B. Amazon EFS
C. AWS Snowcone
D. AWS Storage Gateway

**Answer: D ? AWS Storage Gateway.** Storage Gateway connects on-premises environments to AWS storage through familiar protocols.

## 45. A university team needs a data warehouse for complex analytics across large structured datasets. Which AWS option is the best fit?

A. Amazon Redshift
B. Amazon RDS
C. Amazon DynamoDB
D. Amazon ElastiCache

**Answer: A ? Amazon Redshift.** Redshift is a managed cloud data warehouse optimized for analytics.

## 46. A university team needs interactive SQL queries directly against data in S3. Which AWS option is the best fit?

A. AWS Glue DataBrew
B. Amazon Athena
C. Amazon Redshift provisioned cluster
D. Amazon EMR only

**Answer: B ? Amazon Athena.** Athena is serverless query using SQL over S3 data.

## 47. A university team needs managed caching to reduce database latency. Which AWS option is the best fit?

A. Amazon EFS
B. Amazon OpenSearch Service
C. Amazon ElastiCache
D. Amazon DynamoDB Accelerator only

**Answer: C ? Amazon ElastiCache.** ElastiCache provides managed Redis/Valkey/Memcached-compatible caching.

## 48. A university team needs coordinating a multi-step serverless workflow with retries. Which AWS option is the best fit?

A. Amazon SQS
B. Amazon SNS
C. AWS Lambda destinations
D. AWS Step Functions

**Answer: D ? AWS Step Functions.** Step Functions models workflows and explicit retry/error paths.

## 49. A university team needs routing application events among services using rules. Which AWS option is the best fit?

A. Amazon EventBridge
B. Amazon SQS
C. Amazon SNS email
D. AWS CloudTrail Lake

**Answer: A ? Amazon EventBridge.** EventBridge routes events from sources to targets based on rules.

## 50. A university team needs deploying infrastructure repeatedly from templates. Which AWS option is the best fit?

A. AWS Service Catalog only
B. AWS CloudFormation
C. AWS Config
D. AWS Systems Manager Session Manager

**Answer: B ? AWS CloudFormation.** CloudFormation declares and provisions stacks consistently.

## 51. A startup is redesigning an application and prioritizes global object storage with lifecycle tiers. What should it choose?

A. Instance store
B. Amazon S3
C. Amazon EBS
D. Amazon EFS

**Answer: B ? Amazon S3.** S3 stores objects durably and applies lifecycle rules; EBS, EFS, and instance store are block/file/ephemeral storage.

## 52. A startup is redesigning an application and prioritizes a block volume for one EC2 instance in an Availability Zone. What should it choose?

A. Amazon EFS
B. Amazon DynamoDB
C. Amazon EBS
D. Amazon S3

**Answer: C ? Amazon EBS.** EBS provides persistent block storage in an AZ and supports snapshots.

## 53. A startup is redesigning an application and prioritizes a shared Linux file system mounted by EC2 instances across Availability Zones. What should it choose?

A. Amazon EBS
B. Amazon S3 Glacier Deep Archive
C. Amazon FSx for Windows File Server
D. Amazon EFS

**Answer: D ? Amazon EFS.** EFS is managed elastic NFS; EBS is AZ block storage.

## 54. A startup is redesigning an application and prioritizes a managed relational database with SQL, joins, and automated backups. What should it choose?

A. Amazon RDS
B. Amazon DynamoDB
C. Amazon S3
D. Amazon ElastiCache

**Answer: A ? Amazon RDS.** RDS manages relational engines and operational tasks such as backups.

## 55. A startup is redesigning an application and prioritizes a serverless key-value/document database with single-digit millisecond performance. What should it choose?

A. Amazon Neptune
B. Amazon DynamoDB
C. Amazon RDS
D. Amazon Redshift

**Answer: B ? Amazon DynamoDB.** DynamoDB is the managed serverless NoSQL key-value/document choice.

## 56. A startup is redesigning an application and prioritizes decoupling producers from workers with buffered pull-based messages. What should it choose?

A. Amazon EventBridge
B. AWS Step Functions
C. Amazon SQS
D. Amazon SNS

**Answer: C ? Amazon SQS.** SQS queues buffer work for consumers; SNS primarily pushes to subscribers.

## 57. A startup is redesigning an application and prioritizes fan-out of one event to email, Lambda, and several queues. What should it choose?

A. Amazon SQS
B. Amazon MQ
C. AWS Batch
D. Amazon SNS

**Answer: D ? Amazon SNS.** SNS topics push one publication to multiple subscribers.

## 58. A startup is redesigning an application and prioritizes metrics, alarms, dashboards, and application logs. What should it choose?

A. Amazon CloudWatch
B. AWS CloudTrail
C. AWS Config
D. Amazon Inspector

**Answer: A ? Amazon CloudWatch.** CloudWatch handles operational metrics, alarms, dashboards, and logs.

## 59. A startup is redesigning an application and prioritizes an audit history of AWS API activity. What should it choose?

A. AWS X-Ray
B. AWS CloudTrail
C. Amazon CloudWatch
D. AWS Config

**Answer: B ? AWS CloudTrail.** CloudTrail records API calls and account activity for auditing.

## 60. A startup is redesigning an application and prioritizes resource configuration history and compliance rules. What should it choose?

A. Amazon CloudWatch
B. AWS Artifact
C. AWS Config
D. AWS CloudTrail

**Answer: C ? AWS Config.** Config records resource configuration and evaluates rules.

## 61. A startup is redesigning an application and prioritizes stateful instance-level traffic filtering. What should it choose?

A. Network ACLs
B. AWS WAF
C. Route tables
D. Security groups

**Answer: D ? Security groups.** Security groups are stateful and attach to supported resources such as ENIs.

## 62. A startup is redesigning an application and prioritizes stateless subnet-level allow and deny rules. What should it choose?

A. Network ACLs
B. Security groups
C. AWS Shield
D. IAM policies

**Answer: A ? Network ACLs.** NACLs are stateless subnet controls and support explicit deny rules.

## 63. A startup is redesigning an application and prioritizes filtering SQL injection and cross-site scripting at layer 7. What should it choose?

A. Amazon GuardDuty
B. AWS WAF
C. AWS Shield Standard
D. Network ACLs

**Answer: B ? AWS WAF.** WAF applies web request rules; Shield focuses on DDoS protection.

## 64. A startup is redesigning an application and prioritizes managed protection against distributed denial-of-service attacks. What should it choose?

A. AWS Firewall Manager
B. Amazon Macie
C. AWS Shield
D. AWS WAF

**Answer: C ? AWS Shield.** Shield provides DDoS protection; WAF filters application requests.

## 65. A startup is redesigning an application and prioritizes authoritative DNS and health-check routing. What should it choose?

A. Amazon CloudFront
B. AWS Global Accelerator
C. Elastic Load Balancing
D. Amazon Route 53

**Answer: D ? Amazon Route 53.** Route 53 provides DNS registration/resolution and routing policies.

## 66. A startup is redesigning an application and prioritizes caching static and dynamic content at edge locations. What should it choose?

A. Amazon CloudFront
B. Amazon Route 53
C. Amazon S3 Transfer Acceleration
D. AWS Direct Connect

**Answer: A ? Amazon CloudFront.** CloudFront is the CDN that caches content near users.

## 67. A startup is redesigning an application and prioritizes running code on events without managing servers. What should it choose?

A. AWS Outposts
B. AWS Lambda
C. Amazon EC2
D. Amazon ECS on EC2

**Answer: B ? AWS Lambda.** Lambda is event-driven serverless compute billed by request/duration.

## 68. A startup is redesigning an application and prioritizes full operating-system control for a long-running application. What should it choose?

A. Amazon S3
B. Amazon API Gateway
C. Amazon EC2
D. AWS Lambda

**Answer: C ? Amazon EC2.** EC2 provides virtual servers and OS-level control.

## 69. A startup is redesigning an application and prioritizes running containers without managing EC2 hosts. What should it choose?

A. Amazon ECS on EC2
B. Amazon EKS on EC2
C. AWS Elastic Beanstalk
D. AWS Fargate

**Answer: D ? AWS Fargate.** Fargate supplies serverless compute for ECS/EKS tasks.

## 70. A startup is redesigning an application and prioritizes managed Kubernetes control planes. What should it choose?

A. Amazon EKS
B. Amazon ECS
C. AWS Fargate
D. AWS Batch

**Answer: A ? Amazon EKS.** EKS is AWS managed Kubernetes; ECS uses an AWS-native orchestrator.

## 71. A startup is redesigning an application and prioritizes distributing HTTP traffic across healthy targets in several AZs. What should it choose?

A. AWS Transit Gateway
B. Application Load Balancer
C. Amazon Route 53 only
D. NAT Gateway

**Answer: B ? Application Load Balancer.** ALB distributes layer-7 traffic and performs target health checks.

## 72. A startup is redesigning an application and prioritizes outbound internet access for private-subnet IPv4 instances. What should it choose?

A. VPC peering
B. Gateway Load Balancer
C. NAT Gateway
D. Internet Gateway alone

**Answer: C ? NAT Gateway.** A NAT Gateway lets private instances initiate outbound IPv4 while blocking unsolicited inbound sessions.

## 73. A startup is redesigning an application and prioritizes private dedicated connectivity from a data center to AWS. What should it choose?

A. AWS Site-to-Site VPN
B. Internet Gateway
C. VPC endpoint
D. AWS Direct Connect

**Answer: D ? AWS Direct Connect.** Direct Connect is a dedicated private network connection; VPN traverses the internet.

## 74. A startup is redesigning an application and prioritizes private access from a VPC to supported AWS services without internet traversal. What should it choose?

A. VPC endpoint
B. NAT Gateway
C. Internet Gateway
D. Elastic IP

**Answer: A ? VPC endpoint.** VPC endpoints keep supported service traffic on the AWS network.

## 75. A startup is redesigning an application and prioritizes central workforce access to multiple AWS accounts and applications. What should it choose?

A. AWS Directory Service alone
B. AWS IAM Identity Center
C. Amazon Cognito
D. IAM users in every account

**Answer: B ? AWS IAM Identity Center.** IAM Identity Center centrally manages workforce access across accounts/apps.

## 76. A startup is redesigning an application and prioritizes sign-up and sign-in for customers of a web application. What should it choose?

A. AWS Organizations
B. AWS STS alone
C. Amazon Cognito
D. IAM Identity Center

**Answer: C ? Amazon Cognito.** Cognito supplies application user identity; Identity Center targets workforce access.

## 77. A startup is redesigning an application and prioritizes creating and controlling encryption keys. What should it choose?

A. AWS Secrets Manager
B. AWS Certificate Manager
C. Amazon Macie
D. AWS KMS

**Answer: D ? AWS KMS.** KMS manages cryptographic keys and key-use permissions.

## 78. A startup is redesigning an application and prioritizes storing and automatically rotating database credentials. What should it choose?

A. AWS Secrets Manager
B. AWS KMS
C. AWS Systems Manager Inventory
D. Amazon Cognito

**Answer: A ? AWS Secrets Manager.** Secrets Manager stores secrets and supports rotation; KMS manages keys.

## 79. A startup is redesigning an application and prioritizes threat detection from logs and account activity. What should it choose?

A. AWS Config
B. Amazon GuardDuty
C. Amazon Inspector
D. Amazon Macie

**Answer: B ? Amazon GuardDuty.** GuardDuty analyzes telemetry for suspicious activity.

## 80. A startup is redesigning an application and prioritizes finding software vulnerabilities on EC2 and container images. What should it choose?

A. Amazon Macie
B. AWS Shield
C. Amazon Inspector
D. Amazon GuardDuty

**Answer: C ? Amazon Inspector.** Inspector performs vulnerability management for supported compute workloads.

## 81. A startup is redesigning an application and prioritizes discovering sensitive data such as PII in S3. What should it choose?

A. Amazon GuardDuty
B. Amazon Detective
C. AWS Artifact
D. Amazon Macie

**Answer: D ? Amazon Macie.** Macie uses data security capabilities to discover sensitive S3 data.

## 82. A startup is redesigning an application and prioritizes downloading AWS compliance reports and agreements. What should it choose?

A. AWS Artifact
B. AWS Audit Manager
C. AWS Config
D. Amazon Inspector

**Answer: A ? AWS Artifact.** Artifact is the self-service portal for AWS compliance documents.

## 83. A startup is redesigning an application and prioritizes centrally grouping accounts and applying service control policies. What should it choose?

A. AWS Resource Groups
B. AWS Organizations
C. AWS Control Tower only
D. IAM groups

**Answer: B ? AWS Organizations.** Organizations provides account hierarchy, consolidated billing, and SCP guardrails.

## 84. A startup is redesigning an application and prioritizes setting up a governed multi-account landing zone. What should it choose?

A. AWS Service Catalog
B. AWS Systems Manager
C. AWS Control Tower
D. AWS Organizations alone

**Answer: C ? AWS Control Tower.** Control Tower orchestrates a landing zone with preventive/detective controls.

## 85. A startup is redesigning an application and prioritizes estimating a proposed architecture before deployment. What should it choose?

A. AWS Cost Explorer
B. AWS Budgets
C. AWS Cost and Usage Report
D. AWS Pricing Calculator

**Answer: D ? AWS Pricing Calculator.** Pricing Calculator estimates planned workloads; Cost Explorer analyzes incurred/forecasted usage.

## 86. A startup is redesigning an application and prioritizes analyzing historical spend and usage trends. What should it choose?

A. AWS Cost Explorer
B. AWS Pricing Calculator
C. AWS Budgets
D. AWS Artifact

**Answer: A ? AWS Cost Explorer.** Cost Explorer visualizes and forecasts account cost/usage.

## 87. A startup is redesigning an application and prioritizes alerting when actual or forecasted cost crosses a threshold. What should it choose?

A. Savings Plans
B. AWS Budgets
C. AWS Cost Explorer
D. AWS Pricing Calculator

**Answer: B ? AWS Budgets.** Budgets supplies threshold alerts; it does not inherently stop resources.

## 88. A startup is redesigning an application and prioritizes discounted compute pricing for a consistent usage commitment. What should it choose?

A. On-Demand pricing
B. Dedicated Hosts
C. Savings Plans
D. Spot Instances

**Answer: C ? Savings Plans.** Savings Plans exchange a usage commitment for eligible compute discounts.

## 89. A startup is redesigning an application and prioritizes deep discounts for interruption-tolerant batch compute. What should it choose?

A. Reserved Instances
B. Dedicated Instances
C. On-Demand Capacity Reservations
D. EC2 Spot Instances

**Answer: D ? EC2 Spot Instances.** Spot uses spare capacity and may be interrupted.

## 90. A startup is redesigning an application and prioritizes moving compatible databases with minimal downtime. What should it choose?

A. AWS Database Migration Service
B. AWS DataSync
C. AWS Snowball Edge
D. AWS Application Migration Service

**Answer: A ? AWS Database Migration Service.** DMS migrates databases using full load and ongoing change replication.

## 91. A startup is redesigning an application and prioritizes online transfer of large file datasets to AWS storage. What should it choose?

A. AWS Storage Gateway
B. AWS DataSync
C. AWS DMS
D. AWS Snow Family

**Answer: B ? AWS DataSync.** DataSync automates online file/object transfer; Snow supports offline transfer.

## 92. A startup is redesigning an application and prioritizes offline transfer where network bandwidth is insufficient. What should it choose?

A. AWS Direct Connect
B. Amazon Kinesis Data Firehose
C. AWS Snow Family
D. AWS DataSync

**Answer: C ? AWS Snow Family.** Snow devices move data physically when online transfer is impractical.

## 93. A startup is redesigning an application and prioritizes lifting and shifting servers to AWS. What should it choose?

A. AWS DMS
B. AWS Migration Hub only
C. AWS DataSync
D. AWS Application Migration Service

**Answer: D ? AWS Application Migration Service.** Application Migration Service replicates source servers for lift-and-shift.

## 94. A startup is redesigning an application and prioritizes a hybrid appliance exposing storage protocols backed by AWS. What should it choose?

A. AWS Storage Gateway
B. AWS DataSync
C. Amazon EFS
D. AWS Snowcone

**Answer: A ? AWS Storage Gateway.** Storage Gateway connects on-premises environments to AWS storage through familiar protocols.

## 95. A startup is redesigning an application and prioritizes a data warehouse for complex analytics across large structured datasets. What should it choose?

A. Amazon ElastiCache
B. Amazon Redshift
C. Amazon RDS
D. Amazon DynamoDB

**Answer: B ? Amazon Redshift.** Redshift is a managed cloud data warehouse optimized for analytics.

## 96. A startup is redesigning an application and prioritizes interactive SQL queries directly against data in S3. What should it choose?

A. Amazon EMR only
B. AWS Glue DataBrew
C. Amazon Athena
D. Amazon Redshift provisioned cluster

**Answer: C ? Amazon Athena.** Athena is serverless query using SQL over S3 data.

## 97. A startup is redesigning an application and prioritizes managed caching to reduce database latency. What should it choose?

A. Amazon DynamoDB Accelerator only
B. Amazon EFS
C. Amazon OpenSearch Service
D. Amazon ElastiCache

**Answer: D ? Amazon ElastiCache.** ElastiCache provides managed Redis/Valkey/Memcached-compatible caching.

## 98. A startup is redesigning an application and prioritizes coordinating a multi-step serverless workflow with retries. What should it choose?

A. AWS Step Functions
B. Amazon SQS
C. Amazon SNS
D. AWS Lambda destinations

**Answer: A ? AWS Step Functions.** Step Functions models workflows and explicit retry/error paths.

## 99. A startup is redesigning an application and prioritizes routing application events among services using rules. What should it choose?

A. AWS CloudTrail Lake
B. Amazon EventBridge
C. Amazon SQS
D. Amazon SNS email

**Answer: B ? Amazon EventBridge.** EventBridge routes events from sources to targets based on rules.

## 100. A startup is redesigning an application and prioritizes deploying infrastructure repeatedly from templates. What should it choose?

A. AWS Systems Manager Session Manager
B. AWS Service Catalog only
C. AWS CloudFormation
D. AWS Config

**Answer: C ? AWS CloudFormation.** CloudFormation declares and provisions stacks consistently.

## 101. During an architecture review, the decisive requirement is global object storage with lifecycle tiers. Which service or feature meets it most directly?

A. Amazon EFS
B. Instance store
C. Amazon S3
D. Amazon EBS

**Answer: C ? Amazon S3.** S3 stores objects durably and applies lifecycle rules; EBS, EFS, and instance store are block/file/ephemeral storage.

## 102. During an architecture review, the decisive requirement is a block volume for one EC2 instance in an Availability Zone. Which service or feature meets it most directly?

A. Amazon S3
B. Amazon EFS
C. Amazon DynamoDB
D. Amazon EBS

**Answer: D ? Amazon EBS.** EBS provides persistent block storage in an AZ and supports snapshots.

## 103. During an architecture review, the decisive requirement is a shared Linux file system mounted by EC2 instances across Availability Zones. Which service or feature meets it most directly?

A. Amazon EFS
B. Amazon EBS
C. Amazon S3 Glacier Deep Archive
D. Amazon FSx for Windows File Server

**Answer: A ? Amazon EFS.** EFS is managed elastic NFS; EBS is AZ block storage.

## 104. During an architecture review, the decisive requirement is a managed relational database with SQL, joins, and automated backups. Which service or feature meets it most directly?

A. Amazon ElastiCache
B. Amazon RDS
C. Amazon DynamoDB
D. Amazon S3

**Answer: B ? Amazon RDS.** RDS manages relational engines and operational tasks such as backups.

## 105. During an architecture review, the decisive requirement is a serverless key-value/document database with single-digit millisecond performance. Which service or feature meets it most directly?

A. Amazon Redshift
B. Amazon Neptune
C. Amazon DynamoDB
D. Amazon RDS

**Answer: C ? Amazon DynamoDB.** DynamoDB is the managed serverless NoSQL key-value/document choice.

## 106. During an architecture review, the decisive requirement is decoupling producers from workers with buffered pull-based messages. Which service or feature meets it most directly?

A. Amazon SNS
B. Amazon EventBridge
C. AWS Step Functions
D. Amazon SQS

**Answer: D ? Amazon SQS.** SQS queues buffer work for consumers; SNS primarily pushes to subscribers.

## 107. During an architecture review, the decisive requirement is fan-out of one event to email, Lambda, and several queues. Which service or feature meets it most directly?

A. Amazon SNS
B. Amazon SQS
C. Amazon MQ
D. AWS Batch

**Answer: A ? Amazon SNS.** SNS topics push one publication to multiple subscribers.

## 108. During an architecture review, the decisive requirement is metrics, alarms, dashboards, and application logs. Which service or feature meets it most directly?

A. Amazon Inspector
B. Amazon CloudWatch
C. AWS CloudTrail
D. AWS Config

**Answer: B ? Amazon CloudWatch.** CloudWatch handles operational metrics, alarms, dashboards, and logs.

## 109. During an architecture review, the decisive requirement is an audit history of AWS API activity. Which service or feature meets it most directly?

A. AWS Config
B. AWS X-Ray
C. AWS CloudTrail
D. Amazon CloudWatch

**Answer: C ? AWS CloudTrail.** CloudTrail records API calls and account activity for auditing.

## 110. During an architecture review, the decisive requirement is resource configuration history and compliance rules. Which service or feature meets it most directly?

A. AWS CloudTrail
B. Amazon CloudWatch
C. AWS Artifact
D. AWS Config

**Answer: D ? AWS Config.** Config records resource configuration and evaluates rules.

## 111. During an architecture review, the decisive requirement is stateful instance-level traffic filtering. Which service or feature meets it most directly?

A. Security groups
B. Network ACLs
C. AWS WAF
D. Route tables

**Answer: A ? Security groups.** Security groups are stateful and attach to supported resources such as ENIs.

## 112. During an architecture review, the decisive requirement is stateless subnet-level allow and deny rules. Which service or feature meets it most directly?

A. IAM policies
B. Network ACLs
C. Security groups
D. AWS Shield

**Answer: B ? Network ACLs.** NACLs are stateless subnet controls and support explicit deny rules.

## 113. During an architecture review, the decisive requirement is filtering SQL injection and cross-site scripting at layer 7. Which service or feature meets it most directly?

A. Network ACLs
B. Amazon GuardDuty
C. AWS WAF
D. AWS Shield Standard

**Answer: C ? AWS WAF.** WAF applies web request rules; Shield focuses on DDoS protection.

## 114. During an architecture review, the decisive requirement is managed protection against distributed denial-of-service attacks. Which service or feature meets it most directly?

A. AWS WAF
B. AWS Firewall Manager
C. Amazon Macie
D. AWS Shield

**Answer: D ? AWS Shield.** Shield provides DDoS protection; WAF filters application requests.

## 115. During an architecture review, the decisive requirement is authoritative DNS and health-check routing. Which service or feature meets it most directly?

A. Amazon Route 53
B. Amazon CloudFront
C. AWS Global Accelerator
D. Elastic Load Balancing

**Answer: A ? Amazon Route 53.** Route 53 provides DNS registration/resolution and routing policies.

## 116. During an architecture review, the decisive requirement is caching static and dynamic content at edge locations. Which service or feature meets it most directly?

A. AWS Direct Connect
B. Amazon CloudFront
C. Amazon Route 53
D. Amazon S3 Transfer Acceleration

**Answer: B ? Amazon CloudFront.** CloudFront is the CDN that caches content near users.

## 117. During an architecture review, the decisive requirement is running code on events without managing servers. Which service or feature meets it most directly?

A. Amazon ECS on EC2
B. AWS Outposts
C. AWS Lambda
D. Amazon EC2

**Answer: C ? AWS Lambda.** Lambda is event-driven serverless compute billed by request/duration.

## 118. During an architecture review, the decisive requirement is full operating-system control for a long-running application. Which service or feature meets it most directly?

A. AWS Lambda
B. Amazon S3
C. Amazon API Gateway
D. Amazon EC2

**Answer: D ? Amazon EC2.** EC2 provides virtual servers and OS-level control.

## 119. During an architecture review, the decisive requirement is running containers without managing EC2 hosts. Which service or feature meets it most directly?

A. AWS Fargate
B. Amazon ECS on EC2
C. Amazon EKS on EC2
D. AWS Elastic Beanstalk

**Answer: A ? AWS Fargate.** Fargate supplies serverless compute for ECS/EKS tasks.

## 120. During an architecture review, the decisive requirement is managed Kubernetes control planes. Which service or feature meets it most directly?

A. AWS Batch
B. Amazon EKS
C. Amazon ECS
D. AWS Fargate

**Answer: B ? Amazon EKS.** EKS is AWS managed Kubernetes; ECS uses an AWS-native orchestrator.

## 121. During an architecture review, the decisive requirement is distributing HTTP traffic across healthy targets in several AZs. Which service or feature meets it most directly?

A. NAT Gateway
B. AWS Transit Gateway
C. Application Load Balancer
D. Amazon Route 53 only

**Answer: C ? Application Load Balancer.** ALB distributes layer-7 traffic and performs target health checks.

## 122. During an architecture review, the decisive requirement is outbound internet access for private-subnet IPv4 instances. Which service or feature meets it most directly?

A. Internet Gateway alone
B. VPC peering
C. Gateway Load Balancer
D. NAT Gateway

**Answer: D ? NAT Gateway.** A NAT Gateway lets private instances initiate outbound IPv4 while blocking unsolicited inbound sessions.

## 123. During an architecture review, the decisive requirement is private dedicated connectivity from a data center to AWS. Which service or feature meets it most directly?

A. AWS Direct Connect
B. AWS Site-to-Site VPN
C. Internet Gateway
D. VPC endpoint

**Answer: A ? AWS Direct Connect.** Direct Connect is a dedicated private network connection; VPN traverses the internet.

## 124. During an architecture review, the decisive requirement is private access from a VPC to supported AWS services without internet traversal. Which service or feature meets it most directly?

A. Elastic IP
B. VPC endpoint
C. NAT Gateway
D. Internet Gateway

**Answer: B ? VPC endpoint.** VPC endpoints keep supported service traffic on the AWS network.

## 125. During an architecture review, the decisive requirement is central workforce access to multiple AWS accounts and applications. Which service or feature meets it most directly?

A. IAM users in every account
B. AWS Directory Service alone
C. AWS IAM Identity Center
D. Amazon Cognito

**Answer: C ? AWS IAM Identity Center.** IAM Identity Center centrally manages workforce access across accounts/apps.

## 126. During an architecture review, the decisive requirement is sign-up and sign-in for customers of a web application. Which service or feature meets it most directly?

A. IAM Identity Center
B. AWS Organizations
C. AWS STS alone
D. Amazon Cognito

**Answer: D ? Amazon Cognito.** Cognito supplies application user identity; Identity Center targets workforce access.

## 127. During an architecture review, the decisive requirement is creating and controlling encryption keys. Which service or feature meets it most directly?

A. AWS KMS
B. AWS Secrets Manager
C. AWS Certificate Manager
D. Amazon Macie

**Answer: A ? AWS KMS.** KMS manages cryptographic keys and key-use permissions.

## 128. During an architecture review, the decisive requirement is storing and automatically rotating database credentials. Which service or feature meets it most directly?

A. Amazon Cognito
B. AWS Secrets Manager
C. AWS KMS
D. AWS Systems Manager Inventory

**Answer: B ? AWS Secrets Manager.** Secrets Manager stores secrets and supports rotation; KMS manages keys.

## 129. During an architecture review, the decisive requirement is threat detection from logs and account activity. Which service or feature meets it most directly?

A. Amazon Macie
B. AWS Config
C. Amazon GuardDuty
D. Amazon Inspector

**Answer: C ? Amazon GuardDuty.** GuardDuty analyzes telemetry for suspicious activity.

## 130. During an architecture review, the decisive requirement is finding software vulnerabilities on EC2 and container images. Which service or feature meets it most directly?

A. Amazon GuardDuty
B. Amazon Macie
C. AWS Shield
D. Amazon Inspector

**Answer: D ? Amazon Inspector.** Inspector performs vulnerability management for supported compute workloads.

## 131. During an architecture review, the decisive requirement is discovering sensitive data such as PII in S3. Which service or feature meets it most directly?

A. Amazon Macie
B. Amazon GuardDuty
C. Amazon Detective
D. AWS Artifact

**Answer: A ? Amazon Macie.** Macie uses data security capabilities to discover sensitive S3 data.

## 132. During an architecture review, the decisive requirement is downloading AWS compliance reports and agreements. Which service or feature meets it most directly?

A. Amazon Inspector
B. AWS Artifact
C. AWS Audit Manager
D. AWS Config

**Answer: B ? AWS Artifact.** Artifact is the self-service portal for AWS compliance documents.

## 133. During an architecture review, the decisive requirement is centrally grouping accounts and applying service control policies. Which service or feature meets it most directly?

A. IAM groups
B. AWS Resource Groups
C. AWS Organizations
D. AWS Control Tower only

**Answer: C ? AWS Organizations.** Organizations provides account hierarchy, consolidated billing, and SCP guardrails.

## 134. During an architecture review, the decisive requirement is setting up a governed multi-account landing zone. Which service or feature meets it most directly?

A. AWS Organizations alone
B. AWS Service Catalog
C. AWS Systems Manager
D. AWS Control Tower

**Answer: D ? AWS Control Tower.** Control Tower orchestrates a landing zone with preventive/detective controls.

## 135. During an architecture review, the decisive requirement is estimating a proposed architecture before deployment. Which service or feature meets it most directly?

A. AWS Pricing Calculator
B. AWS Cost Explorer
C. AWS Budgets
D. AWS Cost and Usage Report

**Answer: A ? AWS Pricing Calculator.** Pricing Calculator estimates planned workloads; Cost Explorer analyzes incurred/forecasted usage.

## 136. During an architecture review, the decisive requirement is analyzing historical spend and usage trends. Which service or feature meets it most directly?

A. AWS Artifact
B. AWS Cost Explorer
C. AWS Pricing Calculator
D. AWS Budgets

**Answer: B ? AWS Cost Explorer.** Cost Explorer visualizes and forecasts account cost/usage.

## 137. During an architecture review, the decisive requirement is alerting when actual or forecasted cost crosses a threshold. Which service or feature meets it most directly?

A. AWS Pricing Calculator
B. Savings Plans
C. AWS Budgets
D. AWS Cost Explorer

**Answer: C ? AWS Budgets.** Budgets supplies threshold alerts; it does not inherently stop resources.

## 138. During an architecture review, the decisive requirement is discounted compute pricing for a consistent usage commitment. Which service or feature meets it most directly?

A. Spot Instances
B. On-Demand pricing
C. Dedicated Hosts
D. Savings Plans

**Answer: D ? Savings Plans.** Savings Plans exchange a usage commitment for eligible compute discounts.

## 139. During an architecture review, the decisive requirement is deep discounts for interruption-tolerant batch compute. Which service or feature meets it most directly?

A. EC2 Spot Instances
B. Reserved Instances
C. Dedicated Instances
D. On-Demand Capacity Reservations

**Answer: A ? EC2 Spot Instances.** Spot uses spare capacity and may be interrupted.

## 140. During an architecture review, the decisive requirement is moving compatible databases with minimal downtime. Which service or feature meets it most directly?

A. AWS Application Migration Service
B. AWS Database Migration Service
C. AWS DataSync
D. AWS Snowball Edge

**Answer: B ? AWS Database Migration Service.** DMS migrates databases using full load and ongoing change replication.

## 141. During an architecture review, the decisive requirement is online transfer of large file datasets to AWS storage. Which service or feature meets it most directly?

A. AWS Snow Family
B. AWS Storage Gateway
C. AWS DataSync
D. AWS DMS

**Answer: C ? AWS DataSync.** DataSync automates online file/object transfer; Snow supports offline transfer.

## 142. During an architecture review, the decisive requirement is offline transfer where network bandwidth is insufficient. Which service or feature meets it most directly?

A. AWS DataSync
B. AWS Direct Connect
C. Amazon Kinesis Data Firehose
D. AWS Snow Family

**Answer: D ? AWS Snow Family.** Snow devices move data physically when online transfer is impractical.

## 143. During an architecture review, the decisive requirement is lifting and shifting servers to AWS. Which service or feature meets it most directly?

A. AWS Application Migration Service
B. AWS DMS
C. AWS Migration Hub only
D. AWS DataSync

**Answer: A ? AWS Application Migration Service.** Application Migration Service replicates source servers for lift-and-shift.

## 144. During an architecture review, the decisive requirement is a hybrid appliance exposing storage protocols backed by AWS. Which service or feature meets it most directly?

A. AWS Snowcone
B. AWS Storage Gateway
C. AWS DataSync
D. Amazon EFS

**Answer: B ? AWS Storage Gateway.** Storage Gateway connects on-premises environments to AWS storage through familiar protocols.

## 145. During an architecture review, the decisive requirement is a data warehouse for complex analytics across large structured datasets. Which service or feature meets it most directly?

A. Amazon DynamoDB
B. Amazon ElastiCache
C. Amazon Redshift
D. Amazon RDS

**Answer: C ? Amazon Redshift.** Redshift is a managed cloud data warehouse optimized for analytics.

## 146. During an architecture review, the decisive requirement is interactive SQL queries directly against data in S3. Which service or feature meets it most directly?

A. Amazon Redshift provisioned cluster
B. Amazon EMR only
C. AWS Glue DataBrew
D. Amazon Athena

**Answer: D ? Amazon Athena.** Athena is serverless query using SQL over S3 data.

## 147. During an architecture review, the decisive requirement is managed caching to reduce database latency. Which service or feature meets it most directly?

A. Amazon ElastiCache
B. Amazon DynamoDB Accelerator only
C. Amazon EFS
D. Amazon OpenSearch Service

**Answer: A ? Amazon ElastiCache.** ElastiCache provides managed Redis/Valkey/Memcached-compatible caching.

## 148. During an architecture review, the decisive requirement is coordinating a multi-step serverless workflow with retries. Which service or feature meets it most directly?

A. AWS Lambda destinations
B. AWS Step Functions
C. Amazon SQS
D. Amazon SNS

**Answer: B ? AWS Step Functions.** Step Functions models workflows and explicit retry/error paths.

## 149. During an architecture review, the decisive requirement is routing application events among services using rules. Which service or feature meets it most directly?

A. Amazon SNS email
B. AWS CloudTrail Lake
C. Amazon EventBridge
D. Amazon SQS

**Answer: C ? Amazon EventBridge.** EventBridge routes events from sources to targets based on rules.

## 150. During an architecture review, the decisive requirement is deploying infrastructure repeatedly from templates. Which service or feature meets it most directly?

A. AWS Config
B. AWS Systems Manager Session Manager
C. AWS Service Catalog only
D. AWS CloudFormation

**Answer: D ? AWS CloudFormation.** CloudFormation declares and provisions stacks consistently.

---
## Coverage and references

Coverage includes cloud value, global infrastructure, compute, containers, networking, storage, databases, integration, security/shared responsibility, monitoring/governance/compliance, cost/support concepts, migration, analytics, and infrastructure as code.

- https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html
- https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
- https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
- https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html
- https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html
- https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
- https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html
- https://aws.amazon.com/premiumsupport/plans/
- https://skillbuilder.aws/learn/94T2BEN85A/aws-cloud-practitioner-essentials/8D79F3AVR7
