# An Overview of Cloud Computing

## What is cloud computing?

Cloud computing means renting computing resources over the internet instead of buying and operating all the hardware yourself. A cloud provider runs data centers containing servers, storage, and networking equipment. You choose the resources you need through a website, command-line tool, or API, and typically pay according to how much you use.

Think of it like utilities:

- **On-premises computing** is like owning a generator and maintaining it yourself.
- **Cloud computing** is like using the electricity grid and paying for measured consumption.

The analogy is useful, but not perfect: cloud bills can include many separate resources, and stopping one resource does not necessarily stop charges for related resources.

Cloud computing can help you start quickly, scale up or down, reach users in different places, and use managed services. It does **not** automatically make a system cheaper, secure, reliable, or easy to operate. Those outcomes depend on design and management.

## The basic building blocks

| Building block          | What it means                                      | Beginner example                                          |
| ----------------------- | -------------------------------------------------- | --------------------------------------------------------- |
| **Compute**             | A place to run instructions                        | A virtual machine, a web application, or a function       |
| **Storage**             | A place to keep files or disks                     | Images in object storage or a disk attached to a VM       |
| **Database**            | A service for structured or application data       | A managed PostgreSQL database                             |
| **Networking**          | How services and users communicate                 | A private network, firewall rules, and a public endpoint  |
| **Identity and access** | Who or what is allowed to do which actions         | A role allowing an application to read one storage bucket |
| **Observability**       | Information to understand service health and usage | Logs, metrics, traces, and alerts                         |

### Regions, zones, and edges

- A **region** is a geographic area containing cloud infrastructure. Examples include a region near a user base or one that meets a data-location requirement.
- A **zone** is an isolated location within a region. Spreading a service across zones can reduce the effect of a local infrastructure failure, but may add cost and complexity.
- An **edge location** serves content or traffic closer to users, often through a content delivery network (CDN).

Choose a region based on user latency, legal or data-residency needs, service availability, and price. A service's features and price can vary by region. Replicating data across regions can improve resilience but may add storage and data-transfer charges.

## Ways to use the cloud

### Service models

| Model                                  | You manage                                                    | Provider manages                                                                 | Example                                   |
| -------------------------------------- | ------------------------------------------------------------- | -------------------------------------------------------------------------------- | ----------------------------------------- |
| **IaaS (Infrastructure as a Service)** | Operating system, applications, and much of the configuration | Physical data center, hardware, and virtualization                               | A virtual machine                         |
| **PaaS (Platform as a Service)**       | Application code and its configuration                        | Most operating system and runtime maintenance                                    | A managed web app or application platform |
| **Serverless**                         | Function or application code and its triggers                 | Server provisioning and much of the scaling                                      | An event-triggered function               |
| **SaaS (Software as a Service)**       | How you use and configure the product                         | The application and its underlying infrastructure                                | Hosted email or an online document editor |
| **Containers**                         | Container image, application, and deployment settings         | Depends on whether you choose a managed container platform or manage the cluster | A containerized web API                   |

“Serverless” does not mean there are no servers. It means the provider hides most server management. You may still pay for requests, execution time, memory, networking, logs, and supporting resources.

### Deployment approaches

- **Public cloud:** services run in a provider's cloud environment.
- **Private cloud:** cloud-like infrastructure is dedicated to one organization.
- **Hybrid cloud:** a combination of private or on-premises infrastructure and public cloud.
- **Multi-cloud:** using services from more than one public cloud provider.

For a first project, one provider and a small set of managed services is usually easier to understand than a multi-cloud design.

## AWS, Google Cloud, and Azure demystified

AWS (Amazon Web Services), Google Cloud (often abbreviated GCP), and Microsoft Azure are three large cloud platforms. They all provide compute, storage, databases, networking, identity, security, analytics, and monitoring. Their product names and interfaces differ, but the basic concepts are largely transferable.

| Need                          | AWS                         | Google Cloud                       | Microsoft Azure                                               |
| ----------------------------- | --------------------------- | ---------------------------------- | ------------------------------------------------------------- |
| Virtual machines              | Amazon EC2                  | Compute Engine                     | Virtual Machines                                              |
| Functions                     | AWS Lambda                  | Cloud Run functions                | Azure Functions                                               |
| Managed web apps / containers | AWS App Runner, ECS, or EKS | Cloud Run or GKE                   | App Service, Container Apps, or AKS                           |
| Object storage                | Amazon S3                   | Cloud Storage                      | Blob Storage                                                  |
| Managed relational database   | Amazon RDS / Aurora         | Cloud SQL / AlloyDB                | Azure SQL Database / Azure Database for PostgreSQL            |
| NoSQL database                | DynamoDB                    | Firestore / Bigtable               | Cosmos DB                                                     |
| Private networking            | Amazon VPC                  | Virtual Private Cloud (VPC)        | Virtual Network (VNet)                                        |
| Content delivery              | Amazon CloudFront           | Cloud CDN                          | Azure Front Door / Azure CDN                                  |
| Identity and permissions      | AWS IAM                     | Cloud IAM                          | Microsoft Entra ID and Azure role-based access control (RBAC) |
| Secrets and encryption keys   | AWS Secrets Manager / KMS   | Secret Manager / Cloud KMS         | Key Vault                                                     |
| Logs and monitoring           | Amazon CloudWatch           | Cloud Monitoring and Cloud Logging | Azure Monitor and Log Analytics                               |
| Messaging / events            | SQS, SNS, EventBridge       | Pub/Sub                            | Service Bus, Event Grid, Event Hubs                           |
| Data analytics warehouse      | Amazon Redshift             | BigQuery                           | Microsoft Fabric / Azure Synapse Analytics                    |

This is a conceptual comparison, not a promise that each product has identical behavior, features, limits, or price. Check the documentation for a service before choosing it.

### A small example architecture

Imagine a simple appointment-booking website:

1. A CDN delivers the website's static files to a visitor.
2. A managed application platform runs the website's API.
3. A managed relational database stores appointments.
4. An object-storage bucket holds uploaded documents.
5. Identity and access rules restrict which services can reach the database and bucket.
6. Monitoring collects application errors and service health.
7. A budget and billing alerts help the owner notice rising costs.

The same architecture can be built with a combination of AWS, Google Cloud, or Azure services from the table above. For a beginner prototype, use sample data and avoid exposing a database or storage bucket directly to the public internet.

## What does cloud computing cost?

Cloud prices are not one flat monthly fee. A service's bill can depend on:

- **Time and capacity:** instance size, number of instances, runtime, or minimum provisioned capacity.
- **Storage:** amount stored, storage class, number of operations, backups, and snapshots.
- **Requests:** API calls, function invocations, or database operations.
- **Network traffic:** particularly data transferred out to the internet, between regions, or through gateways and load balancers.
- **Supporting services:** logs, metrics, security features, public IP addresses, DNS, and managed control planes.
- **Location and purchase option:** region, on-demand rates, discounts, and commitments.

An estimate is not an invoice. Free tiers and trial credits have eligibility rules and limits; exceeding a limit or using an ineligible service can lead to charges. **Budgets and billing alerts notify you; they are not necessarily hard spending caps and may arrive after usage has occurred.** Quotas limit resource usage, not necessarily its dollar cost.

### Cost-control checklist for a beginner

1. **Estimate before deployment.** Use the official calculators, choose the intended region, and model realistic usage rather than just the happy path.
2. **Create billing alerts early.** Set small thresholds while learning and check the billing dashboard regularly.
3. **Start with the smallest suitable resource.** Scale only after measuring actual demand.
4. **Prefer managed or serverless services thoughtfully.** They can reduce maintenance, but high or continuous usage may make another option cheaper.
5. **Turn off what you are not using.** Schedule development VMs to stop outside working hours. Check what stopping a resource does—and does not—stop charging for.
6. **Delete temporary resources deliberately.** A deleted VM may leave disks, snapshots, backups, IP addresses, or logs behind. Confirm the full resource list and billing view after a lab.
7. **Watch data transfer.** Keep communicating services in the same region when appropriate, avoid unnecessary downloads, and check egress and cross-region rates.
8. **Set log retention and storage lifecycle rules.** Verbose logs and old backups can grow silently; do not remove data needed for security, compliance, or recovery.
9. **Tag or label resources.** Use project, owner, and environment labels to find and attribute spending.
10. **Review discounts only after usage is understood.** Long-term commitments can reduce unit costs but may lock you into paying for capacity you no longer need.
11. **Protect the account.** Enable multi-factor authentication, use least-privilege access, and avoid placing credentials in source code.

### Common “hidden” cost traps

- An idle VM can continue billing for compute until it is stopped or deleted.
- A stopped VM may still have billable disks, snapshots, reserved IP addresses, or related backups.
- A database, NAT gateway, load balancer, or cluster may have hourly or minimum charges even when application traffic is low.
- Internet egress, cross-region replication, and data-processing services can add charges that are easy to miss in a compute-only estimate.
- High-volume logging, metrics retention, and tracing can become a meaningful part of the bill.
- An autoscaling service can scale up rapidly in response to traffic, retries, a misconfiguration, or abuse.
- Free-tier allowances and promotional credits can expire, exclude some services or regions, or be exhausted.

Use the providers' calculators and billing pages for current pricing. Rates, free offers, and calculator behavior change; do not copy old prices from a tutorial into a real budget.

## Practical example: estimate a monthly bill locally

The following Python program is a small **offline estimator**, not a cloud deployment tool or an official pricing calculator. It multiplies usage assumptions by unit rates you look up in the provider calculator. It includes compute, storage, requests, and outbound data transfer so you remember to think beyond VM cost. It deliberately does not pretend to calculate every provider-specific charge.

Save the extracted script as [cloud_cost_estimator.py](./cloud_cost_estimator.py). It uses only Python's standard library and does not connect to a cloud account.

```python
#!/usr/bin/env python3
# Use Python 3 when running this file directly on Unix-like systems.
"""Estimate a few monthly cloud costs using rates supplied by the user."""  # Describe the script's purpose.

import argparse  # Read usage and price assumptions from command-line arguments.


def non_negative_float(value):  # Define a parser that accepts numeric values of zero or more.
    """Convert an argument to a non-negative float or report a clear input error."""  # Document this helper.
    number = float(value)  # Convert the text provided on the command line into a number.
    if number < 0:  # Reject negative usage values and rates.
        raise argparse.ArgumentTypeError("value must be zero or greater")  # Show a helpful command-line error.
    return number  # Give argparse the validated numeric value.


def main():  # Define the program entry point.
    parser = argparse.ArgumentParser(description="Estimate selected monthly cloud costs.")  # Create the command-line parser.
    parser.add_argument("--compute-hours", required=True, type=non_negative_float, help="Billable compute hours in the month.")  # Accept estimated compute hours.
    parser.add_argument("--compute-hourly-rate", required=True, type=non_negative_float, help="Price per compute hour in your chosen currency.")  # Accept the compute unit price.
    parser.add_argument("--storage-gb-month", required=True, type=non_negative_float, help="Average billable storage in GB-months.")  # Accept estimated stored capacity.
    parser.add_argument("--storage-rate-per-gb-month", required=True, type=non_negative_float, help="Price per GB-month in your chosen currency.")  # Accept the storage unit price.
    parser.add_argument("--requests-million", required=True, type=non_negative_float, help="Billable requests, expressed in millions.")  # Accept request volume in millions.
    parser.add_argument("--price-per-million-requests", required=True, type=non_negative_float, help="Price per million requests in your chosen currency.")  # Accept the request unit price.
    parser.add_argument("--egress-gb", required=True, type=non_negative_float, help="Estimated outbound internet transfer in GB.")  # Accept estimated outbound data volume.
    parser.add_argument("--egress-rate-per-gb", required=True, type=non_negative_float, help="Price per outbound GB in your chosen currency.")  # Accept the outbound transfer unit price.
    parser.add_argument("--currency", default="USD", help="Currency label used for every rate (default: USD).")  # Let the user label the rates consistently.
    args = parser.parse_args()  # Validate the supplied command-line arguments and store them.

    compute_cost = args.compute_hours * args.compute_hourly_rate  # Estimate compute charges from hours and hourly rate.
    storage_cost = args.storage_gb_month * args.storage_rate_per_gb_month  # Estimate storage charges from capacity and monthly rate.
    request_cost = args.requests_million * args.price_per_million_requests  # Estimate request charges from millions of requests and unit rate.
    egress_cost = args.egress_gb * args.egress_rate_per_gb  # Estimate outbound data charges from GB and rate per GB.
    line_items = {  # Group the calculated categories so they can be printed consistently.
        "Compute": compute_cost,  # Add the estimated compute amount to the output.
        "Storage": storage_cost,  # Add the estimated storage amount to the output.
        "Requests": request_cost,  # Add the estimated request amount to the output.
        "Outbound data": egress_cost,  # Add the estimated outbound data amount to the output.
    }  # Finish creating the category-to-cost mapping.
    total = sum(line_items.values())  # Add the selected categories to get a partial estimate.

    print("Illustrative monthly estimate (not a provider quote):")  # Label the output to avoid confusing it with an invoice.
    for label, amount in line_items.items():  # Visit each category and its calculated amount.
        print(f"  {label:14} {args.currency} {amount:,.2f}")  # Print one formatted estimate line.
    print(f"  {'Subtotal':14} {args.currency} {total:,.2f}")  # Print the subtotal for the included categories.
    print("Excluded: taxes, discounts, free-tier rules, backups, IPs, gateways, logs, and other services.")  # Name important omissions.
    print("Check current regional prices and billing details in your provider console.")  # Remind the user to verify their assumptions.


if __name__ == "__main__":  # Run the entry point only when this file is executed directly.
    main()  # Start the command-line program.
```

For example, after checking the relevant regional rates in a provider's calculator, run this from the folder containing the file:

```text
python cloud_cost_estimator.py --compute-hours 100 --compute-hourly-rate 0.05 --storage-gb-month 20 --storage-rate-per-gb-month 0.02 --requests-million 1 --price-per-million-requests 0.40 --egress-gb 5 --egress-rate-per-gb 0.09
```

These are **made-up demonstration rates**, not current AWS, Google Cloud, or Azure prices. Replace every rate with one from the relevant provider calculator, and make sure all rates use the same currency. The output is only a subtotal for the four categories shown. For a real estimate, also account for the service-specific items listed above.

## A safe first learning path

1. Learn basic networking, Linux or Windows administration, and identity concepts.
2. Pick one provider and create a learning project or subscription with MFA enabled.
3. Configure a small budget and billing alerts before creating resources.
4. Build a tiny application using sample data and one or two managed services.
5. Keep secrets out of the code; give each service only the permissions it needs.
6. Observe usage and costs, then stop or delete test resources and verify the remaining billable resources.
7. Explore another provider by mapping the concepts—not just memorizing product names.

## Official pricing resources

These pages can help you check current rates and estimate a specific design:

- [AWS pricing and AWS Pricing Calculator](https://aws.amazon.com/pricing/)
- [Google Cloud pricing and Pricing Calculator](https://cloud.google.com/pricing)
- [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)

Always confirm the selected region, service tier, usage assumptions, and billing terms before deploying anything that could incur charges.
