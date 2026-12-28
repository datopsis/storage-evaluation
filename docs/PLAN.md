# Object storage deep-dive: plan

Status: **draft for owner approval** (2026-12-24). Plan only. No evaluation
runs, workers or benchmarks start until the owner approves it.

SeaweedFS stays the platform's object store while this runs (owner decision,
2026-12-24). The goal is a defensible answer to two questions:

1. Is there a better object store for the datopsis lakehouse than SeaweedFS?
2. Do the gaps in every existing option justify building our own?

## Contents

- [1. Scope and outputs](#1-scope-and-outputs)
- [2. Candidates and screening](#2-candidates-and-screening)
- [3. Requirements](#3-requirements)
- [4. Method](#4-method)
- [5. Scoring and evidence format](#5-scoring-and-evidence-format)
- [6. Gap analysis and the build-our-own decision](#6-gap-analysis-and-the-build-our-own-decision)
- [7. Phases](#7-phases)
- [8. CI budget](#8-ci-budget)
- [9. Risks](#9-risks)
- [10. Owner decisions needed](#10-owner-decisions-needed)

## 1. Scope and outputs

In scope: S3-compatible object stores that could replace SeaweedFS under
the platform's Iceberg REST catalog (Lakekeeper today, datopsis-catalog
later; credential vending), PyIceberg, Trino, Sail and later datopsis-engine,
self-hosted first and later run as a managed service.

Platform contracts (owner, 2026-12-26): every candidate must serve the
platform's **Storage keys** contract (S3 STS AssumeRole plus session policy)
and **Data** contract (S3), as specified in `datopsis/datopsis-platform`.
The store is used only over these standard protocols; none of our code is
compiled into it ("libraries, not other people's servers"). Contract changes
start in `datopsis/datopsis-platform`, never here.

Out of scope: changing the platform's object store. A switch, if this
evaluation recommends one, is a separate owner decision with its own migration
plan in `datopsis/lakehouse-integration`.

Outputs, in this repository:

- `docs/SCREENING.md`: every candidate, kept or dropped, with dated reasons.
- `docs/REQUIREMENTS.md`: the requirement catalogue (section 3) with IDs.
- `conformance/`: a candidate-neutral conformance suite (section 4).
- `evidence/<candidate>/<version>/`: machine-readable results per run.
- `docs/REPORT.md`: scores, gap analysis, recommendation.
- `docs/BUILD-DECISION.md`: the build-our-own analysis (section 6).

## 2. Candidates and screening

### Long list

Facts below are starting points from public sources as of 2026-12-24. The
screening step re-verifies each one at a pinned release and records the
source.

| Candidate | Language | License | Why it is on the list | Known concerns to verify |
| --- | --- | --- | --- | --- |
| SeaweedFS | Go (Rust volume server optional) | Apache-2.0 | Baseline. Runs the platform today; STS qualified in `seaweedfs-ubi` on 4.57. | gRPC identity gaps (per-target allowlist, hostname verification opt-in); filer/volume read paths need network isolation. |
| RustFS | Rust | Apache-2.0 | Rust, MinIO-compatible API, documents STS AssumeRole with inline session policies (15 min to 12 h). | Stable 1.1.0 released 2026-12-18 ([release](https://github.com/rustfs/rustfs/releases/tag/1.1.0)); past advisories in IAM/STS policy enforcement (for example CVE-2026-22043, fixed in 1.0.0-alpha.79). Maturity and durability record. |
| Garage | Rust | AGPL-3.0 | Rust, geo-distributed, simple operations, active project (NLnet grant 2026). | No STS or AssumeRole and no bucket/IAM policies found in public docs; per-key bucket permissions only. AGPL for managed-service mode. |
| MinIO (community) | Go | AGPL-3.0-or-later ([source grant](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/cmd/sts-handlers.go)) | Historically the reference S3 server; full STS and policy support. | Maintenance mode announced 2025-12-03, no official binaries or images since late 2025, [repository API confirms archived](https://api.github.com/repos/minio/minio) (reviewed 2026-12-25). Likely dropped at screening. |
| MinIO AIStor | Go | Commercial (free tier exists) | Maintained successor of MinIO. | Not open source; license terms for self-hosted and managed use must be read before it can stay. |
| Ceph RGW | C++ | LGPL-2.1-only OR LGPL-3.0-only (default source grant; [COPYING](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/COPYING)) | Mature, large deployments, STS AssumeRole and AssumeRoleWithWebIdentity with session policies, erasure coding. | Operational weight (RADOS cluster), UBI build effort, resource floor for CI. |
| Apache Ozone (S3 gateway) | Java | Apache-2.0 | Apache project with an S3 gateway and STS work (HDDS-13323). | Java (platform is moving away from Java), STS maturity. |
| Zenko CloudServer (Scality) | Node.js | Apache-2.0 | Open-source S3 server. | Policy/STS scope, maintenance cadence. |
| Versity Gateway (versitygw) | Go | Apache-2.0 | S3 gateway over POSIX or other backends; could front another store. | Gateway only (durability from its backend), STS scope. |
| OpenStack Swift (s3api) | Python | Apache-2.0 | Mature object store with S3 middleware. | S3 fidelity, STS absent, Python runtime. |

Screening adds any other maintained S3 server found in the survey. Dead
projects (no release in 18 months, or archived) are listed and dropped.

### Screening step

A desk review per candidate, no runtime work. A candidate is dropped, with the
reason recorded, if it fails any **knock-out**:

- K1 license: not OSI-approved open source, or terms that block self-hosted use
  or a later managed service (AGPL is flagged, not dropped; see decision O3).
- K2 maintenance: archived, or no release or security fix in the last 18 months.
- K3 security model: no way to give an engine credentials limited to one table
  location (STS with session policies, or an equivalent the catalog can drive),
  **and** no credible upstream plan. Candidates without STS but strong
  otherwise stay as "needs a gap fill" for section 6.
- K4 platforms: no native amd64 and arm64 Linux build.
- K5 Iceberg basics: missing an S3 operation Iceberg clients need (section 3.1)
  with no workaround.

Expected outcome (to be proven): RustFS, Garage, Ceph RGW kept with SeaweedFS
as baseline; MinIO community dropped (K2); AIStor dropped unless its license
passes K1; others decided on evidence.

## 3. Requirements

Derived from what the platform already relies on. Sources:
`datopsis/seaweedfs-ubi` (`docs/STS.md`, `docs/REMOTE-SIGNING.md`,
`docs/L1-REQ.md`, `docs/STORAGE.md`, `tests/sts.sh`,
`tests/signature-coverage.sh`) and `datopsis/lakehouse-integration`
(`docs/ARCHITECTURE.md`, `docs/PHASE-D-PLAN.md`, `docs/PQ-PLAN.md`,
`docs/DECISIONS.md`). Each requirement gets a stable ID in
`docs/REQUIREMENTS.md`, a priority (**Gate** = must pass, **Major**, **Minor**)
and a verification method.

### 3.1 S3 API used by the lakehouse (Gate)

The operations Iceberg (PyIceberg, Trino, Sail, Lakekeeper) actually issue,
measured from the integration test rather than guessed: PutObject, GetObject
(incl. Range), HeadObject, DeleteObject, DeleteObjects (multi-object),
ListObjectsV2 (prefix, delimiter, continuation), CopyObject, multipart upload
(create, upload part, complete, abort, list parts), HeadBucket, CreateBucket,
path-style and virtual-host addressing, `Content-MD5` and checksum headers,
conditional requests where clients use them. The first phase records the exact
operation list from the lakehouse-integration run logs.

### 3.2 Catalog-vended credentials (Gate)

- STS AssumeRole (or an equivalent the catalog can call) issuing temporary
  credentials whose authority is the **intersection** of a role and a session
  policy naming one table location.
- Session lifetime of 900 s supported, refused after expiry, minimum lifetime
  documented.
- Read-only versus read-write scope enforced per action.
- Tampered or stripped session tokens refused.
- Every object a request names indirectly is authorized: copy source, every key
  in a DeleteObjects body.
- Revocation story: emergency key rotation at minimum (platform accepts this
  for now); granular revocation is a plus.
- Works with the catalog's STS client (Lakekeeper today, datopsis-catalog
  later) and the datopsis-authz catalog gateway, per the Storage keys contract.

### 3.3 Request integrity (Gate)

SigV4 must cover every request part that changes meaning: method, path, query,
signed headers and the payload (including the DeleteObjects body and
`STREAMING-AWS4-HMAC-SHA256-PAYLOAD` chunks). A request altered after signing
must be rejected. Remote signing stays unsafe unless this holds.

### 3.4 Transport and cryptography (Gate, except where noted)

- TLS 1.3 by default; TLS 1.2 only by explicit opt-in.
- Hybrid post-quantum key exchange `X25519MLKEM768` preferred (Major if
  reachable only through the nginx-ubi proxy; Gate for internal hops the proxy
  cannot cover).
- Crypto agility: named profiles, no hard-coded algorithms, startup validation,
  negotiated algorithm observable (platform `hybrid-pq` / `classical-compat`
  model).
- Mutual TLS and verified identity between internal components (no role swap,
  hostname or SAN verification, per-target trust).

### 3.5 Packaging and supply chain (Gate)

- Native amd64 and arm64 Linux builds.
- Buildable as a hardened Red Hat UBI image like the sibling `*-ubi` repos:
  non-root, read-only root, no capabilities, pinned hash-verified inputs,
  blocking Trivy/Grype/UBI RPM gate, shipped-dependency audit (RustSec for Rust
  binaries, govulncheck for Go).
- Reproducible or at least verifiable upstream artifacts (signatures, release
  checksums, source tag).

### 3.6 Project health (Major)

License (section 2, K1); release cadence; number of active maintainers; bus
factor; security policy and advisory handling record (time to fix, quality of
advisories); responsiveness to issues; governance (single vendor or
foundation); breaking-change policy.

### 3.7 Durability and availability (Major, Gate for the final choice)

- Replication and erasure coding: configurations, failure domains.
- Crash recovery: acknowledged writes survive SIGKILL of every component (same
  bar as lakehouse-integration T8); power loss / fsync behaviour documented.
- Multi-node HA: no single point of failure in metadata; node loss and rejoin;
  partition behaviour; quorum rules.
- Data integrity: checksums at rest, scrubbing, bit-rot detection.

### 3.8 Performance (Major)

Throughput and latency for Iceberg-shaped work: many small metadata files,
large Parquet objects, ranged reads, multipart writes, listing large prefixes,
concurrent writers, STS issuance rate. Measured relative to SeaweedFS on the
same runner, not as absolute numbers (section 8).

### 3.9 Operations (Major)

Rolling upgrades and rollback, configuration as files, metrics (Prometheus),
structured logs without secrets, health/readiness endpoints, backup and
restore, capacity expansion, resource footprint (memory and CPU floor).

### 3.10 Managed-service readiness (Minor now)

Multi-tenancy primitives (accounts, quotas, per-tenant keys), admin API,
metering, license terms for offering it as a service.

## 4. Method

### Conformance suite

Reuse, do not rewrite. The SeaweedFS work already holds the strongest tests:
`seaweedfs-ubi` `tests/sts.sh` (81 STS checks), `tests/signature-coverage.sh`
(52 checks), `tests/s3.sh`, `tests/iceberg.sh`, `tests/replication.sh`,
`tests/state-survival.sh`, plus the lakehouse-integration T-series.

- Port them into `conformance/` as a **candidate-neutral** suite: one adapter
  per candidate (start, configure STS role and policy, endpoint, credentials),
  shared assertions. Record the source commit of every ported test.
- Every assertion states the secure behaviour that must hold ("a DeleteObjects
  body changed after signing is rejected and other tables are unchanged").
  Where a candidate does not hold it, the test stays failing and is reported;
  no weakened assertion, no exploit code.
- Run SeaweedFS through the same suite first. It must reproduce the
  seaweedfs-ubi results; that proves the port.
- Iceberg end-to-end: run the lakehouse-integration harness with the object
  store swapped (PyIceberg, Trino, Sail through Lakekeeper with vended
  credentials), pinned through its existing lock files.

### Inputs

- Each candidate pinned to a release tag plus digest or commit, recorded in
  `candidates.lock.json`. No `latest`, no moving branches.
- Early phases use the upstream release binaries or images, verified by
  checksum and signature where published. A hardened UBI image is built only
  for finalists (phase 4).
- Actions pinned by full commit SHA; Python tools hash-locked if any are added
  (owner approval needed for each new dependency).

### Where work runs

CI-first: everything heavy (downloads, containers, conformance, benchmarks)
runs in GitHub Actions on native amd64 (`ubuntu-24.04`) and arm64
(`ubuntu-24.04-arm`) runners. Workers only write code and read logs. Long suites
run on demand (`workflow_dispatch`), not on every PR.

### Security findings

A failing security assertion on a candidate is recorded publicly only as
"requirement not met" with the test ID. Details, reproduction and impact stay
in the local `.private/` folder; the owner decides on disclosure and files any
advisory personally. Adversarial review is done by local Claude Code children.

## 5. Scoring and evidence format

### Scoring

1. No automatic elimination. Every shortlisted candidate is scored on every
   requirement, including the **Gate** (must-have) ones (owner, O4,
   2026-12-26). The report lists the Gate results separately and plainly, next
   to the category scores; the owner makes the final choice from the compiled
   results.
2. Every candidate also gets a weighted score per category. Weights (owner
   kept them, O4): security model 25 %, durability and HA 20 %, project health
   15 %, operations 15 %, performance 15 %, packaging and supply chain 5 %,
   managed-service readiness 5 %. Revisit after phase 3.
3. Each requirement scores 0 (absent), 1 (partial or workaround), 2 (met, tested)
   or "not verified". "Not verified" scores 0 and is listed.
4. The report shows the raw evidence next to every score.

### Evidence record

One JSON file per candidate, version, architecture and suite run, plus a short
Markdown summary:

```json
{
  "candidate": "rustfs",
  "version": "1.0.0-alpha.NN",
  "artifact": {"source": "...", "sha256": "..."},
  "arch": "arm64",
  "topology": "single-node | 3-node | ...",
  "configuration": "conformance/adapters/rustfs/config/...",
  "suite": {"name": "sts", "source_commit": "..."},
  "run": {"repository": "datopsis/storage-evaluation", "run_id": 0, "date": "..."},
  "results": [{"id": "STS-012", "requirement": "R-VEND-003", "outcome": "pass | fail | not-verified", "detail": "..."}]
}
```

CI validates the schema and that every reported score points at a record.

## 6. Gap analysis and the build-our-own decision

### Gap analysis

For each Gate or Major requirement, a matrix of candidates: met, partial,
missing, with the evidence ID. Every gap gets one of:

- configurable (fix in our image or config);
- closable upstream (issue or contribution, with estimated effort and the
  maintainers' stance);
- closable by a component in front of the store (for example the datopsis-authz
  catalog gateway or an S3 gateway that does STS and policy checks);
- structural (needs a different storage engine).

### Options ladder

Cheapest first. Each rung must be ruled out before the next is chosen.

| Option | What it means | Rough cost (to refine in phase 5) |
| --- | --- | --- |
| A. Use as is | Best candidate, our UBI image and config. | Image repo work: 10-20 eng-days per candidate. |
| B. Contribute upstream | Close the gaps in the best candidate (for example STS or bucket policies in Garage). | Depends on gap and maintainer acceptance: 20-80 eng-days, plus review latency we do not control. |
| C. Own S3 front gateway in Rust | Our gateway does SigV4, STS, session policies, TLS/PQ profiles and audit; delegates storage to an existing engine. A separate server we own; it must implement the platform's Storage keys and Data contracts. | 60-120 eng-days for an MVP; ongoing security maintenance. |
| D. Own object store in Rust | Full distributed store: placement, replication or erasure coding, repair, metadata, S3 API. | Person-years (estimate 500+ eng-days to production quality) plus a permanent durability-qualification burden. |

### What would justify building

Option C or D is recommended only if **all** of these hold, with evidence:

1. Every candidate fails at least one Gate requirement.
2. The gap cannot be closed by configuration or by an upstream contribution,
   shown by maintainer response, design conflict or the project's documented
   roadmap. There is no fixed waiting horizon (owner, O6, 2026-12-26): the
   report records each gap's roadmap status (link, date, target release, or
   "no roadmap found") and the owner decides case by case.
3. For D only: the gap is structural (storage engine, durability or HA), not
   something a front gateway (C) can close.
4. The cost estimate fits the owner's budget and the platform can carry the
   long-term durability and security-response burden.

The decision record states which conditions were met and the evidence for
each.

## 7. Phases

Each phase ends with a short report and an owner check-in.

| Phase | Work | Runtime | Exit |
| --- | --- | --- | --- |
| 0 Plan | This document, decisions in section 10. | None | Owner approves. |
| 1 Screening + requirements | Desk review of every candidate (section 2), `docs/REQUIREMENTS.md`, exact S3 operation list from lakehouse-integration logs. | None (log reading only) | Owner confirms shortlist. |
| 2 Conformance port | Port seaweedfs-ubi STS, signature, S3, Iceberg suites to `conformance/`; SeaweedFS adapter reproduces seaweedfs-ubi results on both arches. | CI, on demand | SeaweedFS baseline matches. |
| 3 Shortlist conformance | Adapters for each shortlisted candidate on upstream artifacts; security, S3, Iceberg, TLS/PQ suites; adversarial review (local Claude). | CI, on demand | Gate matrix complete. |
| 4 Durability, HA, performance, operations | Multi-node fixtures on runners, crash and node-loss tests, relative benchmarks, upgrade test; UBI image spike for finalists. | CI, on demand | Scores complete. |
| 5 Gap analysis + build decision | `docs/REPORT.md`, `docs/BUILD-DECISION.md`, cost estimates for options B-D. | None | Owner decides. |

Workers: phase 1 one cloud Codex child; phase 2 one; phase 3 one per candidate
(about 3) plus one local Claude child for adversarial review; phase 4 one per
finalist. At most 4 at a time.

## 8. CI budget

GitHub Actions on a public repository is free but has limits: about 20
concurrent jobs per organization (shared with the other datopsis repos),
6 h per job, runners with 4 vCPU and 16 GB (amd64) and 4 vCPU (arm64).

- PR CI: lint only, under 2 minutes.
- Conformance per candidate: target under 30 minutes per architecture, on
  demand.
- Multi-node and benchmark runs: target under 60 minutes per architecture,
  on demand, at most one candidate at a time to avoid starving the platform's
  required Integration jobs.
- Performance numbers on shared runners are noisy: report only ratios against
  SeaweedFS measured in the same job, with repeats and spread. Absolute
  numbers need dedicated hardware (decision O5).

## 9. Risks

- **Moving targets**: RustFS is pre-1.0 and changes quickly. Mitigation: pin,
  record date, re-run the suite on a new release only at phase boundaries.
- **Port fidelity**: the seaweedfs-ubi suites assume SeaweedFS layout. The
  SeaweedFS baseline run in phase 2 catches port errors.
- **Runner limits**: multi-node HA on one runner is not host-loss evidence
  (same rule as seaweedfs-ubi `docs/STORAGE.md`). The report labels it.
- **Benchmark noise**: see section 8.
- **Disclosure**: conformance tests may expose unpublished flaws in candidates.
  `.private/` handling and owner-only filing apply.
- **Scope creep into a switch**: this repo recommends; it does not migrate.
- **Bias toward the baseline**: SeaweedFS's tests were written for SeaweedFS.
  Adapters must not tune assertions to one candidate; review checks that every
  candidate runs the identical assertion set.
- **CI contention with the platform**: on-demand only, one heavy run at a time.

## 10. Owner decisions needed

Asked one at a time after this PR. Recommendation first.

| ID | Question | Recommendation |
| --- | --- | --- |
| O1 | Approve this plan and start phase 1? | Yes. |
| O2 | Apply the "Protect main" ruleset to this repository (owner-only setting). | Yes, same as the other repos, with `lint` required. |
| O3 | License policy: is AGPL-3.0 (Garage, MinIO) acceptable for self-hosted use and a later managed service? | Acceptable for unmodified self-hosted use; flag for managed mode and decide at phase 5 with legal advice. |
| O4 | Scoring weights in section 5. | Decided 2026-12-26: weights kept; no automatic elimination, all results listed for the owner. |
| O5 | Performance: GitHub runners only (relative numbers), or dedicated hardware later for absolute numbers? | Decided 2026-12-26: plan EC2 benchmarks now; provisioning via the datopsis/aws-infrastructure agent with owner approval. |
| O6 | Build-our-own horizon (section 6, condition 2). | Decided 2026-12-26: no fixed horizon; documented roadmaps are recorded and considered. |
| O7 | Port the seaweedfs-ubi suites into this repository (copy with recorded source commit) rather than calling them across repositories. | Yes: keeps the suite candidate-neutral and pinned. |
