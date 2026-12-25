# Ranked next research questions

Final bounded desk-research handoff, **2026-12-25**. No further topics, runtime,
new CI, dependencies, infrastructure or cloud-account work is authorized by
this list. Ranking is this review's proposed priority, not an owner decision.
Source links and upstream statements reviewed on that date; none establishes
candidate conformance. See [index](README.md) for the seven completed topics.

## Ranked topics

| Rank | Proposed focused topic | Question / deliverable | Leads and evidence | Exit / decision needed |
| --- | --- | --- | --- | --- |
| 1 | Coherent restore manifests and independent recovery authority | What exact catalog checkpoint, object versions, identity and key versions define one restorable lakehouse snapshot? | [DR analysis](DURABILITY-DR.md), [Iceberg reliability](https://iceberg.apache.org/docs/latest/reliability/), restic/rustic for protected filesystem bundles and rclone for object transport | Runbook and manifest schema first; later restore proof in approved owning repo; select recovery SLOs |
| 2 | Reachability, GC and immutable retention across layers | Who may delete source files referenced by table snapshots, lakeFS branches, Nessie commits, object versions or backups? | [Versioning sources](PAPERS-LAYOUTS-VERSIONING.md), [Iceberg procedures](https://iceberg.apache.org/docs/latest/spark-procedures/), [lakeFS model](https://docs.lakefs.io/understand/model.html) | One retention/hold ownership model with migration/rollback fences; avoid two uncoordinated garbage collectors |
| 3 | Physical failure domains and repair admission | Which shards share a host, controller, rack, site, code rollout or key service, and can a degraded cluster finish repair under peak load? | [Ford/Copysets](PAPERS-LAYOUTS-VERSIONING.md), [CRUSH](https://docs.ceph.com/en/umbrella/rados/operations/crush-map/), [RustFS placement](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/placement-repair-invariants.md) | Placement inventory + repair/spare-capacity budget; measured repair tail before durability objectives |
| 4 | KMS/root/seal recovery and cryptographic inventory | Can retained objects still be decrypted after losing the entire primary identity/KMS site? Which hops/keys have observed approved algorithms? | [PQ review](QUANTUM-STORAGE-SECURITY.md), OpenBao [Transit](https://openbao.org/docs/secrets/transit/) and [ML-KEM proposal](https://openbao.org/community/rfcs/transit-mlkem/) | Version-specific supported custody/rotation/escrow design and recovery test contract, no custom cryptography |
| 5 | Metadata CAS and partition history checking | Does real table commit behavior match the catalog contract during DB failover, ambiguous acknowledgements and gateway retries? | [Distributed comparison](DISTRIBUTED-DESIGNS.md); [Jepsen published analyses](https://jepsen.io/analyses) as methodology leads | Candidate-neutral secure-behavior histories in existing approved conformance lane; no new runtime job from this list |
| 6 | Online migration and persistent-format compatibility | Can we fence writers, compare shadows, move references and safely roll back after new formats have been written? | Zephyr / BlueStore / [Iceberg migration](PAPERS-LAYOUTS-VERSIONING.md), [rclone](https://rclone.org/docs/) | Explicit authority/cutover/rollback protocol, preservation of versions/locks/metadata; copy success alone insufficient |
| 7 | Model-based storage validation beyond crash smoke tests | Which executable specification catches namespace/GC/format regressions before deployment? | ShardStore [SOSP'21](AWS-S3-INTERNALS.md); Fernando et al., [S3 Express validation](https://www.amazon.science/publications/validating-a-high-performance-cloud-object-store-with-lightweight-formal-methods), 2026 | Evaluate reference-model/state-history approach using existing budget; full 2026 publication venue/text review still pending |
| 8 | Retention, deletion and data residency | How do legal hold, retention expiry, tenant deletion and key retirement apply to replicas, caches, catalog history and backups? | [Object Lock public contract](AWS-S3-INTERNALS.md), [Iceberg spec](https://iceberg.apache.org/spec/), [OPA policy](https://www.openpolicyagent.org/docs) | Owner policy and applicable jurisdiction first; technical policy matrix with auditable completion, no legal compliance claim |
| 9 | Capacity admission, quotas and tenant accounting | What is billable: logical bytes, physical parity, old versions, cache, repair/replication traffic? How do quotas preserve repair reserve? | [Category gaps](CATEGORIES.md), [OpenCost](https://opencost.io/docs/) (infrastructure cost allocation), Ceph RGW usage/quota concepts | Separate infrastructure showback from tenant object billing; reconciled event/usage ledger and deletion policy |
| 10 | End-to-end observability and causal event replay | Can an operator trace a catalog commit through STS, object writes, checksums, repair and replication without logging secrets? | [OpenTelemetry](https://opentelemetry.io/docs/), Prometheus/Loki and Kafka/Debezium in [register](CATEGORIES.md) | Bounded-cardinality signals, audit/event identity, replay/dedup contract and measured missing-event behavior |
| 11 | Host integrity and physical power loss | Which durable-ack/flush promises survive physical failure, not only SIGKILL? How are raw BlueStore and supported filesystems compared fairly? | [Host/EC2 plan](HOST-FILESYSTEM-EC2.md), [fio project](https://github.com/axboe/fio), [xfstests](https://git.kernel.org/pub/scm/fs/xfs/xfstests-dev.git/) as later tool leads | Authorized lab/CI plan with external acknowledged ledger and exact device firmware; no local acquisition/runs here |
| 12 | Shared cache isolation and table maintenance economics | Which immutable cache key, tenant authority and scheduling policy prevents stale reads and GC interference? | [lakeFS architecture](https://docs.lakefs.io/concepts/architecture/), JuiceFS/Alluxio register, Tectonic/Hudi/Lakehouse papers in [bibliography](PAPERS-LAYOUTS-VERSIONING.md) | First quantify reuse, small-file distribution and maintenance load; Alluxio maintenance-channel evidence remains unresolved |
| 13 | Lower-repair-bandwidth codes and heterogeneous media | Does a supported LRC/Clay profile improve repair completion after counting helper fan-in, subpacketization and CPU? | Azure LRC, Clay and regenerating-code [sources](PAPERS-LAYOUTS-VERSIONING.md), Ceph EC plugin docs | Supported pinned configuration and failure-pattern analysis before any benchmark; dual-model calculator is not an LRC model |

## New project/category leads are not new dependencies

The new categories above include restore-manifest coordination, retention/deletion
policy, model-based validation, recovery admission and usage reconciliation.
Project facts below are narrow upstream descriptions, not adoption decisions:

- **OpenCost** describes infrastructure/container cost allocation; it is not
  automatically a tenant S3 billing ledger ([upstream overview](https://opencost.io/docs/)).
- **OpenTelemetry** describes collection/export of traces, metrics and logs;
  storage engine support, privacy and correlation need exact instrumentation
  review ([upstream documentation](https://opentelemetry.io/docs/)).
- **Jepsen** publishes system/version-specific consistency analyses; they do not
  establish a pass/fail for our untested shortlist ([analysis register](https://jepsen.io/analyses)).
- **fio / xfstests** are host I/O/filesystem test leads, not distributed-object
  conformance or physical power-cut proof ([fio](https://github.com/axboe/fio),
  [xfstests upstream](https://git.kernel.org/pub/scm/fs/xfs/xfstests-dev.git/)).

License, latest release/date, dependencies and maintenance admission for these
additional leads are **not found in this bounded follow-up survey**; investigate
in their own topics before proposing any tool. They supplement the dated
31-project taxonomy, not the other worker's landscape/reserve files. No package,
action, image or scanner is added by naming a lead.

## Categories with no adopted qualified platform answer found

Assessment against [requirements](../REQUIREMENTS.md), pinned sibling architecture
and [category analysis](CATEGORIES.md), **2026-12-25**:

- Independent coherent backup/restore and cross-site DR, including catalog/key
  recovery and observed RPO/RTO; retained volumes and local copies are partial.
- External KMS/root/escrow design and complete internal-hop PQ/identity evidence;
  native TLS library support does not close these.
- Qualified immutability/retention policy and scrub-coverage/repair SLO.
- Shared cache; lineage; billable metering; integrated quota/admission policy.
- End-to-end event delivery/replay and adopted table-maintenance/GC scheduling.
- Qualified online migration/persistent-format rollback.

“No answer found” does not claim upstream lacks those features. Lakekeeper/davit
already cover catalog/vending/access roles; SeaweedFS remains the current engine.
Replacing it does not automatically supply the missing operational components.

## Numbers to carry into planning

Derived, not measured; full assumptions and sources in [Durability/DR](DURABILITY-DR.md):
2% annualized disk event rate, independent disjoint groups, fully protected data,
24 h repair parameter (proxy window / serial Markov mean repair time), no
metadata/latent/domain/software loss. **Planning uses the MORE PESSIMISTIC of
proxy and serial-repair Markov approximation**, not the proxy alone. The latter
loss intensity is approximately m! larger: 2x for r=3/RS4+2 and 24x for RS10+4.

| Logical data | Three replicas: annual planning loss | RS4+2: annual planning loss | RS10+4: annual planning loss |
| --- | --- | --- | --- |
| 10 TB | 3.602927378e-10 | 7.205854731e-9 | 4.331355593e-14 |
| 1 PB | 1.801463673e-8 | 9.367610745e-8 | 2.165677797e-13 |
| 10 PB | 1.801463527e-7 | 9.007314390e-7 | 2.165677797e-12 |

All displayed planning values select the serial-repair Markov approximation;
the [full comparison](DURABILITY-DR.md) retains both probability columns, group
counts, hand calculations and cited repair assumptions. The tool reports both
and retains legacy proxy nines separately from `planning_model_nines`.
These are not service durability estimates. A hypothetical .001/year destructive
site hazard imposes about `.0009995` annual loss without a separate site copy.
At 1 GB/s useful restore bandwidth: 10 TB 2.78 h; 1 PB 11.57 days; 10 PB 115.74 days.

[EC2 plan](HOST-FILESYSTEM-EC2.md): Linux us-east-1 public on-demand inputs reviewed
2026-12-25, six 4-hour rows on both native architectures: **about $44.86** in
compute and root/data volumes; four complete repeated matrices **$179.44**.
Transfer, services, taxes and persistent retention excluded; final all-in estimate
not found. No AWS resources were accessed or created.

[Quantum gaps](QUANTUM-STORAGE-SECURITY.md): complete negotiated internal-hop hybrid
and identity coverage; supported profile controls in actual consumers; PQ signing
across artifacts/PKI/tokens; stored wrapping/seal/backup-key migration; independent
KMS recovery. Commercial hybrid-pq is not a strict CNSA/FIPS qualification.

## Evidence limits and coordinator handoff

- Source/documentation research only. No candidate binary/image acquired, no
  scanner/container/cloud/runtime/architecture/benchmark or physical fault test.
  Local arithmetic/documentation tests and existing PR lint are the only checks.
- The original Reed–Solomon paper's legal open full text was not found; a publisher
  record and separately identified academic explanation are retained. Full current
  proprietary S3 protocols/encoding parameters and independent durability audit
  were not found. Full deep-dive videos were not watched or used for invented detail.
- KMS integration, supported profiles and token algorithms need exact build/config
  and negotiated observations. Standards metadata is not interoperability proof;
  current scoped NSA acquisition obligations/newer FAQ version remain unresolved.
- Project register metadata is a dated latest-stable API observation, not a
  complete license or maintainer audit. Missing official-release channels and
  NOASSERTION licenses remain explicit; no version is guessed.
- Published designs and vendor claims have not been independently reproduced.
  Model nines and price arithmetic do not close R-DUR or R-OPS gates. The calculator
  does not include real topology/copysets, correlated hazards or object-level LSEs.
- No new unpublished security flaw was discovered in this document-only review.
  No candidate security pass is claimed. Further implementation belongs to later
  approved work; no merges/settings/main push or sibling file edits were made.

Stop point: topic 8 completes this bounded worker assignment. Coordinator review
should prioritize ranks 1–4 and resolve owner SLOs/license/shortlist decisions
already queued in [DECISIONS](../DECISIONS.md), without interpreting these PRs as
approval to deploy, switch stores or run AWS experiments.
