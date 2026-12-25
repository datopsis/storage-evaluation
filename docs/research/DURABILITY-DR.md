# Durability, availability and backup/DR calculations

Desk research and illustrative calculations, **2026-12-25**. No candidate, drive,
AWS service or restore was run. Values below are **model outputs, not measured
engine durability**. Sources are reviewed on that date; assumptions are explicitly
chosen for sensitivity analysis and are not facts about our future deployment.

## Evidence and failure model

- Backblaze, [2025 Drive Stats](https://www.backblaze.com/blog/backblaze-drive-stats-for-2025/)
  (published 2026) reports fleet AFR 1.36%; [dataset/method](https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data)
  defines annualized drive failures from drive-days. Vendor states; not an
  independent estimate for our hardware. AFR is an annualized event rate, not
  necessarily the probability a new disk dies within one year. We choose 2%/year
  below and treat it as constant hazard; age/model/workload dependence is omitted.
- Bianca Schroeder and Garth A. Gibson, *Disk Failures in the Real World: What
  Does an MTTF of 1,000,000 Hours Mean to You?*, FAST 2007,
  [open paper](https://www.usenix.org/legacy/event/fast07/tech/schroeder/schroeder_html/):
  replacement rates and time dependence differ from simple datasheet assumptions.
- Lakshmi N. Bairavasundaram et al., *An Analysis of Latent Sector Errors in Disk
  Drives*, SIGMETRICS 2007, [academic copy](https://pages.cs.wisc.edu/~remzi/Classes/739/Papers/latent-sigmetrics07.pdf);
  *An Analysis of Data Corruption in the Storage Stack*, FAST 2008,
  [USENIX](https://www.usenix.org/legacy/event/fast08/tech/full_papers/bairavasundaram/bairavasundaram_html/):
  complete device failures omit latent/correlated corruption and software paths.
- Ford et al., OSDI 2010, and Cidon et al., ATC 2013, in the
  [bibliography](PAPERS-LAYOUTS-VERSIONING.md): correlated domains and distinct
  copysets change fleet incident probability; durability is not just shard count.

| Failure family | Model/measurement needed | Architectural response (proposed) |
| --- | --- | --- |
| Disk failure | Model-specific AFR/hazard, rebuild duration distribution | Spare capacity/devices, domain-aware redundancy |
| Latent sector error / silent corruption | Scrub coverage, bad sectors, checksum/identity detection | End-to-end checksums, verify-before-repair, periodic scrub |
| Host/controller/rack | Shared disks, power/network/firmware dependencies | Separate physical hosts/controllers/racks; map actual domains |
| AZ/site/disaster | Incident rate, severity and joint-domain exposure | Separate site plus independent restore path |
| Operator error / software bug | Common configuration, delete/GC and upgrade blast radius | Retained immutable copies, staged changes, format fences |
| Ransomware / compromised administrator | Shared credentials and retention bypass | Offline/immutable backup with separate authority and keys |
| Metadata / key loss | Catalog/filer/database/auth/KMS dependency graph | Coherent backup of references, data, identity and decrypting keys |

These are analysis categories derived from the cited failure studies and
[CISA's ransomware guide](https://www.cisa.gov/stopransomware/ransomware-guide)
(reviewed 2026-12-25), not asserted failure rates.

## Mathematical scope

A continuous-time Markov model can use states i failed fragments, transitions
`i -> i+1` at `(n-i)*lambda`, repairs `i -> i-1` at `i*mu`, and absorbing loss
at `i=m+1`. Solve mean time to absorption or finite-time survival under explicit
initial conditions. Shared repair bandwidth, age, rebuild-induced errors,
non-exponential repair, common-cause events and software errors break those
assumptions (see Schroeder/Ford above). `1-exp(-1/MTTDL)` additionally assumes a
constant fleet loss hazard; MTTDL alone does not establish the annual distribution.

For the small calculator in topic 7 we instead define a **trigger-window proxy**,
which is reproducible by hand and makes fewer implementation promises:

```text
lambda = AFR event rate per year (input .02 means 2%, not an annual probability)
tau = repair_hours / 8760                 # chosen 365-day modelling year
q = 1 - exp(-lambda*tau)
n = k + m                               # replicas r use k=1, m=r-1
B = sum(comb(n-1,j)*q**j*(1-q)**(n-1-j), j=m..n-1)
I = groups * n * lambda * B              # annual trigger intensity proxy
I_adjusted = sensitivity_factor * I
P_loss_proxy = 1 - exp(-I_adjusted)       # Poisson approximation, not a bound
model_nines = -log10(P_loss_proxy)        # not service availability nines
```

Interpretation: each first fragment failure opens one fixed repair window; B is
chance of enough additional failures in that window if no repair intervenes.
Triggers can overlap and count the same trajectory more than once; recovery
within a window is ignored. The Poisson mapping is an approximation, **neither
an exact Markov solution nor a guaranteed conservative bound**. Applies to one
MDS-protected placement group at a time. It is not a model for per-byte faults,
LRC patterns, actual partially acknowledged writes or changing placement.

Groups below are **disjoint disk sets** with one fragment per independent node.
All payload in a set shares those device-failure events. We must not multiply
by every object as if disks failed independently for each object. Conversely,
random overlapping placements cannot be replaced by disjoint groups without
measuring copysets. Number of nodes is a placement feasibility input, not a
node-failure-rate model. Multiple disks/node introduce correlation not represented.

Sensitivity factor C is just a multiplier on I, **not a physical correlated-failure
model**. Real common-cause loss needs its own event tree. If a site-wide hazard
is .001/year and destroys all local replicas, that term alone gives loss
probability `1-exp(-.001) = .00099950017` (about 3.0002 model nines), whatever
independent-disk parity says. The .001 is hypothetical, not an observed site rate.

## Three capacity examples

Assumptions: decimal TB/PB (1 PB = 1000 TB); 20 TB disks; lambda=.02/year;
24 h fixed repair window; C=1; no latent faults, metadata loss, domain correlation,
repair contention, software error, capacity reserve or backup. Group count is
`max(1, ceil(logical_TB/(20*k)))`; raw provisioned TB is `groups*n*20`.
Each row models **probability of any payload loss across those disjoint groups**.
There is no claim of realistic minimum hardware or complete system durability.

| Logical data | Scheme | Groups / disks (distinct nodes) | Raw provisioned TB | Annual loss proxy | Model nines |
| --- | --- | --- | --- | --- | --- |
| 10 TB | 3 replicas | 1 / 3 | 60 | 1.801364982e-10 | 9.7444 |
| 1 PB | 3 replicas | 50 / 150 | 3000 | 9.006824870e-9 | 8.0454 |
| 10 PB | 3 replicas | 500 / 1500 | 30000 | 9.006824505e-8 | 7.0454 |
| 10 TB | RS(4,2) | 1 / 6 | 120 | 3.602335165e-9 | 8.4434 |
| 1 PB | RS(4,2) | 13 / 78 | 1560 | 4.683035613e-8 | 7.3295 |
| 10 PB | RS(4,2) | 125 / 750 | 15000 | 4.502917950e-7 | 6.3465 |
| 10 TB | RS(10,4) | 1 / 14 | 280 | 1.803821954e-15 | 14.7438 |
| 1 PB | RS(10,4) | 5 / 70 | 1400 | 9.019109771e-15 | 14.0448 |
| 10 PB | RS(10,4) | 50 / 700 | 14000 | 9.019109771e-14 | 13.0448 |

Hand reconstruction: `q=5.479301935562333e-5`. For r=3, B=q² and
`n*lambda*B=.06*q²=1.8013649820634276e-10/year` per group.
For 4+2, `B=10*q²*(1-q)^3+10*q³*(1-q)^2+5*q^4*(1-q)+q^5`,
yielding intensity `3.602335171445882e-9/year` per group.
For 10+4, sum j=4..13 above; intensity `1.8038219541030054e-15/year`.
Values above rounded only for display. Their extreme precision demonstrates
reproducibility, **not confidence in the assumptions**.

Repair sensitivity: 10 PB/r=3/500 groups, all else fixed, gives
6 h: `5.629496896e-9`; 24 h: `9.006824505e-8`;
72 h: `8.105250855e-7`; 168 h: `4.411883803e-6`.
At small q, loss scales approximately as repair_time^m, and lambda^(m+1).
A 100x intensity sensitivity factor at 24 h yields about `9.00678e-6`,
not a certified treatment of correlated events.

## Candidate scheme mapping

Vendor/upstream statements only, reviewed **2026-12-25**. Pins and license/maturity
limits are in [screening](../SCREENING.md). These map the illustrative rows to
supported scheme families, not to a measured deployment or its default settings.

| Engine | Supported family / source | Applicable examples and exclusions |
| --- | --- | --- |
| SeaweedFS 4.59 | Replication placement; warm-volume 10+4 EC: [upstream EC docs](https://github.com/seaweedfs/seaweedfs/wiki/Erasure-Coding-for-warm-storage) | r=3 for selected replicated hot data; RS10+4 for sealed converted payloads. Include original replicas and conversion overlap in peak capacity; filer/master durability separate |
| RustFS 1.1.0 | Reed–Solomon per erasure set: [pinned design](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/erasure-coding.md) | 4+2 is an illustrative six-drive/parity-two geometry, not a default claim. Actual set geometry, acknowledged quorum and object metadata need qualification |
| Garage v2.6.0 | Replication factor/quorums/zones: [pinned configuration](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/configuration.md) | r=3 row; EC not found. Quorum acknowledgement may precede all replicas; model assumes redundancy already complete |
| Ceph RGW v21.2.2 | Replicated and EC pools: [pinned EC docs](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/rados/operations/erasure-code.rst) | r=3 or RS4+2 illustrative data pool; RGW indexes/metadata need replicated pools and separate HA. CRUSH domain and min_size determine actual exposure |

For **each candidate**, the three-size rows for its selected family apply only
to data payload under the stated hypothetical deployment. No complete engine
loss probability is calculable from the documents alone. Need measured placement,
metadata backup, fsync/ack, repair distribution and common-cause evidence first.

## Scrubbing and latent errors

Analysis from Bairavasundaram/Ford: scrub before redundancy is already degraded;
record bytes verified, last successful whole-pool coverage, corruption counts,
repair outcome and maximum detection delay. A 30-day complete scrub gives mean
15-day detection delay only if faults arrive uniformly and scanning completes;
backlog invalidates that simple estimate. Reducing scrub interval consumes reads
and may interfere with foreground/repair work: measure both tails.

Illustration only: reading 20 TB = 1.6e14 bits at independent per-bit error rate
1e-15 gives `1-exp(-.16)=.147856` probability of at least one error. This is **not
14.8% chance of data loss**: checksums/locality and remaining redundancy determine
recoverability, and a datasheet UBER is not a complete independent-bit model.

## Availability, RPO/RTO and backup architecture

Durability asks whether bytes remain recoverable; availability asks whether an
operation can finish now. A partition can preserve bytes but reject writes; a
successful read can still mask loss of other versions. Measure per-operation
availability/latency and recovery separately (Ford; [AWS DR guidance](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/recovery-objectives.html),
reviewed 2026-12-25, conceptual source only).

Proposed objectives, **not owner-approved SLOs**: table-consistent RPO <=24 h for
historical immutable backup; a separate <=15 min cross-site replication-lag
objective; RTO chosen per critical dataset, not all bytes by default. Define RPO
from the latest **restorable complete catalog/object/key checkpoint**, not latest
replicated object. Synchrony can reduce acknowledged-write RPO but adds WAN
latency/quorum availability trade-offs; asynchronous replicas need lag alarms.

Use 3-2-1 as a planning heuristic: three recoverable copies, two independent
storage/media failure domains, one offsite; add immutable/offline retention and
restore proof. It is not a probability model or sufficient just because three
logical prefixes exist. CISA's [ransomware guidance](https://www.cisa.gov/stopransomware/ransomware-guide)
requires protecting backups and testing recovery. Site replication propagates
logical mistakes unless versions/retention and separate authority prevent that.

Proposed recovery bundle: object versions and integrity inventory; Iceberg
metadata/manifests/data; catalog DB checkpoint/WAL plus reference positions;
SeaweedFS filer/master state as applicable; IAM/auth config; KMS key versions and
separately protected recovery material; software/config pins and runbook. Restore
keys and authority first, metadata and referenced data coherently, then clients.
Prevent writes/GC while checking snapshot reachability. R-OPS-004 remains unverified.

| Dataset | Transfer floor at sustained 1 GB/s useful throughput | Implication for RTO |
| --- | --- | --- |
| 10 TB | 10,000 s = 2.78 h | Add provisioning, key/catalog restore and verification |
| 1 PB | 1,000,000 s = 11.57 days | Whole restore cannot meet hours; retain warm critical subset |
| 10 PB | 10,000,000 s = 115.74 days | Parallelism, locality or pre-positioned recovery required |

These are decimal arithmetic lower bounds assuming 10 Gb/s transport delivers
1 GB/s useful payload, not network measurements. Useful required GB/s for an
8 h full restore: .3472 / 34.7222 / 347.2222 respectively, before overhead.
Backup capacity must include change rate × retention and dedup/compression actually
measured; logical size alone cannot price it. Restore drills should include one
missing site, lost admin credentials, old key version, catalog replay and a
random retained snapshot's exact-byte verification. Record achieved RPO/RTO and
all missing objects; successful process restart is not restore evidence.
