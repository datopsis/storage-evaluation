# EC2 performance benchmark plan and cost model

Design dated **2026-12-26**. No AWS access, resource creation, artifact acquisition,
new dependency, playbook or benchmark run is authorized by this document.
All numerical workload, timing, budget and retention values below are **proposed
planning choices**, not measured capacity or owner-approved limits.

Authority: owner O5, 2026-12-26, in
[the coordinator's decision record](https://github.com/datopsis/storage-evaluation/blob/89cc548c001a9079cd222a50dedcb881b4f4f504/docs/DECISIONS.md).
The same record's O4 requires scores for every candidate, including failed
must-haves; scans are evidence, not admission. A conformance or scan failure
therefore does not silently remove performance cells. Record the failure beside
performance evidence; any isolated execution safety exception goes to the owner.
Provisioning and every AWS action belong to `datopsis/aws-infrastructure`, which
asks the owner **before anything is created**. This repository supplies this plan,
[AWS requirements](AWS-REQUIREMENTS.md) and [Ansible design](ANSIBLE-DESIGN.md).
PLAN.md and DECISIONS.md on this research stack predate O4/O5; they are not edited here.

## Evidence and tool boundary

Requirement sources are [R-PERF-001/002](REQUIREMENTS.md#performance), with
[R-S3-001/002/005](REQUIREMENTS.md#s3-and-iceberg) and
[R-DUR-001–005](REQUIREMENTS.md#durability-and-availability).
The [operation inventory](S3-OPERATIONS.md), reviewed 2026-12-25, has incomplete
client traces. These workloads are Iceberg-shaped hypotheses, not claimed
measurements of the production request distribution. Replacing a hypothesis
with measured client weights changes the workload key.

Tool candidates below are upstream descriptions/licenses checked **2026-12-26**.
Choose one S3 generator, then implement only its missing operations in the
candidate-neutral harness; do not run two generators for the same question.
Published capabilities are not native execution evidence. Native builds, exact
versions, per-architecture digests and supported operations are **not verified**.

| Tool | License source | Proposed purpose | Approval status |
| --- | --- | --- | --- |
| warp | [AGPL-3.0 license](https://github.com/minio/warp/blob/master/LICENSE); [S3 tool](https://github.com/minio/warp) | First choice for common S3 PUT/GET/mixed tests; verify Range, LIST and multipart controls at the selected pin | **needs owner approval**: new dependency, unchanged standalone service/tool only |
| elbencho | [GPL-3.0 license](https://github.com/breuner/elbencho/blob/master/LICENSE); [file/object/block tool](https://github.com/breuner/elbencho) | Alternative when explicit block/filesystem/S3 comparison is needed; not an additional default run | **needs owner approval**: new dependency |
| fio | [GPL-2.0 license family](https://github.com/axboe/fio/blob/master/COPYING); [raw I/O tool](https://github.com/axboe/fio) | Optional diagnostic for disk bottlenecks, on disposable devices before deployment only | **needs owner approval**: new dependency; deferred, outside priced matrix |

Moving documentation links establish tool identity/license only; approved execution
must lock immutable versions and hashes. Missing Range/STS support is not a reason
to omit a requirement: propose a pinned harness extension for separate review.
No tool is installed by this PR.

## Workload families and cell definition

A **cell** is one candidate/backend configuration, topology, native architecture
and workload family. Each W1–W7 cell contains **five statistical repeats**, each with
four concurrency points **1, 8, 32, 128** in a balanced randomized order. Those
submeasurements are mandatory parts of one accepted result, not new cells that
can be skipped individually. Keep the random seed and per-point measurements.
All operations use the same TLS/authentication profile and pinned payload seed;
no unsigned or insecure shortcut. Record negotiated TLS and credential lifetime.

For W1/W2/W7 use equal request counts across **1, 8, 64, 256 MiB** objects,
random order; retain per-size histograms as well as aggregate useful MiB/s.
This is a fixed mixed-size workload, not isolated-size maximum throughput.
Isolated sizes would be new cells and require a new priced plan. Start with a
**24 GiB logical payload corpus**, fixed object count/seed/manifest, and enforce
<=60% physical data-device occupancy including redundancy, metadata and repair
reserve. For write workloads recycle a bounded key set; cleanup/GC and occupancy
must reach the declared baseline before each repeat. Record unachievable resets.

| ID | Lakehouse operation and proposed workload | Requirement | Per-cell time envelope including all five repeats |
| --- | --- | --- | --- |
| W1 | PUT immutable Parquet-shaped objects, four sizes above; exact-byte validation outside timed region | R-PERF-001 | 2 h |
| W2 | Full GET, same sizes/corpus; randomized keys; report useful bytes, wire bytes and cache state | R-PERF-001 | 2 h |
| W3 | GET suffix Range of 8 KiB and 64 KiB (equal counts) from 64/256 MiB objects; footer-shaped, verify Content-Range and exact bytes | R-PERF-001; R-S3-001 | 2 h |
| W4 | Metadata workload: equal PUT/GET/HEAD/DELETE counts on seeded 4/64 KiB objects; separate STS issuance submeasurement at each concurrency where supported | R-PERF-001/002 | 2 h |
| W5 | ListObjectsV2 on 200,000 keys over table prefixes, page size 1,000, prefix/delimiter/continuation cases; record complete traversal latency and page latency | R-PERF-002; R-S3-002 | 2 h |
| W6 | Multipart 256 MiB upload with 16 MiB parts; complete, list-parts and abort paths separately; concurrency denotes uploads, cap total in-flight parts at 128 | R-PERF-001; R-S3-005 | 2 h |
| W7 | Mixed 70% full GET, 20% PUT, 10% footer Range by request count; separate reader/writer metrics and concurrency sweep | R-PERF-001/002 | 2 h |
| W8 | Fixed concurrency 32 mixed W7 foreground: healthy baseline, one storage node unavailable, rejoin/replacement and full repair, five fault/recovery cycles | R-DUR-001/004; R-PERF-001/002 | 4 h |

W4 times metadata and STS in separate 60-second measurement windows within each
2-minute measurement point; do not blend their latency distributions. If a
candidate lacks STS, record that submeasurement as requirement not met; retain
metadata measurements. W5 may not finish a traversal in a window: report counts
and right-censored completion, never fabricate completion latency. W6 reports
completed/aborted uploads, per-part latency, errors and outstanding cleanup.
W8 has no concurrency sweep: five cycles, each bounded at 30 minutes including
its own untimed healthy warm-up. A repair exceeding that is right-censored and
the cell incomplete for repair duration, not evidence of fast repair. No automatic
paid retry or longer run; submit a distinct costed extension to the owner.

For W8 follow the external acknowledged-object inventory, quorum/placement and
metadata checks in [durability/DR](research/DURABILITY-DR.md#candidate-scheme-mapping)
and [distributed designs](research/DISTRIBUTED-DESIGNS.md#how-the-engines-compose-these-mechanisms),
reviewed 2026-12-25. Measure degraded useful throughput, error rate, p99, repair
bytes/s, elapsed repair and time to restored redundancy. Rejoin alone is not
repair completion. Process/node isolation uses approved guest controls; instance
replacement or volume actions are performed only by the infrastructure agent.
No multi-AZ, physical-power-loss or durability-nines claim follows from W8.

## Matrix, exclusions and pruning

Candidate pins and platform publication evidence come from
[screening, 2026-12-25](SCREENING.md#release-pins); deployment support is **not
verified**. Scheme feasibility comes from
[host layouts](research/HOST-FILESYSTEM-EC2.md#per-engine-host-boundary) and
[durability mapping](research/DURABILITY-DR.md#candidate-scheme-mapping), both
reviewed 2026-12-25. All rows below expand into separate homogeneous **amd64
and arm64 native** runs. Never mix architectures or use emulation.

The naive request is **5 candidate/front-end choices × 3 topology categories
(single / three-node / EC) × 2 architectures × 8 workloads = 240 cells**.
EC's node count is scheme-specific, not three nodes. Versity is a front gateway,
not an independent durability engine. Exact support uncertainties remain visible.

| Candidate/front end | Single-node category | Three-node category | EC category | Retained cells, both arches |
| --- | --- | --- | --- | --- |
| SeaweedFS | Retain W1–W7, 1 storage host | Retain W1–W8, 3 storage hosts, three replicas plus HA metadata | Defer all: sealed-volume 10+4 needs 14 hosts for independent shards. W1/W6 on sealed payload are N/A (not mutable EC writes); W2/W3/W8 later need conversion/metadata design | 30 |
| RustFS | Defer W1–W7: diagnostic only, distributed row answers primary question. W8 N/A: no independent node to lose | Defer: three-host supported erasure-set geometry not found in reviewed evidence; do not invent it | Retain W1–W8, 6 storage hosts, proposed 4+2, one independent drive/host; exact set/parity support must be verified before approval | 16 |
| Garage | Defer W1–W7: low redundancy adds little to primary replicated comparison. W8 N/A on one host | Retain W1–W8, 3 storage hosts, replication factor 3 | N/A: EC support not found at screened pin | 16 |
| Ceph RGW | Defer W1–W7: co-located RADOS is a diagnostic, not independent-host durability. W8 N/A | Retain W1–W8, 3 storage hosts, replicated pools/host failure domains | Retain W2/W3/W7/W8, 6 storage hosts, 4+2 data pool; metadata/index pools replicated. Defer W1/W4/W5/W6 to avoid duplicating API coverage before evidence warrants it | 24 |
| Versity over SeaweedFS | Retain W3/W4/W7: 1 gateway host + 1 SeaweedFS backend host, compared with direct SeaweedFS single-node results. Defer W1/W2/W5/W6 as redundant gateway coverage. W8 N/A for independent backend-node repair | Defer: no HA backend or multi-gateway scaling question yet; not a new replicated store | N/A as a gateway EC scheme; a chosen EC backend would be a separately keyed composite | 6 |
| Total | | | | **92** |

Thus **148 cells removed or deferred; 92 retained** (460 repeats). Deferred does
not mean unsupported or eliminated. All N/A/deferred outcomes remain in the
planner, with the reasons above. SeaweedFS EC and any supported alternate RustFS
layout can be added only with new keys, explicit topology evidence and pricing.
No failed Gate or scan is used to prune this matrix (O4).

The **minimum useful subset is 40 cells / 200 repeats**: W1/W3/W4/W7 for
SeaweedFS three-node, RustFS six-node, Garage three-node, Ceph three-node, on both
arches (32 cells), plus Versity W3/W7 and matching direct SeaweedFS single-node
W3/W7 on both arches (8 cells). This covers all four engines and a paired gateway
overhead comparison while deferring standalone full GET, LIST,
multipart and all degraded/rebuild work. Those requirements stay **not verified**;
this subset cannot select a durability finalist. Full-matrix totals include this
subset; accepted subset cells are never charged/run again to complete the matrix.

## Statistics and environmental controls

Five repeats give a first view of between-run spread without buying ten runs
before variance is known. Five is a budgeted screening choice, not a power
calculation or proof of significance. Randomize candidate order per block;
measure the same SeaweedFS baseline on comparable hosts, subject to the result
reuse rule below. Comparisons across different days must show their timestamps
and environmental differences; do not purchase unchanged baselines for convenience.

For W1–W7 each repeat/concurrency point discards **1 minute warm-up**, then
measures **2 minutes** (5 × 4 × 3 = 60 minutes/cell). Budget another **30 minutes
provision/host prep/deploy**, **20 minutes preload/reset**, **10 minutes collect
and teardown**, total **2 h**. W8 budgets 150 minutes cycles plus 90 minutes
setup/preload/collection/teardown = **4 h**. These are deadlines, not promises.
If setup/reset exceeds the allocation, stop and record incomplete results; the
budget is not extended silently. Compare operation counts before trusting tails.

Report median throughput across five repeats at each concurrency/operation/size;
request latency p50/p95/p99 **within each repeat**, median and min–max of those
quantiles, throughput min–max and IQR. Preserve histograms/sample counts/errors,
including timeouts and retry latency, so coordinated omission or client retries
are visible. A p99 with fewer than 10,000 operations is labeled insufficient-tail
sample; don't combine unrelated operations/repeats into a flattering percentile.
Do not report a five-sample p99 as a request latency. No significance claim with
five repeats alone. Unexpected spread creates an explicit investigation proposal,
not an automatic rerun or deletion of a slow repeat.

Fresh disposable data volumes/filesystems start each cell. Within a cell, reuse
those devices for five repeats with identical seeded namespace/occupancy reset,
no accepted previous-candidate data. Record reuse, trim/discard policy, GC and
compaction completion. Start each repeat with the same declared cold-cache reset,
then label measurements **warm after warm-up**; this is not guaranteed uncached
media throughput (24 GiB can fit aggregate cluster RAM). A truly cold-read, aged,
full-volume or fresh-per-repeat experiment changes the workload and is deferred.
Never wipe/reformat during a measurement. Preload cost is included above.

Dedicated here means exclusive benchmark guests with no unrelated workloads,
**not AWS Dedicated Hosts or bare metal**. The inherited prices are shared-tenancy
On-Demand. If the owner requires physical tenancy isolation, its rate is **not
found** and this entire compute estimate needs replacement before approval.
Use one AZ, the m7 family, fixed placement strategy, identical storage caps and
runtime limits; only native m7i/m7g differs for architecture. Cross-architecture
results describe CPU/platform differences, not pure compiler effects.

Record instance IDs/type, AZ/placement and tenancy, CPU model/microcode visible to
guest, boot ID, AMI ID, kernel, architecture, runtime, filesystem/mkfs version,
mount options, scheduler, sysctls, time offset, root/data volume IDs, size/IOPS/
throughput/encryption, network limits, candidate artifacts/config, background GC,
CPU steal/utilization, memory, NIC/EBS throughput/queue latency and client CPU.
Noisy neighbors cannot be ruled out by a placement group. Flag steal, throttling,
client saturation or concurrent work; preserve all data and require explicit
invalidation before another paid attempt. Instrumentation and thresholds are
part of the frozen workload spec. Initial proposed thresholds: time offset >10 ms,
steal >1% over a measured window or sustained client CPU >85% => environmental
quality warning and no unqualified capacity claim. If client-bound, a larger
client is a newly costed/keyed experiment, never a silent substitution.

## Cost model: dated inputs, bounds and unknowns

USD, Linux shared-tenancy On-Demand, **us-east-1**. Inherited price review
**2026-12-25** from
[HOST-FILESYSTEM-EC2 price inputs](research/HOST-FILESYSTEM-EC2.md#test-matrix-and-cost-arithmetic-future-plan-only):
**m7i.xlarge $0.2016/instance-hour**, **m7g.xlarge $0.1632/instance-hour**,
**gp3 $0.08/GiB-month**, using **730 h/month**, baseline **3,000 IOPS /
125 MiB/s**. These are planning inputs from the cited public sources, not a quote;
the infrastructure agent must verify every rate before owner approval. No account
was accessed to verify them here.

Every storage host has 20 GiB gp3 root + 200 GiB gp3 data. Ceph uses the data
device raw; others use their supported filesystem. Metadata shares the budgeted
data device with explicitly partitioned paths/LVs as required; a separate physical
metadata device is a changed storage design, not free extra capacity. The
SeaweedFS three-node filer backend is an unresolved approval prerequisite below.
The Versity gateway has root20 only; its backend has root20+data200. **One separate
load-generator host of the same architecture/type has root20** in every row;
it also stages logs. No extra always-on controller is included: use the existing
infrastructure control plane. If a paid controller is needed, quote it separately.

```text
H = 2 hours for W1..W7; 4 hours for W8; includes five repeats + overhead
N = all running instances, including gateway and load generator
G = all gp3 GiB, including root volumes on every running instance
C_cell = sum(instance_hours_i * rate_i)
       + sum(gp3_GiB_hours * 0.08 / 730)
       + sum(extra_IOPS_hours * approved_IOPS_rate)
       + sum(extra_throughput_hours * approved_throughput_rate)
       + same_AZ_GB * verified_same_AZ_rate
       + export_GB * verified_export_rate
       + snapshot_GiB_hours * verified_snapshot_rate
       + log_ingest_GB * verified_ingest_rate + retained_GB_hours * verified_retention_rate
       + control_plane/endpoints/bastion/alarm_cost
C_campaign = sum(C_cell for cells requiring execution) + separately quoted shared costs
```

No extra IOPS/throughput are requested; their quantities and incremental cost are
**0**, not an unverified paid tier. No snapshots or managed log ingestion are
requested (quantity **0**). Logs are files on the included roots, capped at
**2 GiB/cell**, compressed/redacted raw export capped at **1 GiB/cell**, retained
**7 days** outside EC2. Retained EBS after cell teardown: **0 GiB-hours**.
Overflow stops collection safely with explicit truncation/incomplete status.
Full matrix export ceiling: **92 GiB**, minimum subset **40 GiB**.

Same-AZ private-IP traffic must stay off NAT/public routing, including replication
and repair. Its applicable rate in the inherited inputs is **not found**; it is
**not assumed to be zero**. Plan a byte ceiling per cell from the approved instance
NIC limit × timed/preload interval, including replication and retries; that limit
and ceiling are **not found** pending the infrastructure quote. Enforce the quoted
byte ceiling in the harness. Endpoint/SSM/bastion, export, artifact retention and
alarm rates are also **not found**. Verify network paths, byte ceilings and all
these rates before approval. A nonzero or unknown amount cannot disappear into a
claimed all-in estimate. No public IPv4, NAT, multi-AZ or inter-region traffic is
requested; these would require revised requirements/costing.

Tables below are **compute + EBS subtotals only**, before the unknown terms above.
They deliberately charge teardown after every cell, with no free idle time or
speculative sharing discount. Values rounded only for display; totals use unrounded
arithmetic. All five repeats are already included; do **not** multiply again by five.

| Cell class | N / G | Hours ordinary / W8 | Ordinary amd64 / arm64 | W8 amd64 / arm64 |
| --- | --- | --- | --- | --- |
| Single SeaweedFS + load | 2 / 240 GiB | 2 / N/A | $0.8590 / $0.7054 | N/A: independent backend-node repair absent |
| Three storage + load | 4 / 680 GiB | 2 / 4 | $1.7618 / $1.4546 | $3.5237 / $2.9093 |
| Six storage + load | 7 / 1,340 GiB | 2 / 4 | $3.1161 / $2.5785 | $6.2322 / $5.1570 |
| Versity + single backend + load | 3 / 260 GiB | 2 / N/A | $1.2666 / $1.0362 | N/A: independent backend-node repair absent |

Example: three-node amd64 W1 = `2*4*.2016 + 2*680*.08/730 = $1.761841096`.

| Candidate / topology | Cells both arches | Instance-hours both arches | gp3 GiB-hours both arches | amd64 subtotal | arm64 subtotal | Both |
| --- | --- | --- | --- | --- | --- | --- |
| SeaweedFS single | 14 | 56 | 6,720 | $6.0130 | $4.9378 | $10.9508 |
| SeaweedFS three | 16 | 144 | 24,480 | $15.8566 | $13.0918 | $28.9483 |
| RustFS six EC | 16 | 252 | 48,240 | $28.0449 | $23.2065 | $51.2514 |
| Garage three | 16 | 144 | 24,480 | $15.8566 | $13.0918 | $28.9483 |
| Ceph three | 16 | 144 | 24,480 | $15.8566 | $13.0918 | $28.9483 |
| Ceph six EC | 8 | 140 | 26,800 | $15.5805 | $12.8925 | $28.4730 |
| Versity over SeaweedFS single | 6 | 36 | 3,120 | $3.7998 | $3.1086 | $6.9083 |
| Full retained matrix | **92** | **916** | **158,320** | **$101.0079** | **$83.4207** | **$184.4285** |

Per-candidate totals: **SeaweedFS $39.8992**, **RustFS $51.2514**,
**Garage $28.9483**, **Ceph $57.4213**, **Versity composite $6.9083**.
Backend cost is included again for the gateway experiments because those are
separate cells; no borrowed backend hours are hidden.

| Approval scope | Cells / repeats | Compute + EBS | Proposed reserve for unpriced terms | Planning envelope | Proposed hard cumulative cap |
| --- | --- | --- | --- | --- | --- |
| Minimum useful subset | 40 / 200 | **$69.1105** | $25.00 | **$94.1105** | **$100** |
| Full retained matrix, includes subset | 92 / 460 | **$184.4285** | $50.00 | **$234.4285** | **$250** |

The reserves are **budget choices, not sourced prices**. An all-in quoted total
is **not found** until infrastructure prices the unknowns; the $94.11/$234.43
envelopes are not approval-ready quotes. If verified unknown costs exceed the
reserve, or any dependency/topology remains unresolved, block execution and
return a revised dry-run to the owner. Completing the full matrix after the
minimum subset uses the same cumulative $250 cap, not an additional $250.

Provision **one cell at a time** (max seven benchmark guests in the retained
matrix). Controller must refuse a launch if spent + conservatively accrued spend
+ worst-case remaining lifetime/transfer/export/teardown cost exceeds the approved
cap. Include quote rounding/tax if applicable; tax rate **not found**. Stop load
at the approved cell deadline, start teardown early enough to fit it, and have
an infrastructure-owned absolute expiry of **2 h ordinary / 4 h W8**, covering
volumes and every associated billable resource. No budget rollover or implicit
extension. Budget alarms at 50/80/100% are secondary notification controls; the
hard guard is the preflight ledger plus independent expiry/cleanup reconciler.
The infrastructure agent must demonstrate that enforcement design before asking
for creation. An AWS alarm is not treated as an instantaneous spending cutoff.

## Skip unchanged: result identity and planner contract

The result key is **SHA-256 over** a versioned canonical JSON manifest, UTF-8, sorted
object keys, stable ordered arrays, explicit units, no timestamps/credentials in
input identity, no nonfinite numbers. Hash referenced files' contents/digests,
not paths alone. Missing input => blocked, never an empty default. Include:

- Candidate name, release/source commit and architecture-specific artifact digest;
  gateway **and backend**, all metadata services, proxy/runtime/fixture artifacts.
- Effective candidate config (secret values excluded, credential policy/profile
  included), placement/replication/EC/quorum/metadata topology and endpoint layout.
- Native architecture, instance type for **all roles**, tenancy/AZ/placement class,
  CPU platform constraints, AMI ID, kernel, filesystem/mkfs and mount options,
  scheduler/sysctls, runtime and time-sync configuration.
- Disk type/size/IOPS/throughput, encryption profile, root/data layout, cache/reset/
  freshness/occupancy policy and preload corpus digest.
- Load tool immutable version/digest, workload manifest including sizes, mixes,
  concurrency, seeds, warm-up, duration, repeats, retry/timeout/auth/TLS settings,
  metrics instrumentation, quality thresholds and fault/repair procedure.
- **Benchmark harness commit**, resolved once per cell's actual execution bundle,
  including shared host/run/collection roles. Use the last commit changing the
  content-addressed benchmark bundle, not repository HEAD. Also hash the bundle
  tree; record repository HEAD separately as provenance. A shared harness change
  invalidates its dependents; a role exclusive to another candidate does not.

Record actual instance/volume IDs and time/boot IDs as result provenance, outside
the key: disposable replacements with identical controlled specs are statistical
repeat environments, not different requested cells. Unexpected CPU/kernel/config
changes must block or produce a new key; don't silently accept environment drift.
AMI IDs differ by architecture and make distinct keys. Price/quote dates are in
the plan, outside the performance key, so repricing alone does not rerun results.

**Proposed maximum accepted-result age: 90 days** from completed_at UTC. An older
result is marked stale (historical evidence retained) and can enter the next
approved dry-run. No periodic reruns. Owner can explicitly invalidate a result
with a dated reason and scope; failed conformance alone is not automatic
performance invalidation. Never overwrite accepted results or raw evidence.

Proposed committed summaries:
`evidence/perf/<candidate>/<key>/summary.json`, with schema version, canonical
inputs/key, completed_at, per-repeat/per-point histograms/statistics/counts,
quality/correctness outcomes, invalidation history, approval/CI IDs, environment
provenance, actual cost/usage and raw artifact IDs/checksums/expiry. Acceptance is
reviewed via PR after completeness and byte-correctness/quality validation;
failed/incomplete attempts are kept separately, never a cache hit. Security Gate
status is a separate dimension. No committed credentials or raw private keys.
Raw data/logs live in redacted, access-controlled CI artifacts or approved storage,
with seven-day retention; no S3 permissions on the guests. If expired raw evidence
is necessary to audit acceptance, explicitly invalidate with a reason rather than
silently rerunning on artifact expiry. JSON summaries retain enough distributions
for ordinary comparison after expiry.

Planner design (not implemented here):

1. Expand the selected matrix deterministically, preserving N/A/deferred reasons.
   Resolve every immutable artifact, topology and environmental input. Block
   unresolved prerequisites before creating anything.
2. Compute the key per cell. Look up accepted summaries, validation/acceptance
   status, age and explicit invalidations. Report `reuse`, `must-run`, `stale`,
   `blocked` or `N/A/deferred` with the exact reason and matched evidence path.
3. Print a **dry-run before any approval request**: all keys/reasons, count and
   required five-repeat bundle, instance/GiB-hours, byte limits, quote date and
   rates, known/unknown cost terms, reserve, cumulative cap/remaining budget,
   expiry/teardown plan and dependency approvals. Save/hash this plan artifact.
4. Infrastructure asks the owner to approve that exact plan hash and quoted spend.
   Admission rejects changed manifests/quotes, excess budgets or missing expiry.
   Execution rechecks actual facts; drift stops the cell and requires re-planning.
5. Collect/validate, propose summaries for acceptance, reconcile actual costs and
   have infrastructure confirm resource deletion. An incomplete/failing cell
   remains visible; a replacement attempt needs another costed approval.

Acceptance examples: editing this document or unrelated code => **0 reruns**;
changing RustFS config => only matching RustFS keys change; changing Versity's
backend digest => its composite keys change too; changing a shared kernel or
workload duration => exactly its dependent keys change. Five planned repeats
remain required even on the first run. Simultaneous planners need a key claim
and budget reservation in the infrastructure ledger to prevent duplicate paid
execution; final accepted summaries are committed here.

## Decisions still needed before execution

- Approve minimum subset first (recommended), dollar cap, five-repeat protocol,
  90-day validity and seven-day raw retention; receive a verified all-in quote.
- Approve S3 load tool and pinned ansible-core/dependency set; no installs now.
- Confirm exclusive shared-tenancy guests satisfy “dedicated hardware”; physical
  dedicated tenancy requires different prices.
- Resolve SeaweedFS HA filer backend (not found as a selected conformance fixture),
  RustFS six-drive/parity-two support and Ceph resource floor (not verified on
  xlarge), and pin the Versity-to-backend adapter. If support needs more hosts,
  never silently co-locate failure domains or exceed this budget.
- Infrastructure chooses reachable AZ/AMI pair, placement/access/export mechanism,
  verifies same-AZ traffic rate and byte caps, and demonstrates teardown guard.

These questions go through the coordinator to the owner. This plan does not
request resource approval or grant it.
