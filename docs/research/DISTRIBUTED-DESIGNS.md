# Distributed designs and a bounded durability calculator

Desk review **2026-12-25**. No runtime or cloud work. Engine comparisons are
upstream statements at the [screening pins](../SCREENING.md), not independently
verified consistency, recovery or performance. The Python program below calculates
the two hypothetical loss estimates in [Durability/DR](DURABILITY-DR.md).

## Consensus and consistency choices

Sources below reviewed 2026-12-25; summaries are engineering analysis of their
stated models. No algorithm implementation or protocol change is proposed.

| Design / primary citation | What it orders / failure assumption | Lakehouse implication |
| --- | --- | --- |
| Raft — Diego Ongaro and John Ousterhout, *In Search of an Understandable Consensus Algorithm*, ATC 2014, [extended author copy](https://web.stanford.edu/~ouster/cgi-bin/papers/raft-extended.pdf) | Leader-based replicated log; election/log/membership safety with persistent state and majority rules | Good established metadata primitive, but the actual table commit and durable byte boundary must be inside or coordinated with the state machine |
| Paxos / Multi-Paxos — Leslie Lamport, *Paxos Made Simple*, SIGACT News 32(4), 2001, pp. 18–25, [author copy](https://lamport.azurewebsites.net/pubs/paxos-simple.pdf) | Consensus via intersecting acceptor quorums; durable ballots/accepted values; repeated decisions for a log | A proven protocol name does not prove read freshness, correct fsync, membership changes or application recovery |
| EPaxos — Iulian Moraru, David G. Andersen and Michael Kaminsky, *There Is More Consensus in Egalitarian Parliaments*, SOSP 2013, pp. 358–372, [author copy](https://www.cs.cmu.edu/~dga/papers/epaxos-sosp2013.pdf) | Decentralized command ordering using dependencies/commutativity; fast/slow/recovery paths depend on conflicts and quorums | Assess workload contention and implementation proof; no shortlisted engine use established here |
| EPaxos performance follow-up — Sarah Tollman, Seo Jin Park and John Ousterhout, *EPaxos Revisited*, NSDI 2021, pp. 613–632, [USENIX](https://www.usenix.org/conference/nsdi21/presentation/tollman) | Re-evaluates conflict-sensitive execution/latency behavior | WAN median alone hides conflict/recovery tails; benchmark table-head contention |
| Leaderless quorums / reconciliation — DeCandia et al., *Dynamo*, SOSP 2007, [author source](https://www.amazon.science/publications/dynamo-amazons-highly-available-key-value-store) | Replica reads/writes plus version resolution and anti-entropy; sloppy quorums differ from fixed intersecting sets | R+W>N alone does not prove linearizability, atomic read-modify-write or correct catalog CAS |

Consensus is not Byzantine protection, backup, cross-object atomicity or
cryptographic authenticity. A linearizable object key can still participate in
an inconsistent multi-file snapshot if publication/GC is wrong. MVCC/snapshot
isolation refers to a transaction's visible versions; Iceberg immutable file sets
plus an atomic catalog pointer supply table snapshot semantics, not host
persistence (see [versioning bibliography](PAPERS-LAYOUTS-VERSIONING.md)).

Geo-replication choices: synchronous quorum across sites increases WAN commit
latency and partition sensitivity; asynchronous replicas need lag, conflict and
failover fencing policy. Active-active object writes do not create active-active
catalog transactions automatically. Bound recovery at a complete referenced
snapshot, including credentials and keys; see [DR plan](DURABILITY-DR.md).

## Placement and metadata scaling

| Placement family / source (reviewed 2026-12-25) | Benefit | Cost / test requirement |
| --- | --- | --- |
| Consistent hashing — David Karger, Eric Lehman, Tom Leighton, Matthew Levine, Daniel Lewin and Rina Panigrahy, *Consistent Hashing and Random Trees: Distributed Caching Protocols for Relieving Hot Spots on the World Wide Web*, STOC 1997, pp. 654–663, [author copy](https://people.csail.mit.edu/karger/Papers/web.pdf) | Limited movement on membership change; distributed lookup | Virtual-node/range skew and failure-domain constraints still need policy; test old/new view transitions |
| CRUSH — Weil et al., SC 2006, [author register](https://ceph.io/en/news/publications/) and [versioned map docs](https://docs.ceph.com/en/umbrella/rados/operations/crush-map/) | Hierarchical weighted deterministic mapping across declared domains | Correct topology is essential; remapping needs spare capacity and repair throttling |
| Rendezvous / HRW — David G. Thaler and Chinya V. Ravishankar, *Using Name-Based Mappings to Increase Hit Rates*, IEEE/ACM ToN 6(1), 1998, pp. 1–14, [author copy](https://www.cs.ucr.edu/~ravi/Papers/Jrnl/HRW98.pdf) | Stable highest-weight server selection without a ring | Candidate enumeration/weighting and rack diversity are additional choices; not a consensus protocol |
| Explicit volume/set assignment — [SeaweedFS](https://github.com/seaweedfs/seaweedfs/wiki/Architecture), [RustFS pinned placement](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/placement-repair-invariants.md) | Engine-specific placement and bounded recovery units | Do not relabel every hash-to-set function consistent hashing or CRUSH; test domain inventory and migration rules |

Metadata scaling analysis from Bigtable/Tectonic/Ceph in the bibliography:
partition keys and bucket-index sharding determine hotspots; large listings,
version counts, compaction and GC compete with commit traffic. Adding payload
disks does not automatically scale a single filer database or table-head lock.
Measure metadata bytes, API cardinality, CAS conflicts and repair backlogs
separately; a cache must preserve version/tenant identity.

## How the engines compose these mechanisms

All cells are **upstream states**, reviewed 2026-12-25. Exact release/configuration
runtime qualification is **not verified** throughout. MinIO is an archived
reference, not an admitted maintained candidate. “Not found” is not a pass.

| Engine / primary evidence | Consensus / ordering and metadata | Placement, durability and geo behavior | Evaluation consequence |
| --- | --- | --- | --- |
| SeaweedFS 4.59: [pinned README](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/README.md), [filer stores](https://github.com/seaweedfs/seaweedfs/wiki/Filer-Stores) | Raft master topology/volume control; filer metadata durability/HA depends on selected backend, not master Raft alone | Explicit volume replication/rack/DC placement; sealed volume EC10+4; filer sync/replication is separate from local placement | Need separate control, namespace and payload failure assertions, plus chosen DB consistency and cross-site lag evidence |
| RustFS 1.1.0: [pinned placement/repair](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/placement-repair-invariants.md), [EC](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/erasure-coding.md) | Per-set distributed namespace locks/storage and lock quorum; do not infer Raft from distributed operation | Hash maps objects into sets within pools; persisted format/distribution controls placement, per-object shards/metadata; geo RPO semantics not qualified | Test per-set quorum rather than global healthy-disk totals; separate object metadata consistency, readiness and heal admission |
| Garage v2.6.0: [pinned internals](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/design/internals.md), [config](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/configuration.md) | Leaderless replicated metadata using CRDT reconciliation; recommended r=3 metadata retrieval uses majority; exact linearizable CAS not established | Hash partition/layout with zones; replicated data, no EC found. Quorum may span WAN; no primary for requests | Do not equate CRDT convergence with table commit linearizability; test stale/deleted metadata, partitions, layout transitions and GC |
| Ceph RGW v21.2.2: [CRUSH](https://docs.ceph.com/en/umbrella/rados/operations/crush-map/), [monitor quorum](https://docs.ceph.com/en/umbrella/rados/configuration/mon-config-ref/), [multisite](https://docs.ceph.com/en/umbrella/radosgw/multisite/) | Monitor Paxos for cluster maps; primary OSD/PG protocols order RADOS operations; RGW indexes/metadata are distinct pools | CRUSH domains with replication or EC; multisite separate RADOS clusters with async sync/conflict/failover policy | Monitor quorum is not a transaction over all objects. Qualify RGW bucket-index scaling and coherent catalog/object DR |
| MinIO community reference: [pinned README](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/README.md), [pinned metadata](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/cmd/erasure-metadata.go) | Per-object distributed locking/quorum and xl.meta; a general Raft metadata service not found | Server pools/erasure sets; per-object parity/bitrot and bucket/site replication features; current AIStor docs are a different product | Historical design reference only; no inheritance of archived upstream qualification into RustFS or proprietary AIStor |

No engine choice alone supplies atomic backups of Lakekeeper/davit state and
object payloads. Intersecting quorums need correct persistent ordering, failure
detection, epochs/fencing, read policy and recovery; protocol labels cannot
substitute for the requirement-specific tests.

## Calculator contract

[tools/durability.py](../../tools/durability.py) uses **Python standard library
only** and no service/backend. Implements the trigger-window/Poisson proxy and the closed-form serial-repair
Markov approximation in [Durability/DR](DURABILITY-DR.md), not a finite-time
Markov solver. The Markov rate is `n*(n-1)*...*(n-m)*lambda^(m+1)*tau^m` per
group (Aggarwal et al., section IV, equation (6), cited there). Total repair rate
is `mu`, not `i*mu`. At rare loss the proxy is optimistic by about m!: 2x for
r=3/RS4+2 and 24x for RS10+4. **Planning uses the larger annual loss estimate.**
AFR is an annualized **event rate**; .02 means 2%/year, not “2” or a measured
annual survival probability. A 365-day/8760-hour model year is explicit.

```sh
python3 tools/durability.py --replicas 3 --afr .02 --repair-hours 24 --disks 1500 --nodes 1500
python3 tools/durability.py --ec 4 2 --afr .02 --repair-hours 24 --disks 750 --nodes 750
python3 tools/durability.py --ec 10 4 --afr .02 --repair-hours 24 --disks 700 --correlated-factor 100
python3 -m unittest discover -s tests
```

The first two cases retain annual payload-loss proxies `9.006824505e-8` and
`4.502917950e-7`, alongside Markov/planning results `1.801463527e-7` and
`9.007314390e-7` (rounded). JSON fields `annual_loss_probability_markov_approx`
and `annual_loss_probability_planning` expose the second estimate and selected
larger value. `model_nines` retains the legacy proxy meaning; use
`planning_model_nines = -log10(P_planning)`, **not availability nines**. Inputs require complete disjoint groups (`disks` divisible by k+m),
at least k+m nodes, and nodes<=disks. Multiple disks/node are feasible across
sets, but the program does not model their shared-node failure rate. It does
not discover placement or prove any fragment lands on an independent host.

Bounds: width<=64, disks<=10^12; event rate 0..1/year, repair 0..8760 h,
sensitivity factor 1..10^12. Positive event rates below 1e-12 and positive repair
windows below 1e-6 h are rejected to keep floating-point intermediate inputs
well-defined. These are tool limits, not physical laws. Factor multiplies trigger
**intensity**, not probability; it is expressly not a model of correlated loss.

JSON always contains the model disclaimer and zero-hazard/underflow indicators.
`model_nines=null` and `planning_model_nines=null` mean zero modeled hazard
(e.g. instant repair under redundant storage), not infinite real durability.
Positive-probability underflow preserves finite nines from log intensity; proxy,
Markov and planning underflow flags are separate. Planning compares log
intensities so underflow/saturation cannot hide the larger model. Saturation to
probability 1 is explicit. Both approximations assume independent failures;
the Markov expression requires failure rates small relative to repair rates,
and its exponential annual conversion is not an exact finite-time solution.

[Unit tests](../../tests/test_durability.py) cover all nine capacity cases and
repair-time cases in topic 4 for both estimates, hand-checked Markov coefficients
6/120/240240 and the m! intensity ratios, closed-form q=1/2 proxy cases,
factor/multiple-group arithmetic, invalid/nonfinite inputs, zero redundancy,
zero hazard, dual-model underflow/saturation, node feasibility and CLI errors/output.
Local checks exercise arithmetic/documentation only. No runtime/conformance,
engine-specific durability, physical power loss or architecture claim follows.
