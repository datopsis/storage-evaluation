# Requirements catalogue

Phase 1 desk catalogue, 2026-12-25. This decomposes [PLAN section 3](PLAN.md#3-requirements);
it neither qualifies a candidate nor changes the approved method. IDs are stable;
retired IDs will not be reused. A source link is an origin, not passing evidence.

Gate means mandatory; Major and Minor retain the plan's scoring. Test means
an executable assertion; Analysis a documented evaluation; Inspection review of
source, configuration or artifacts; Demonstration an exercise on an identified
runtime. Multiple methods are intentional. Nothing here was run against a store.

## Immutable source register

W sources are `datopsis/seaweedfs-ubi` at
`f14386e430e14f79cc5e89869d8d36b1ed82f31e` (the integration lock's baseline).
L sources are `datopsis/lakehouse-integration` at
`ed2d640086cac918df65b289032132c161a189b7` (latest green Integration run).
All source abbreviations below resolve to file plus commit here.

- [W-STS](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/STS.md): `docs/STS.md`.
- [W-SIG](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/REMOTE-SIGNING.md): `docs/REMOTE-SIGNING.md`.
- [W-L1](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/L1-REQ.md): `docs/L1-REQ.md`.
- [W-STO](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/STORAGE.md): `docs/STORAGE.md`.
- [W-TLS](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/TLS.md): `docs/TLS.md`.
- [W-HARD](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/HARDENING-CRITERIA.md): `docs/HARDENING-CRITERIA.md`.
- [L-ARCH](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/docs/ARCHITECTURE.md): `docs/ARCHITECTURE.md`.
- [L-D](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/docs/PHASE-D-PLAN.md): `docs/PHASE-D-PLAN.md`.
- [L-PQ](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/docs/PQ-PLAN.md): `docs/PQ-PLAN.md`.
- [L-DEC](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/docs/DECISIONS.md): `docs/DECISIONS.md`.

Some evaluation obligations intentionally exceed the sibling image's current
support boundary. In particular multi-node HA, power loss, comparative
performance, project health and managed-service readiness originate in PLAN,
with the sibling source documenting the related constraint or existing gap.
They are not misrepresented as previously qualified sibling requirements.

## Catalogue

The Port column names existing `seaweedfs-ubi` tests to port, not guaranteed
complete coverage. `Gap` requires new phase 2/3/4 coverage; it never means skip.
Every test filename is pinned by the test register after the catalogue.

### S3 and Iceberg

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-S3-001 | Gate | Test | Authenticated PUT, GET (full and Range), HEAD and DELETE preserve exact bytes and errors. | [W-L1](#immutable-source-register), [L-ARCH](#immutable-source-register) | s3.sh; iceberg.sh; Gap: Range matrix |
| R-S3-002 | Gate | Test | ListObjectsV2 handles prefix, delimiter and continuation without crossing table scope. | [W-STS](#immutable-source-register), [L-ARCH](#immutable-source-register) | sts.sh; s3.sh; Gap: pagination/delimiter |
| R-S3-003 | Gate | Test | DeleteObjects authorizes every key and reports per-key outcomes. | [W-STS](#immutable-source-register), [W-SIG](#immutable-source-register) | sts.sh; signature-coverage.sh |
| R-S3-004 | Gate | Test | CopyObject authorizes source reads and destination writes. | [W-STS](#immutable-source-register) | sts.sh; signature-coverage.sh |
| R-S3-005 | Gate | Test | Multipart create, upload part, complete, abort and list parts work with scoped credentials. | [W-STS](#immutable-source-register), [L-ARCH](#immutable-source-register) | sts.sh; Gap: complete operation/limit matrix |
| R-S3-006 | Gate | Test | HeadBucket and CreateBucket work for the provisioner; engines cannot create outside their grants. | [W-STS](#immutable-source-register), [W-L1](#immutable-source-register) | s3.sh; sts.sh; Gap: HeadBucket |
| R-S3-007 | Gate | Test | Support path-style and virtual-host addressing, including canonical Host and key encoding. | [L-ARCH](#immutable-source-register), [W-SIG](#immutable-source-register) | signature-coverage.sh; Gap: virtual-host fixtures |
| R-S3-008 | Gate | Test | Honor Content-MD5, checksum and conditional headers where the pinned clients use them; reject mismatches. | [W-SIG](#immutable-source-register), [L-ARCH](#immutable-source-register) | signature-coverage.sh; Gap: measured client header matrix |
| R-S3-009 | Gate | Test | Pinned PyIceberg, Trino, Sail and Lakekeeper interoperate for table writes, reads, updates, deletes and metadata commits. | [L-ARCH](#immutable-source-register) | iceberg.sh; Gap: Trino/Sail/Lakekeeper end-to-end |
| R-S3-010 | Gate | Analysis, Inspection | Freeze the actual client operation/header/addressing set from an identified integration run; distinguish source inference. | [L-ARCH](#immutable-source-register) | Gap: operation capture; see S3-OPERATIONS.md |

### Catalog-vended credentials

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-VEND-001 | Gate | Test | AssumeRole or catalog-callable equivalent issues temporary credentials limited to one table location by role AND session-policy intersection. | [W-STS](#immutable-source-register), [L-D](#immutable-source-register) | sts.sh |
| R-VEND-002 | Gate | Test, Inspection | Accept 900-second sessions; document minimum and maximum; refuse credentials after expiration. | [W-STS](#immutable-source-register), [L-D](#immutable-source-register) | sts.sh |
| R-VEND-003 | Gate | Test | Enforce read-only versus read-write action scope, sibling prefix and other bucket isolation. | [W-STS](#immutable-source-register), [L-D](#immutable-source-register) | sts.sh |
| R-VEND-004 | Gate | Test | Refuse altered, stripped, wrong-key or expired session tokens. | [W-STS](#immutable-source-register) | sts.sh |
| R-VEND-005 | Gate | Test | Authorize indirect targets: every DeleteObjects key and CopyObject source as well as destination. | [W-STS](#immutable-source-register) | sts.sh |
| R-VEND-006 | Gate | Test | A permissive session policy cannot enlarge the role; trust policy admits only the vendor and prevents unauthorized re-assumption. | [W-STS](#immutable-source-register) | sts.sh |
| R-VEND-007 | Gate | Demonstration, Inspection | Document and exercise emergency signing-key rotation; document the interruption and maximum revocation delay. | [W-STS](#immutable-source-register), [L-D](#immutable-source-register) | sts.sh; Gap: complete multi-gateway rotation |
| R-VEND-008 | Minor | Analysis, Demonstration | Document granular session revocation if available. | [W-STS](#immutable-source-register), [L-D](#immutable-source-register) | Gap: granular revocation |
| R-VEND-009 | Gate | Test | Accept Lakekeeper SDK-shaped STS requests and davit catalog gateway vending, including tokens on engine data requests. | [W-STS](#immutable-source-register), [L-D](#immutable-source-register) | sts.sh; iceberg.sh; Gap: davit integration |
| R-VEND-010 | Gate | Test, Inspection | Disable remote-signing alternatives for isolated warehouses and do not provide engines broad static S3 keys. | [W-STS](#immutable-source-register), [L-D](#immutable-source-register) | sts.sh; Gap: catalog/engine configuration assertion |

### Request integrity

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-SIG-001 | Gate | Test | Reject requests with method, path, query or signed headers altered after SigV4 signing. | [W-SIG](#immutable-source-register) | signature-coverage.sh |
| R-SIG-002 | Gate | Test | Reject altered signed payloads, including the DeleteObjects XML body. | [W-SIG](#immutable-source-register), [W-STS](#immutable-source-register) | signature-coverage.sh; sts.sh |
| R-SIG-003 | Gate | Test | Verify STREAMING-AWS4-HMAC-SHA256-PAYLOAD chunk signatures and reject altered chunks. | [W-SIG](#immutable-source-register) | signature-coverage.sh |
| R-SIG-004 | Gate | Test, Analysis | Record integrity behavior of unsigned-payload/presigned and SDK trailer variants; remote signing is unsafe unless every meaning-changing part is covered. | [W-SIG](#immutable-source-register) | signature-coverage.sh; Gap: client-specific trailer variants |

### Transport and crypto profiles

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-TLS-001 | Gate | Test | Serve TLS 1.3 by default; permit TLS 1.2 only through an explicit opt-in profile. | [L-PQ](#immutable-source-register), [W-TLS](#immutable-source-register) | Gap: s3-tls.sh plus profile startup/negative checks |
| R-TLS-002 | Major | Test, Inspection | Prefer X25519MLKEM768 on hops reachable through nginx-ubi; record negotiated group rather than infer from a library. | [L-PQ](#immutable-source-register) | Gap: negotiated hop matrix |
| R-TLS-003 | Gate | Test, Inspection | Provide hybrid key exchange on internal hops a proxy cannot cover. | [L-PQ](#immutable-source-register) | Gap: internal negotiated hop matrix |
| R-TLS-004 | Gate | Test, Inspection | Use named hybrid-pq/classical-compat profiles, configurable algorithms and fail-closed startup validation. | [L-PQ](#immutable-source-register) | Gap: profile configuration/startup checks |
| R-TLS-005 | Gate | Test | Verify mutual TLS between internal components with hostname/SAN checks and per-target identity/trust; reject wrong roles and wrong hosts. | [W-L1](#immutable-source-register), [W-TLS](#immutable-source-register), [L-PQ](#immutable-source-register) | Gap: inter-component.sh and tests/lib/mtlschecks.py |
| R-TLS-006 | Gate | Test, Inspection | Expose negotiated algorithm evidence and protect direct filer/volume/backend paths from client networks. | [W-L1](#immutable-source-register), [W-TLS](#immutable-source-register), [L-PQ](#immutable-source-register) | Gap: inter-component.sh; negotiated transport evidence |

### Packaging and supply chain

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-PKG-001 | Gate | Test, Inspection | Build and qualify native Linux amd64 and arm64 without emulation. | [W-L1](#immutable-source-register), [L-ARCH](#immutable-source-register) | All six port suites on both native runners; Gap: architecture admission |
| R-PKG-002 | Gate | Test | Operate as non-root with read-only root, no capabilities and no-new-privileges in hardened UBI. | [W-L1](#immutable-source-register), [W-HARD](#immutable-source-register) | s3.sh; sts.sh; iceberg.sh; replication.sh; state-survival.sh; Gap: image admission |
| R-PKG-003 | Gate | Inspection, Test | Pin all inputs by reviewed immutable identity and hashes; distinguish checksum integrity from publisher signatures. | [W-L1](#immutable-source-register) | Gap: acquisition.sh; acquisition-signature.sh; lock.sh |
| R-PKG-004 | Gate | Test | Enforce blocking Trivy, Grype and UBI RPM vulnerability gates without exceptions added to get green. | [W-L1](#immutable-source-register), [W-HARD](#immutable-source-register) | Gap: shipped-image vulnerability/RPM gates |
| R-PKG-005 | Gate | Inspection, Test | Audit shipped dependencies with RustSec or govulncheck as applicable, recording compiled versus declared inventory. | [W-L1](#immutable-source-register), [W-HARD](#immutable-source-register) | Gap: shipped-dependency audit |
| R-PKG-006 | Gate | Inspection, Analysis | Record upstream source tag/commit and release checksums/signatures or explicitly document their absence. | [W-L1](#immutable-source-register) | Gap: verifiable artifact admission |

### Project health

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-HLT-001 | Major | Analysis, Inspection | Record exact license and self-hosted/managed terms; apply K1 and flag AGPL pending O3. | [L-DEC](#immutable-source-register) | Gap: desk screening; PLAN 2/K1 and 3.6 extend sibling source |
| R-HLT-002 | Major | Analysis, Inspection | Record releases/security fixes in 18 months, active maintainers, governance and bus-factor evidence. | [W-L1](#immutable-source-register) | Gap: desk screening; PLAN 3.6 evaluation extension |
| R-HLT-003 | Major | Analysis, Inspection | Review security policy, public advisories by severity, public time to fix, issue responsiveness and breaking-change policy. | [W-L1](#immutable-source-register) | Gap: desk screening; PLAN 3.6 evaluation extension |

### Durability and availability

These rows are Major during comparison and become Gate requirements for the
final choice, exactly as PLAN section 3.7 specifies.

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-DUR-001 | Major | Demonstration, Inspection | Document and measure replication/erasure-code settings and actual placement across named failure domains. | [W-STO](#immutable-source-register) | replication.sh; Gap: EC and physical domains |
| R-DUR-002 | Major | Test | Acknowledged writes survive graceful restart, replacement and SIGKILL of every component with retained storage. | [W-STO](#immutable-source-register), [L-ARCH](#immutable-source-register) | state-survival.sh; Gap: lakehouse T8 concurrent writer/crash timing |
| R-DUR-003 | Major | Analysis, Demonstration | Document fsync/power-loss semantics and qualify physical storage loss separately from process termination. | [W-STO](#immutable-source-register) | Gap: physical loss/fsync qualification |
| R-DUR-004 | Major | Demonstration, Analysis | Provide metadata HA without a single point of failure; measure node loss, rejoin, partitions and quorum behavior. | [W-STO](#immutable-source-register) | replication.sh is partial; Gap: genuine multi-node HA |
| R-DUR-005 | Major | Test, Inspection | Document and exercise at-rest checksums, scrubbing, detection and repair of corruption. | [W-STO](#immutable-source-register) | Gap: integrity/scrub qualification |

### Performance

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-PERF-001 | Major | Test | Compare small metadata and large Parquet writes/reads, Range reads and multipart throughput/latency to SeaweedFS on the same runner. | [L-ARCH](#immutable-source-register) | iceberg.sh functional basis; Gap: PLAN 3.8 comparative measurements |
| R-PERF-002 | Major | Test | Compare large-prefix listing, concurrent writers and STS issuance, reporting repeats and spread, not absolute capacity. | [W-STS](#immutable-source-register), [L-ARCH](#immutable-source-register) | sts.sh functional basis; Gap: PLAN 3.8/8 benchmark harness |

### Operations

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-OPS-001 | Major | Demonstration | Exercise rolling upgrades and rollback with compatible persistent formats. | [W-L1](#immutable-source-register) | Gap: upgrade.sh and rolling multi-node fixture |
| R-OPS-002 | Major | Inspection, Test | Use explicit configuration files, validated startup, mounted secrets and declared persistent directories. | [W-L1](#immutable-source-register), [W-STO](#immutable-source-register) | state-survival.sh; sts.sh; Gap: configuration admission |
| R-OPS-003 | Major | Test, Inspection | Provide Prometheus metrics, health/readiness endpoints and structured logs without credentials or tokens. | [W-L1](#immutable-source-register), [W-STS](#immutable-source-register) | sts.sh secret-log checks; Gap: observability.sh |
| R-OPS-004 | Major | Demonstration | Restore complete data and metadata plus separately managed secrets from a documented backup. | [W-STO](#immutable-source-register) | state-survival.sh is not backup; Gap: backup-restore.sh |
| R-OPS-005 | Major | Demonstration, Analysis | Document and exercise capacity expansion and CPU/memory resource floor. | [W-STO](#immutable-source-register) | replication.sh partial; Gap: expansion/resource measurement |

### Managed-service readiness

| ID | Priority | Verification | Requirement | Derived from | Port / coverage gap |
| --- | --- | --- | --- | --- | --- |
| R-MSV-001 | Minor | Analysis, Demonstration | Assess accounts, tenant isolation, quotas and per-tenant keys. | [L-D](#immutable-source-register), [L-DEC](#immutable-source-register) | sts.sh table isolation is partial; Gap: service tenancy assessment |
| R-MSV-002 | Minor | Inspection, Demonstration | Assess admin API, metering and managed-service license terms. | [L-DEC](#immutable-source-register) | Gap: PLAN 3.10 evaluation extension; O3 unresolved |

## Six-suite port register

These are the files specifically required by PLAN section 4. A shell wrapper
alone does not preserve its assertions: port the helper and fixture dependencies
at the same source commit. Adapter-specific configuration must not weaken them.

| Source test | Requirement mapping | Preserve / explicit limits |
| --- | --- | --- |
| [sts.sh](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/tests/sts.sh) | R-VEND-001–010; R-S3-002–006; R-SIG-002; R-PKG-001–002; R-OPS-003 | tests/lib/stschecks.py; TLS, trust, intersection, per-object scope, expiry, rotation and secret-log checks. Not all multipart/pagination cases. |
| [signature-coverage.sh](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/tests/signature-coverage.sh) | R-SIG-001–004; R-S3-003–004,007–008; R-PKG-001 | tests/lib/sigcoverage.py and tests/lib/s3client.py; preserve each secure-behavior assertion. |
| [s3.sh](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/tests/s3.sh) | R-S3-001–002,006; R-PKG-001–002 | tests/lib/s3client.py; real authenticated CRUD/list, independent tenant and anonymous refusals. Not a complete AWS API suite. |
| [iceberg.sh](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/tests/iceberg.sh) | R-S3-001,009; R-VEND-009 (partial); R-PKG-001–002; R-PERF-001 (functional only) | tests/lib/iceberg_roundtrip.py; pinned Python dependencies; PyIceberg roundtrip is not Trino/Sail or a benchmark. |
| [replication.sh](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/tests/replication.sh) | R-DUR-001,004 (partial); R-PKG-001–002; R-OPS-005 (partial) | 010 placement across two logical racks; verify both copies and refusal to acknowledge under-replicated writes. One host is not multi-node HA. |
| [state-survival.sh](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/tests/state-survival.sh) | R-DUR-002; R-PKG-001–002; R-OPS-002,004 (partial) | Separate master/volume/filer state; acknowledged exact bytes across restarts/replacement/SIGKILL. Retained volumes are not backup or power-loss evidence. |

## Phase 2 hand-off

Port the six suites and helper assertions before extending them; reproduce the
4.57 baseline evidence under the candidate-neutral adapters on both native
architectures. Keep missing coverage explicit. TLS, packaging, health,
performance, backup and service readiness need the named additional fixtures or
desk analysis; mapping them to a shell file is not evidence that they pass.
The measured S3 closure remains blocked on [operation capture](S3-OPERATIONS.md).
Owner shortlist confirmation and pending O3–O7 remain in [DECISIONS](DECISIONS.md).
