# Service lifecycle notes

Generated 16 Dec 2026, 08:12 UTC from `data/*.py` by `build.py` — do not edit by hand.

Of 722 services in the catalog, 31 are not plain `active`.

| Status | Count | Meaning |
|---|---|---|
| `retired` | 18 | Shut down, or past end of support. |
| `deprecated` | 10 | Still running, but closed to new customers or no longer receiving features. |
| `legacy` | 3 | Superseded by a newer service; existing deployments keep working. |
| `active` | 691 | Generally available. |

## Retired

Shut down, or past end of support.

| Provider | Service | Category | Note |
|---|---|---|---|
| AWS | App Mesh | Networking | End of support September 2026; move to VPC Lattice or an Istio-based mesh |
| AWS | CodeStar | DevOps & Developer | Discontinued July 2024; replaced by CodeCatalyst |
| AWS | Elemental MediaStore | Media & End User | Retired November 2024; S3 with CloudFront covers the same role |
| AWS | Honeycode | Media & End User | Shut down in 2024 with no migration path offered |
| AWS | Kinesis Data Analytics | Analytics & Data | Superseded by Amazon Managed Service for Apache Flink |
| AWS | OpsWorks | Management & Governance | Chef and Puppet services reached end of life in May 2024 |
| AWS | QLDB | Database | End of support July 2025; pair Aurora or DynamoDB with an audit trail instead |
| AWS | RoboMaker | IoT & Specialized | End of support September 2025; no direct replacement for simulation |
| AWS | S3 Object Lambda | Storage | End of support November 2025; use Lambda with S3 events instead |
| AWS | Snowmobile | Migration | Discontinued in 2024; large transfers now go through Snowball Edge |
| AWS | WorkDocs | Media & End User | End of life April 2025; migrate content to S3 or SharePoint |
| Azure | Azure Blueprints | Security & Identity | Retired July 2026; use Template Specs and Deployment Stacks |
| Azure | Azure Database for MariaDB | Database | Retired September 2025; migrate to MySQL Flexible Server |
| Azure | Azure Kinect | IoT & Specialized | Discontinued in 2021; successors come from partners |
| Azure | Azure Media Services | Media & End User | Retired June 2024 with no first-party replacement |
| Azure | Azure Percept | IoT & Specialized | Discontinued in 2023; edge AI now runs on Stack Edge or partner hardware |
| Azure | Spatial Anchors | IoT & Specialized | Retired in 2024; Object Anchors continues for model-based AR |
| GCP | Cloud IoT Core | IoT & Specialized | Shut down August 2023 with no first-party broker replacement |

## Deprecated

Still running, but closed to new customers or no longer receiving features.

| Provider | Service | Category | Note |
|---|---|---|---|
| AWS | Cloud9 | DevOps & Developer | Closed to new customers; use CodeCatalyst or a local IDE |
| AWS | CodeCommit | DevOps & Developer | Closed to new customers in 2024; existing repositories keep working |
| AWS | CodeGuru | DevOps & Developer | Closed to new customers; Amazon Q Developer covers code review |
| AWS | Data Pipeline | Analytics & Data | Maintenance mode only; use Step Functions or Glue for new pipelines |
| AWS | Server Migration Service | Migration | Closed to new customers; Application Migration Service (MGN) replaces it |
| AWS | Wickr | Media & End User | Consumer Wickr was shut down; enterprise Wickr is being wound down |
| Azure | Azure Cache for Redis | Database | Older service being retired; migrate to Azure Managed Redis |
| Azure | Azure CDN | Networking | Being consolidated into Azure Front Door; start new work there |
| GCP | Cloud Source Repositories | DevOps & Developer | Closed to new customers June 2024; migrate to GitHub or GitLab |
| GCP | Container Registry | DevOps & Developer | Frozen in favour of Artifact Registry; migrate existing images |

## Legacy

Superseded by a newer service; existing deployments keep working.

| Provider | Service | Category | Note |
|---|---|---|---|
| AWS | Classic Load Balancer | Networking | Legacy ELB; new designs should use ALB or NLB |
| GCP | Firebase Realtime Database | Database | Legacy product; new projects should use Firestore instead |
| GCP | Preemptible VMs | Compute | Legacy and being retired; use Spot VMs for new workloads |

## How status is decided

- `retired` — the service no longer accepts new work, or its published end-of-support
  date has passed as of the date above.
- `deprecated` — new customers cannot sign up, or the provider has announced a
  replacement and stopped adding features.
- `legacy` — still available and supported, but a newer service is the default choice.
- `active` — everything else, including services that were only renamed.

Renamed services stay `active`; the former name lives in the note.
