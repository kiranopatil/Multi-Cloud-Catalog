# Multi-Cloud Service Comparison

AWS vs GCP vs Azure vs OCI, grouped by capability. 148 capabilities across 14 categories.

`-` marks a provider with no direct first-party equivalent; the cell then reads `— <what to use instead>`.

## Contents

- [Compute](#compute) — 13 rows
- [Storage](#storage) — 12 rows
- [Database](#database) — 14 rows
- [Networking](#networking) — 18 rows
- [Security & Identity](#security--identity) — 23 rows
- [Migration](#migration) — 4 rows
- [Management & Governance](#management--governance) — 10 rows
- [Serverless & Integration](#serverless--integration) — 10 rows
- [Analytics & Data](#analytics--data) — 8 rows
- [AI & ML](#ai--ml) — 13 rows
- [DevOps & Developer](#devops--developer) — 7 rows
- [Media & End User](#media--end-user) — 5 rows
- [Edge & Hybrid](#edge--hybrid) — 6 rows
- [IoT & Specialized](#iot--specialized) — 5 rows

## Compute

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| ARM-based instances | VMs on Arm CPUs — typically cheaper per hour than comparable x86 shapes. | Graviton | Tau T2A / Axion | Cobalt | Ampere A1 |
| Autoscaling groups | Identically configured VM pools that grow and shrink from a policy. | EC2 Auto Scaling | Managed Instance Groups | VM Scale Sets | Instance Pools |
| Bare metal / dedicated host | Single-tenant physical server — whole host reserved, no hypervisor sharing. | EC2 Bare Metal | Bare Metal Solution | Dedicated Host | Bare Metal |
| Batch jobs | Queue and run short-lived compute jobs without managing servers. | AWS Batch | Batch | Azure Batch | OCI Batch |
| Container registry | Private store for OCI/Docker images, with scanning and signing. | ECR | Artifact Registry | Container Registry | OCIR |
| HPC cluster toolkit | Prebuilt cluster orchestration for tightly-coupled HPC/ML across many nodes. | ParallelCluster | Cluster Toolkit | CycleCloud | OCI HPC |
| Managed Kubernetes | Control plane managed by the provider; you run the worker nodes. | EKS | GKE | AKS | OKE |
| PaaS web hosting | Deploy app code and let the platform handle scaling, patching, and routing. | Elastic Beanstalk | App Engine | App Service | APEX / Visual Builder |
| Serverless containers | Run a container image without a cluster or node management. | Fargate | Cloud Run | Container Apps | Container Instances |
| Serverless functions | Run short code on events; billed per invocation and duration. | Lambda | Cloud Run functions | Azure Functions | OCI Functions |
| Spot / interruptible VMs | Discount VMs that the provider can reclaim when capacity is tight. | Spot Instances | Spot VMs | Spot VMs | Preemptible Instances |
| Virtual machines | On-demand compute instances with your choice of OS, CPU, and memory. | EC2 | Compute Engine | Virtual Machines | Compute |
| VMware as a service | Run existing VMware workloads on hardware operated by the provider. | VMware Cloud on AWS | Cloud VMware Engine | Azure VMware Solution | Oracle Cloud VMware Solution |

## Storage

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| Archive tier | Cheapest storage class for data read rarely and tolerated in hours to retrieve. | S3 Glacier Deep Archive | Archive class | Archive tier | Archive Storage |
| Backup | Policy-driven snapshots/copies across services with retention and restore. | AWS Backup | Backup and DR | Azure Backup | Volume/DB Backup |
| Block storage | Network-attached disks you format and mount to VMs. | EBS | Persistent Disk / Hyperdisk | Managed Disks | Block Volume |
| HPC filesystem | Parallel POSIX filesystem built for many nodes reading and writing at once. | FSx for Lustre | Managed Lustre | Managed Lustre | File Storage with Lustre |
| Managed NFS | Shared POSIX file system many VMs mount over the network. | EFS | Filestore | Azure Files | File Storage |
| Managed SFTP/FTPS | Managed file transfer endpoint that lands uploads in object storage. | Transfer Family | — no managed SFTP; run an SFTP container on GCE or GKE | SFTP on Blob | — no managed SFTP; run an SFTP server on Compute |
| NetApp ONTAP | Fully managed NetApp ONTAP — snapshots, SnapMirror, NFS/SMB/iSCSI. | FSx for NetApp ONTAP | NetApp Volumes | Azure NetApp Files | — no ONTAP service; File Storage and Block Volume cover NFS/iSCSI |
| Object storage | Buckets holding any amount of data via HTTP APIs, with lifecycle policies. | S3 | Cloud Storage | Blob Storage | Object Storage |
| On-prem file sync/gateway | Bridge between on-prem SMB/NFS volumes and cloud storage. | Storage Gateway | — no first-party gateway; Storage Transfer Service or a partner | Azure File Sync | Storage Gateway |
| Online bulk transfer | Managed service to copy large datasets between stores or clouds. | DataSync | Storage Transfer Service | Storage Mover | Data Transfer Service |
| Physical data transfer | Rugged appliance you ship to ingest terabytes/petabytes off-network. | Snowball Edge | Transfer Appliance | Data Box | Data Transfer Appliance |
| Storage analytics | Usage, activity, and protection insights across your buckets and volumes. | S3 Storage Lens | Cloud Storage Insights | Storage Insights | — no analytics product; Object Storage metrics in Monitoring |

## Database

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| CDC replication | Capture commits from a source DB and stream them to another target. | DMS | Datastream | DMS | GoldenGate |
| Data warehouse | Columnar analytics SQL engine on massive datasets. | Redshift | BigQuery | Fabric / Synapse | Autonomous Data Warehouse |
| DB migration | Replicate and convert schemas from one database engine to another. | DMS + SCT | Database Migration Service | Azure Migrate + DMS | ZDM + DMS |
| Document NoSQL | JSON-document store with queries and indexing. | DocumentDB | Firestore | Cosmos DB (NoSQL API) | — no document store; Autonomous JSON Database covers JSON |
| Globally distributed SQL | Relational database with replicas across regions and tunable consistency. | Aurora Global Database | Spanner | Cosmos DB | Globally Distributed DB |
| Graph database | Store and query highly connected data as nodes and edges. | Neptune | — no graph engine; BigQuery or Neo4j from Marketplace | Cosmos DB (Gremlin) | — no graph engine; Oracle Database property graphs cover it |
| High-performance Postgres/MySQL | Managed DB with a faster storage/compute engine than stock MySQL/Postgres. | Aurora | AlloyDB | SQL Managed Instance | MySQL HeatWave |
| In-memory cache | Sub-millisecond key-value store placed in front of slower databases. | ElastiCache / MemoryDB | Memorystore | Azure Managed Redis | — no managed Redis; Redis on Compute or Coherence |
| Key-value NoSQL | Millisecond key-value store with no fixed schema. | DynamoDB | Bigtable | Cosmos DB (Table API) | OCI NoSQL Database |
| Ledger DB | Append-only, cryptographically verifiable journal of changes. | — QLDB retired July 2025; Aurora or DynamoDB with an audit trail | — no ledger service; append-only BigQuery tables plus audit logs | SQL ledger tables | Blockchain Platform |
| Managed relational DB | Provider-run MySQL/PostgreSQL/SQL Server/Oracle with backups and failover. | RDS | Cloud SQL | Azure SQL Database | Base Database Service |
| Managed search | Search engine with full-text, faceting, and vector relevance. | OpenSearch Service | Vertex AI Search | Azure AI Search | OCI Search |
| Time-series DB | Optimized storage and queries for timestamped metrics and events. | Timestream | Bigtable pattern | Data Explorer | — no dedicated TSDB; Oracle Database or MySQL HeatWave |
| Wide-column / Cassandra | Distributed wide-column store for huge write-heavy tables. | Keyspaces | Bigtable | Managed Cassandra | — no Cassandra service; run it yourself on Compute or OKE |

## Networking

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| CDN | Cache content at edge points of presence close to users. | CloudFront | Cloud CDN / Media CDN | Front Door CDN | Web App Acceleration |
| Client/remote VPN | VPN endpoint that puts individual laptops/devices inside the VPC/VNet. | Client VPN | — no managed client VPN; IAP TCP forwarding replaces it | VPN Gateway (P2S) | Client VPN |
| DDoS protection | Always-on traffic scrubbing to absorb volumetric attacks. | Shield | Cloud Armor | DDoS Protection | DDoS Protection |
| Dedicated private link | Private fiber or circuit from your data center to the cloud — no public internet. | Direct Connect | Cloud Interconnect | ExpressRoute | FastConnect |
| DNS | Managed authoritative DNS zones, records, and health checks. | Route 53 | Cloud DNS | Azure DNS | OCI DNS |
| DNS traffic steering | Route DNS answers by latency, geography, weights, or health. | Route 53 policies | Traffic Director | Traffic Manager | Traffic Management |
| Global anycast entry | Single global IP that steers users to the nearest healthy region. | Global Accelerator | Global LB | Azure Front Door | Traffic Management |
| L4 load balancer | Routes TCP/UDP connections to backends by IP and port. | Network Load Balancer | Cloud Load Balancing | Load Balancer | Network Load Balancer |
| L7 load balancer | Routes HTTP(S) by path, host, or header and terminates TLS. | Application Load Balancer | Cloud Load Balancing | Application Gateway | Load Balancer |
| Managed bastion | Jump host for SSH/RDP without exposing instances publicly. | SSM Session Manager | IAP TCP forwarding | Azure Bastion | OCI Bastion |
| NAT gateway | Outbound-internet egress for private subnets; blocks unsolicited inbound. | NAT Gateway | Cloud NAT | NAT Gateway | NAT Gateway |
| Network firewall | Stateful L3–L7 firewall enforcing rules on VPC traffic. | Network Firewall | Cloud NGFW | Azure Firewall | Network Firewall |
| Private service endpoint | Reach a provider service over the private network instead of the internet. | PrivateLink | Private Service Connect | Private Link | Service Gateway |
| Service mesh | Sidecar/L7 control for service-to-service traffic, mTLS, and retries. | VPC Lattice | Traffic Director | Istio add-on | — no first-party mesh; run Istio on OKE |
| Site-to-site VPN | IPsec tunnel linking your network to the VPC/VNet. | Site-to-Site VPN | HA VPN | VPN Gateway | Site-to-Site VPN |
| Transit / network hub | Central router connecting many VPCs, VPNs, and on-prem links. | Transit Gateway | Network Connectivity Center | Virtual WAN | DRG |
| Virtual network | Isolated private network with subnets, route tables, and ACLs. | VPC | VPC | Virtual Network | VCN |
| WAF | Inspects HTTP(S) traffic and blocks common attacks and bots. | AWS WAF | Cloud Armor | App Gateway / Front Door WAF | OCI WAF |

## Security & Identity

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| Audit logging | Record who called which API, when, and from where. | CloudTrail | Cloud Audit Logs | Activity Log | OCI Audit |
| Bot defense | Challenge or block automated traffic on web forms and login pages. | WAF Bot Control | reCAPTCHA Enterprise | Front Door | OCI WAF |
| Certificate management | Issue, renew, and deploy TLS certificates (public or private CA). | ACM / Private CA | CA Service | Key Vault | Certificates |
| Cross-account resource sharing | Shares a resource with another account without copying it. | Resource Access Manager | — no single sharing service; shared VPC plus IAM | Azure Lighthouse | Cross-tenancy policies |
| CSPM / posture | Continuously check cloud config against benchmarks and surface risk. | Security Hub | Security Command Center | Defender for Cloud | Cloud Guard |
| Hardware HSM | Single-tenant hardware module for key generation and signing. | CloudHSM | Cloud HSM | Managed HSM | Cloud HSM |
| IAM | Identities, roles, and policies defining who can do what. | IAM | Cloud IAM | Microsoft Entra ID | OCI IAM |
| Identity store (users and groups) | Where human identities live, with groups and directory attributes. | IAM + Identity Center | Cloud Identity | Microsoft Entra ID | IAM Identity Domains |
| Just-in-time privileged access | Elevates a role only for a window, usually behind an approval. | — no first-party JIT; Identity Center plus approvals | Privileged Access Manager | Entra PIM | Access Governance |
| Key management | Managed encryption keys with rotation, audit, and envelope encryption. | KMS | Cloud KMS | Key Vault | OCI Vault |
| Least-privilege analysis | Finds unused or overly broad permissions and suggests tighter ones. | IAM Access Analyzer | Policy Intelligence | Entra Permissions Management | Cloud Guard IAM findings |
| Multi-factor authentication | Requires a second factor, optionally conditional on risk or location. | IAM MFA | Cloud Identity 2SV | Entra Conditional Access | MFA in Identity Domains |
| Org / account hierarchy | Group accounts/projects into folders/org units with inherited controls. | Organizations | Resource Manager | Management Groups | Tenancy + Compartments |
| Permission policy model | How access grants are written and evaluated on a resource. | IAM policies (JSON) | IAM allow/deny policies | Azure RBAC | Compartment policies |
| Policy guardrails | Declarative rules that prevent or flag non-compliant resources. | Config / SCPs | Org Policy Service | Azure Policy | Security Zones |
| Secrets | Store API keys and passwords and rotate them without hardcoding. | Secrets Manager | Secret Manager | Key Vault | OCI Vault |
| Sensitive data / DLP | Discover, classify, and mask sensitive data at rest or in motion. | Macie | Sensitive Data Protection | Microsoft Purview | Data Safe |
| SIEM / SOAR | Aggregate security logs, correlate alerts, and automate response. | Security Hub + partners | Chronicle | Microsoft Sentinel | Logging Analytics |
| SSO / federation | One login to many accounts/projects via your identity provider. | IAM Identity Center | Cloud Identity | Entra ID | IAM Identity Domains |
| Threat detection | Find anomalous API calls, crypto-mining, and compromised credentials. | GuardDuty | SCC Threat Detection | Defender for Cloud | Cloud Guard |
| Vulnerability scanning | Scan hosts, containers, and images for known CVEs. | Inspector | Artifact Analysis | Defender for Cloud | Vulnerability Scanning |
| Workload identity without keys | Gives VMs, containers, and pipelines credentials with no stored secret. | IAM Roles + STS | Workload Identity Federation | Managed Identities + Workload ID | Instance / Resource Principals |
| Zero-trust app access | Authenticate/authorize users before they reach private apps — no VPN. | Verified Access | Identity-Aware Proxy | Entra Private Access | ZPR + Bastion |

## Migration

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| DR orchestration | Plan, test, and run failover of whole app stacks to another region. | Elastic Disaster Recovery | Backup and DR | Site Recovery | Full Stack DR |
| Mainframe modernization | Rehost, replatform, or refactor legacy mainframe applications. | Mainframe Modernization | Mainframe Assessment Tool | — no dedicated service; partners plus Azure Migrate | — no dedicated service; partners handle rehosting |
| Migration assessment | Inventory, cost, and plan a migration before moving anything. | Migration Evaluator | Migration Center | Azure Migrate | Cloud Migration Advisor |
| Server lift-and-shift | Replicate live VMs/apps to the cloud continuously, then cut over. | Application Migration Service | Migrate to Virtual Machines | Azure Migrate | Oracle Cloud Migrations |

## Management & Governance

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| Architecture review | Structured checklist against the provider's well-architected pillars. | Well-Architected Tool | Architecture Framework | Well-Architected Review | Cloud Advisor |
| Chaos engineering | Inject controlled failures to test resilience. | Fault Injection Simulator | — no managed chaos service; open-source Chaos Toolkit | Chaos Studio | — no managed chaos service; fault injection on OKE |
| Cost management | Track spend, set budgets/alerts, forecast, and optimize. | Cost Explorer + Budgets | Cloud Billing + Budgets | Cost Management | Cost Management |
| Distributed tracing | Follow one request across services with timing and errors. | X-Ray | Cloud Trace | Application Insights | APM |
| Infrastructure as code | Define infrastructure declaratively and apply it repeatably. | CloudFormation / CDK | Infrastructure Manager | ARM / Bicep | Resource Manager |
| Log management | Central log ingest, search, and retention. | CloudWatch Logs | Cloud Logging | Log Analytics | OCI Logging |
| Metrics & alerting | Time-series metrics, dashboards, and threshold or anomaly alarms. | CloudWatch | Cloud Monitoring | Azure Monitor | OCI Monitoring |
| Patch management | Inventory OS/software versions and roll out updates. | Systems Manager | VM Manager | Update Manager | Fleet App Management |
| Resource inventory | Query and audit every resource and its configuration. | Config / Resource Explorer | Cloud Asset Inventory | Resource Graph | OCI Search |
| Right-sizing advice | Recommendations to resize or retire underused resources. | Compute Optimizer | Recommender | Azure Advisor | Cloud Advisor |

## Serverless & Integration

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| API gateway | Managed front door for APIs: routing, auth, throttling. | API Gateway | API Gateway | API Management | OCI API Gateway |
| Event bus | Route events from many sources to many targets by rules. | EventBridge | Eventarc | Event Grid | Events |
| Full API management | Developer portal, quotas, analytics, and policy over APIs. | API Gateway + WAF | Apigee | API Management | OCI API Gateway |
| iPaaS / connectors | Prebuilt connectors to move data between SaaS apps and cloud. | AppFlow | Application Integration | Logic Apps | Oracle Integration Cloud |
| Managed Kafka | Provider-run Kafka for high-throughput event streams. | MSK | Managed Service for Apache Kafka | Event Hubs (Kafka) | OCI Streaming (Kafka API) |
| Message queue | Durable queue decoupling producers from consumers. | SQS | Cloud Tasks | Queue Storage / Service Bus | OCI Queue |
| Pub/sub notifications | Fan-out messages to many subscribers (push, SMS, webhook). | SNS | Pub/Sub | Event Grid | Notifications |
| Real-time web push | Push live updates to browsers/mobile over WebSocket. | AppSync subscriptions | Firebase | SignalR Service | — no managed WebSocket push; run a socket tier on OKE |
| Streaming ingestion | Capture continuous event streams into storage or analytics. | Kinesis Data Streams | Pub/Sub | Event Hubs | OCI Streaming |
| Workflow orchestration | Chain steps, retries, and branching into durable workflows. | Step Functions | Workflows | Logic Apps | OIC / Process Automation |

## Analytics & Data

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| BI & dashboards | Visualize curated data as dashboards and reports. | QuickSight | Looker / Looker Studio | Power BI | Oracle Analytics Cloud |
| Data catalog & governance | Searchable inventory of datasets with lineage and access control. | Lake Formation + Glue Catalog | Dataplex | Microsoft Purview | OCI Data Catalog |
| Data sharing / exchange | Share datasets with partners without copying them. | Data Exchange | Analytics Hub | Data Share | — no data exchange; pre-authenticated Object Storage requests |
| ETL / data integration | Extract, transform, and load data between stores on a schedule. | Glue | Dataflow + Data Fusion | Data Factory | OCI Data Integration |
| Managed Airflow | Provider-run Apache Airflow for DAG scheduling. | MWAA | Cloud Composer | — no managed Airflow; Data Factory or Databricks workflows | — no managed Airflow; Data Integration or Data Flow pipelines |
| Managed Spark | Run Apache Spark clusters without managing nodes. | EMR / EMR Serverless | Dataproc | Databricks / HDInsight | OCI Data Flow |
| Privacy-safe collaboration | Joint analysis across organizations without exposing raw data. | Clean Rooms | BigQuery sharing controls | Fabric data mesh | — no clean room; Data Safe plus compartment isolation |
| Stream processing | Continuous SQL or code over unbounded event streams. | Managed Flink | Dataflow | Stream Analytics | — no managed Flink; Streaming plus Data Flow cover it |

## AI & ML

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| AI coding assistant | Inline code completion and generation in the IDE. | Amazon Q Developer | Gemini Code Assist | GitHub Copilot | Oracle Code Assist |
| Anomaly detection | Flag outliers in time series or events automatically. | Lookout for Metrics | Timeseries Insights | Azure AI Anomaly Detector | OCI Anomaly Detection |
| Conversational agents | Design and deploy voice/text bots with intents and slots. | Lex | Dialogflow CX | Azure AI Bot Service | OCI Digital Assistant |
| Document extraction | Pull text, forms, and tables out of PDFs and scans. | Textract | Document AI | Document Intelligence | Document Understanding |
| End-to-end ML platform | Build, train, tune, deploy, and monitor models in one place. | SageMaker | Vertex AI | Azure Machine Learning | OCI Data Science |
| Enterprise search | Search internal documents and wikis with relevance ranking. | Kendra | Vertex AI Search | Azure AI Search | OCI Search |
| Forecasting | Predict future values from historical time series. | Forecast | Vertex AI Forecast | Fabric forecasting | OCI Forecasting |
| Foundation model access | Call hosted LLMs and diffusion models via API. | Bedrock | Vertex AI (Gemini) | Azure OpenAI | OCI Generative AI |
| Human review loop | Route low-confidence ML predictions to people for review. | Augmented AI (A2I) | — no A2I equivalent; Document AI review or build on Pub/Sub | — no review-loop service; Azure AI Foundry plus Functions | — no review-loop service; build on OCI Functions |
| NLP | Detect entities, sentiment, language, and topics in text. | Comprehend | Natural Language API | Azure AI Language | OCI Language |
| Recommendations | Personalized product/content suggestions from behavior data. | Personalize | Recommendations AI | Azure AI Personalizer | — no recommender service; OCI Data Science builds one |
| Speech-to-text / TTS | Convert speech to text and text to natural speech. | Transcribe + Polly | Speech-to-Text + TTS | Azure AI Speech | OCI Speech |
| Vision / image AI | Detect objects, faces, labels, and text in images and video. | Rekognition | Vision AI | Azure AI Vision | OCI Vision |

## DevOps & Developer

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| Artifact repository | Store packages (npm, Maven, PyPI) and container images. | CodeArtifact | Artifact Registry | Azure Artifacts | OCIR |
| Browser shell | Pre-authenticated CLI shell in the browser with cloud tooling installed. | CloudShell | Cloud Shell | Cloud Shell | OCI Cloud Shell |
| CD / release | Progressive rollout of artifacts to environments with gates and rollback. | CodeDeploy + CodePipeline | Cloud Deploy | Azure Pipelines | OCI DevOps |
| CI builds | Compile, test, and package code on every commit. | CodeBuild | Cloud Build | Azure Pipelines | OCI DevOps |
| Cloud IDE | Browser or managed remote dev environment with cloud SDKs preinstalled. | Cloud9 (deprecated) | Cloud Workstations | VS Code / Codespaces | OCI Code Editor |
| Git hosting | Managed Git repositories with pull requests and access control. | CodeCommit (deprecated) | Cloud Source Repositories | Azure Repos | — DevOps code repositories exist, but most teams use GitHub |
| Supply chain security | Sign images and verify provenance before deployment. | Signer + Inspector | Binary Authorization | Defender for Containers | — no signing service; registry scanning plus policies |

## Media & End User

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| Contact center | Cloud call/chat routing with agents, IVR, and analytics. | Connect | Contact Center AI | Dynamics 365 CC | OCI + Fusion CX |
| Email sending | Transactional and bulk email delivery with bounce and reputation handling. | SES | — no first-party ESP; partners such as SendGrid or Mailgun | Communication Services | — no first-party ESP; Eloqua or a third-party sender |
| Game backend | Managed game servers, matchmaking, and player services. | GameLift | — no managed game backend; build on GKE or Agones | PlayFab | — no managed game backend; self-host on OKE |
| Video streaming | Ingest, transcode, package, and deliver live or VOD video. | IVS / MediaLive | Live Stream API | — Media Services retired in 2024; partner encoders plus Azure CDN | Media Streams |
| Virtual desktop | Hosted Windows/Linux desktops streamed to any device. | WorkSpaces | — no first-party VDI; partners such as Citrix run on GCP | Azure Virtual Desktop | — no first-party VDI; partners or Oracle VDI on OCI |

## Edge & Hybrid

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| Cloud in your data center | Provider-operated hardware and APIs in your own facility. | Outposts | Distributed Cloud Hosted | Azure Stack HCI | Cloud@Customer |
| Hybrid control plane | Manage on-prem and other-cloud resources through the provider's console/API. | Outposts + SSM | GKE Enterprise | Azure Arc | Cloud@Customer |
| Managed blockchain | Hosted ledger/consensus network nodes. | Managed Blockchain | — no managed ledger; self-hosted Fabric on GKE | — no managed ledger; Confidential Ledger covers audit use | Blockchain Platform |
| Metro / low-latency zone | Cloud region extension close to a metro area for low-latency workloads. | Local Zones | Edge zones | Extended zones | — no metro zones; use an availability domain close by |
| Quantum computing | Access to quantum processors and simulators via cloud API. | Braket | — no quantum hardware; Cirq simulators run on Cloud | Azure Quantum | — no quantum service; run simulators on GPU shapes |
| Satellite ground station | Schedule antenna time to downlink satellite data into cloud. | Ground Station | — no ground station; partners downlink into Cloud Storage | Azure Orbital | — no ground station; partners downlink into Object Storage |

## IoT & Specialized

| Capability | What it is | AWS | GCP | Azure | OCI |
|---|---|---|---|---|---|
| Digital twins | Live models of physical assets built from sensor telemetry. | TwinMaker | — no digital-twin service; build on BigQuery and Looker | Azure Digital Twins | — no digital-twin service; Oracle Database plus APEX |
| Industrial monitoring | Vibration/temperature sensors and anomaly alerts for machinery. | Monitron / Lookout | — no industrial monitoring; partner sensors into Pub/Sub | — no first-party sensors; Azure IoT plus partner hardware | — no industrial monitoring; OCI IoT plus partner sensors |
| IoT analytics | Ingest, enrich, and query device telemetry at scale. | IoT Analytics | — no IoT analytics product; Pub/Sub plus Dataflow and BigQuery | IoT Central | — no IoT analytics product; Streaming plus Data Lakehouse |
| IoT device broker | MQTT/HTTPS endpoint devices connect to for messages and shadow state. | IoT Core | — no broker since IoT Core retired in 2023; Pub/Sub plus MQTT bridge | IoT Hub | OCI IoT |
| IoT edge runtime | Run local compute and ML on gateway devices, sync with cloud. | IoT Greengrass | — no first-party edge runtime; Coral or open-source EdgeX | IoT Edge | — no edge runtime product; Roving Edge nodes run OCI locally |

---

## Service counts by provider

| Provider | Services |
|---|---|
| Amazon Web Services (AWS) | 237 |
| Google Cloud Platform (GCP) | 168 |
| Microsoft Azure (Azure) | 184 |
| Oracle Cloud Infrastructure (OCI) | 133 |
