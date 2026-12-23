# AWS Regions & Availability Zones

## Quick overview

AWS data centers are organized into **Regions** and **Availability Zones (AZs)**.

| Term                  | What it is                                                                                                    | Used for                                                                                                   |
| --------------------- | ------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **AWS Region**        | A separate geographic area containing multiple AZs, such as `us-east-1` (N. Virginia) or `eu-west-2` (London) | Choosing where resources run, meeting latency and compliance requirements, and improving disaster recovery |
| **Availability Zone** | One or more isolated data centers within a Region, identified as `us-east-1a`, `us-east-1b`, and so on        | Keeping an application available if a single data center or AZ fails                                       |
| **Edge location**     | A separate AWS global location used mainly to cache content and reduce network latency                        | Amazon CloudFront, Route 53, AWS Global Accelerator, and similar edge services                             |

Regions and AZs are **AWS-defined infrastructure boundaries**, not folders or virtual servers. Resources in a Region do not automatically exist in every other Region.

## AWS Regions

An AWS Region is a geographic location that contains at least three physically separated Availability Zones, although the exact number varies by Region.

For example, a Region may contain:

- `ap-southeast-1a`
- `ap-southeast-1b`
- `ap-southeast-1c`

Each Region is isolated as much as possible from the others. Region names are visible in the AWS Management Console and in AWS SDKs or CLI commands.

### What Regions are used for

Regions are used to:

- **Choose a location for infrastructure**: An application in Europe may run in `eu-west-1` or `eu-central-1`.
- **Reduce latency**: Resources placed closer to users generally provide faster responses.
- **Meet legal or regulatory requirements**: Some organizations must keep data in a particular country or jurisdiction.
- **Control failure isolation**: Deploying in multiple Regions protects against a large regional failure.
- **Separate environments**: Development, test, and production workloads can use different Regions, although separate accounts or environments are often preferred.
- **Use local or Region-specific services**: Some AWS services, features, pricing structures, or capacity are not available everywhere.

## Availability Zones

An Availability Zone is a physically separate location inside a Region. AZs have independent power, cooling, and networking, but they are connected through high-speed, low-latency private links.

An AZ is not the same as one server or one building. A large AZ can contain multiple AWS data centers.

### What AZs are used for

AZs are used to build applications that remain available during a local failure.

The usual pattern is to:

1. Deploy servers or containers in at least two AZs.
2. Put a load balancer in front of them.
3. Replicate or synchronize application data between AZs.
4. Use health checks to stop sending traffic to a failed instance or AZ.

For example, an application could run EC2 instances in `us-east-1a` and `us-east-1b`. If `us-east-1a` becomes unavailable, traffic can continue to reach instances in `us-east-1b`.

> Using two or more AZs improves availability, but it does not make an application fault tolerant unless the application, networking, storage, and data are designed for AZ failures.

## Region vs. AZ

| Requirement                   | Region-level choice                                     | AZ-level choice                                                                         |
| ----------------------------- | ------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| Place resources near users    | Choose a Region                                         | Choose which AZs inside that Region to use                                              |
| Survive an AZ failure         | Deploy resources in multiple AZs in the selected Region | Distribute instances across separate AZs                                                |
| Survive a major Region outage | Deploy in at least two Regions                          | A single Region, even with multiple AZs, cannot protect against every Regional disaster |
| Keep data in one country      | Choose an approved Region                               | AZ location is automatically inside the Region                                          |

## Common use cases

### 1. Low-latency web application

A company serving users in western Europe may deploy its application in `eu-west-2` or `eu-west-3`. AWS CloudFront edge locations can additionally cache static content closer to users around the world.

### 2. High availability

A three-tier application can be distributed across AZs:

- Application instances in multiple AZs
- A load balancer spanning those AZs
- A database configured for automatic failover
- Backups in a different AZ or Region

### 3. Disaster recovery

An organization may run an application in one primary Region and a smaller recovery copy in a second Region. If the primary Region fails, traffic can be moved to the recovery Region.

Different disaster recovery strategies provide different trade-offs:

| Strategy                   | Typical cost    | Recovery time |
| -------------------------- | --------------- | ------------- |
| Backup and restore         | Lowest          | Longest       |
| Pilot light                | Low to moderate | Moderate      |
| Warm standby               | Moderate        | Short         |
| Multi-Region active-active | Highest         | Shortest      |

### 4. Regulatory and data residency

A bank or healthcare organization may be required to store sensitive data in a specific country or Region. AWS Region selection is the first step; access controls, encryption, and auditing are also required.

### 5. Global service

A global video or retail service may combine:

- Multiple Regional deployments
- Amazon Route 53 for DNS routing
- CloudFront for cached content
- Regional databases or replicated data
- Load balancers and health checks

## How to choose a Region

Consider these factors before creating resources:

1. **Latency**: Measure response time from the target users to candidate Regions.
2. **Compliance**: Confirm that the Region satisfies legal and organizational rules.
3. **Service availability**: Make sure the required AWS services and features exist in that Region.
4. **Cost**: AWS prices, taxes, and data transfer charges can differ between Regions.
5. **Disaster recovery**: Choose a separate Region for recovery, ideally outside the primary Region's common risk area.
6. **Data transfer**: Moving data between Regions or out of AWS usually costs more and is slower.
7. **Operational needs**: Consider whether the team can monitor, support, and update resources in that location.

The closest Region is not always the best choice. The correct Region balances latency, cost, compliance, availability, and service requirements.

## Data, networking, and replication

- **Data is not automatically replicated across Regions.** Services such as S3 can be configured for cross-Region replication, and databases can be configured for cross-Region replicas.
- **Many resources are Regional.** EC2 instances, load balancers, databases, and many other resources belong to a specific Region.
- **Some resources are AZ-specific.** EC2 instances and subnets run in a specific AZ. An Elastic IP in the current EC2 experience is Regional and can be associated across AZs in that Region.
- **IAM is primarily global.** AWS Identity and Access Management users and policies are not limited to one Region, although the resources they manage are.
- **Route 53 is a global service.** It can route users to resources in one or more Regions.
- **Data transfer matters.** AZ-to-AZ, cross-Region, internet, and service transfer patterns can have different costs.

## Important beginner concepts

- **AZ names are mapped differently per AWS account.** `us-east-1a` in one account might represent a different physical AZ than `us-east-1a` in another account. Use AZ IDs when you need to compare the exact physical location across accounts.
- **Do not assume one Region is enough for every risk.** AZs protect against many local failures, but a Region-level outage can still affect every AZ in that Region.
- **A single subnet is usually tied to one AZ.** The same subnet does not extend across AZs.
- **Public and private subnets exist inside AZs.** Public connectivity is controlled by route tables and internet gateways, not by the AZ name.
- **Availability is only one reliability concern.** Backups, monitoring, security, scaling, and tested recovery procedures are also required.
- **Do not place all resources into one AZ.** A power or network problem in that AZ can take the service offline.

## Simple deployment example

A typical beginner architecture for a highly available web application might be:

```text
Users
  |
  v
Route 53 / CloudFront
  |
  v
Application Load Balancer
  |
  +--> EC2 or containers in AZ-A
  |
  +--> EC2 or containers in AZ-B

             |
             v
  Database with standby or replica
```

This architecture keeps the application running if one AZ fails. For a Region-wide disaster recovery plan, the database, application configuration, infrastructure templates, and backups would also be available in a second Region.

## Key terms

- **Region code**: The identifier AWS uses for a Region, such as `us-east-1`.
- **AZ name**: An account-specific AZ identifier, such as `us-east-1a`.
- **AZ ID**: A consistent physical-AZ identifier used across AWS accounts.
- **Local Zone**: An AWS infrastructure location near a major city that brings selected AWS services closer to users.
- **Wavelength Zone**: AWS infrastructure integrated with a telecommunications provider's 5G network for very low-latency mobile applications.
- **Outpost**: AWS infrastructure installed in a customer's on-premises location.
- **Edge location**: A location used to deliver data or security features with low latency, especially for CloudFront.

## Beginner checklist

Before deploying, ask:

- [ ] Which AWS Region is closest to my users and permitted by policy?
- [ ] Is the required AWS service available in that Region?
- [ ] Are resources distributed across at least two AZs?
- [ ] Is the database replicated or backed up?
- [ ] Can AWS route traffic away from a failed AZ?
- [ ] Do I need a second Region for disaster recovery?
- [ ] Have I estimated Regional, AZ, and cross-Region data transfer costs?
- [ ] Have I defined the recovery time and recovery point objectives?
