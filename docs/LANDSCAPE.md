# Storage landscape: engines and the layers around them

Desk survey: **2026-12-25 UTC**. Every entry and vendor-doc claim is dated by
this review date. Release dates are GitHub `published_at`, not commit dates;
“latest” means latest published non-prerelease returned at review time, unless
an exception is stated. Crate releases use registry publication dates. No binary,
image, runtime, benchmark or cloud account was used. This is a bounded map, not
an exhaustive market census. Unknown = **not found**; runtime = **not verified**.

Verdicts are this review's recommendations: **Adopt-candidate** means worth
integration review, not approved adoption; **Evaluate** means a named question
needs answering; **Reference only** supplies design ideas; **Not relevant** has
no useful role in the current stack. Foundation/vendor/community labels identify
governance, not a guarantee of support. Maturity judgments refer to the release
and architecture evidence cited, not stars or unverified production claims.

## Where a component would fit

The owner keeps SeaweedFS underneath Lakekeeper and the davit catalog gateway;
Trino, Sail and PyIceberg use catalog-vended, scoped S3 sessions. Later, own
DataFusion execution and an own Iceberg catalog may replace those respective
layers. These are platform inputs from [PLAN](PLAN.md), [REQUIREMENTS](REQUIREMENTS.md)
and their pinned [source register](REQUIREMENTS.md#immutable-source-register).

Think in separate responsibilities:

- Storage engines own placement, persistence, repair and object I/O.
- Catalogs own table identity and atomic metadata-pointer commits, and may mint
  storage credentials; they do not make the underlying store enforce scope.
- Versioning layers own dataset/table history; adding one creates another
  retention/GC authority to reconcile with Iceberg snapshots.
- Caches accelerate reads; proxies control transport/auth/routing; neither
  automatically supplies durable storage or table transactions.
- KMS, backup and maintenance are separate failure domains and restore inputs.

These distinctions are design analysis, not new approved requirements. Keep
R-VEND-001–010 and R-SIG-001–004 at every new boundary. Do not replace temporary
credentials with broad static keys just because an example works. Remote signing
stays disabled under R-VEND-010. Compare the [MinIO feature reference](MINIO-FEATURE-CATALOG.md)
and [reserve dossiers](RESERVES.md) before extending the shortlist.

## Engine map

The first four retain their [screening pins, licenses and governance](SCREENING.md#release-pins):
SeaweedFS 4.59 (2026-12-21, Go, Apache-2.0, community/vendor namespace), RustFS
1.1.0 (2026-12-18, Rust, Apache-2.0, RustFS organization), Garage 2.6.0
(2026-11-24, Rust, AGPL-3.0-only, Deuxfleurs), Ceph RGW 21.2.2 (2026-12-21,
C++, LGPL-2.1-only OR LGPL-3.0-only default source grant, Ceph community/Foundation).

- **SeaweedFS — Adopt-candidate (baseline).** Master places volumes; filers
  provide filesystem metadata and S3 fronts them. Keep Lakekeeper/davit and
  SeaweedFS STS; use inherited 4.57 evidence without pretending it qualifies 4.59.
  Existing platform use makes this the comparison anchor, not an automatic winner.
- **RustFS — Evaluate.** Distributed EC object server with IAM/STS and an
  expanding table/vector surface. Fits under the existing catalog if scoped
  credentials qualify; inspect native Tables before implementing an own catalog.
  A recent 1.1 release and documented feature subsets require release-specific
  qualification, not a “MinIO compatible” shortcut.
- **Garage — Evaluate (gap fill).** Replicated geo-distributed object store
  with its own metadata model and bucket/key permissions. It could remain a
  persistence backend behind a separately qualified credential/policy gateway;
  direct Lakekeeper prefix-scoped AssumeRole is not found. AGPL remains O3.
- **Ceph RGW — Evaluate.** S3/STS gateway over RADOS with mature placement,
  multisite and administration surfaces. Fits the catalog model directly in
  principle, with a larger storage/control-plane footprint to qualify.
  No measured operational cost or conformance pass is claimed here.

### Other engines and engine-backed gateways already screened

These are plain-language reminders, not changes to SCREENING's disposition.
Latest release/license/language/governance evidence is the cited pin in each entry.

#### Apache Ozone

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [ozone-2.2.2](https://github.com/apache/ozone/releases/tag/ozone-2.2.2), **2026-10-30**. [Pinned source/license](https://github.com/apache/ozone/tree/01e1be11f064b770dec1c0452f3e669e1125563f); [repository metadata](https://api.github.com/repos/apache/ozone).

ASF-governed Java distributed store: separate metadata managers and data nodes
with an S3 gateway. Broad distributed-system scope means it is more than a small
S3 daemon; its [STS and platform gaps](SCREENING.md#apache-ozone-s3-gateway)
remain unresolved. **Evaluate** only if the four-engine comparison leaves a
structural gap; replacing SeaweedFS STS with unqualified Ozone auth does not
advance Lakekeeper/davit or own DataFusion integration.

#### Zenko CloudServer and Backbeat

**JavaScript; Apache-2.0.** Latest published GitHub non-prerelease: [9.6.12](https://github.com/scality/cloudserver/releases/tag/9.6.12), **2026-12-23**. [Pinned source/license](https://github.com/scality/cloudserver/tree/1806230fa43161e21f2c8770dd1b03a508721c2f); [repository metadata](https://api.github.com/repos/scality/cloudserver).

Scality-led S3 server, with backend and identity services in the Zenko ecosystem.
**JavaScript; Apache-2.0.** Latest published GitHub non-prerelease: [9.4.6](https://github.com/scality/Backbeat/releases/tag/9.4.6), **2026-12-14**. [Pinned source/license](https://github.com/scality/Backbeat/tree/12c2b96a912dd917ce7a53931f18c9d30a2059ab); [repository metadata](https://api.github.com/repos/scality/Backbeat).

Backbeat is the asynchronous queue/worker component for replication/lifecycle,
not another object engine. Maintained releases exist; multi-service scope and
Node.js differ from the preferred Rust direction. **Reference only** for
CloudServer and **Reference only** for Backbeat: inspect queue/retry design for
own managed mode; adopting the pair would require requalifying vending and
metadata restore under Lakekeeper/davit ([screening](SCREENING.md#zenko-cloudserver)).

#### OpenStack Swift s3api

Swift **2.38.3**, annotated tag **2026-10-21**; Python, Apache-2.0,
OpenStack community governance ([pinned evidence](SCREENING.md#openstack-swift-s3api),
[release register](https://releases.openstack.org/hibiscus/#swift)).
Swift's own replicated storage system gains an S3 surface through middleware.
**Reference only**: established storage architecture, but scoped catalog STS is
not found in screening; no reason to insert an auth adapter while SeaweedFS works.
It is not simply a transparent alternative S3 endpoint for Trino/Sail/PyIceberg.

#### CubeFS

**Go; Apache-2.0.** Latest published GitHub non-prerelease: [v3.6.0](https://github.com/cubefs/cubefs/releases/tag/v3.6.0), **2026-08-12**. [Pinned source/license](https://github.com/cubefs/cubefs/tree/f6a14a59e59960345fc7da9061ec546d39f8ee81); [repository metadata](https://api.github.com/repos/cubefs/cubefs).

CNCF/community distributed filesystem/object platform; objectnode provides S3
beside its filesystem architecture. More substrate to operate than a standalone
S3 layer. **Evaluate** only for a future combined POSIX/object requirement;
[screened scoped-vending gap](SCREENING.md#cubefs-objectnode) prevents treating
its gateway as a drop-in Lakekeeper backend. Own DataFusion benefits from no
new POSIX layer unless a measured workload needs it.

### Additional engine survey (not runtime-admitted)

#### NVIDIA AIStore

**Go; MIT.** Latest published GitHub non-prerelease: [v1.5.2](https://github.com/NVIDIA/aistore/releases/tag/v1.5.2), **2026-11-01**. [Pinned source/license](https://github.com/NVIDIA/aistore/tree/38dfeb3671cc293577a1f63f620021e2129e47ca); [repository metadata](https://api.github.com/repos/NVIDIA/aistore).

NVIDIA-led store/cache for AI datasets, with target nodes, proxy nodes, remote
backends, prefetch, EC/mirroring and batch/ETL surfaces in its pinned README.
That is a different value proposition from a minimal durable Iceberg backend.
**Evaluate** as an acceleration/reference option for later AI workloads;
Lakekeeper-compatible scoped STS and atomic Iceberg client behavior are **not
found** in this review. Do not replace the SeaweedFS data path on feature breadth.

#### LinkedIn Ambry

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [v0.3.115](https://github.com/linkedin/ambry/releases/tag/v0.3.115), **2020-02-22**. [Pinned source/license](https://github.com/linkedin/ambry/tree/07b00a9849be6e1f38e0410bece648f93a5ba92b); [repository metadata](https://api.github.com/repos/linkedin/ambry).

LinkedIn-origin Java distributed blob store: partitioned storage and router /
frontend architecture rather than an S3-first lakehouse product. The latest
GitHub release is old; current security-fix cadence, maintained S3 scope and
catalog STS were **not found** in this bounded release review. **Reference only**
for blob-store architecture. It would require a new S3/auth adaptation layer
under Lakekeeper/davit, with no demonstrated benefit for our execution engines.
Do not call the whole project dead solely from that release timestamp.

#### DAOS

**C; BSD-2-Clause-Patent.** Latest published GitHub non-prerelease: [v2.8.1](https://github.com/daos-stack/daos/releases/tag/v2.8.1), **2026-10-27**. [Pinned source/license](https://github.com/daos-stack/daos/tree/933c60759f23caed9bbabe7ec7bba1c43b4de1c1); [repository metadata](https://api.github.com/repos/daos-stack/daos).

DAOS community storage stack, with Intel copyright in the source grant;
C storage engine and Go control components, client libraries and a distributed
object API ([README][daos-readme]). Latest-release activity is evidence of a
maintained stack, not evidence of S3/STS compatibility. **Not relevant** to the
current S3 lakehouse: it introduces a different client/storage substrate;
scoped SeaweedFS-compatible vending and Trino/Sail/PyIceberg interchange were
not found. Revisit only for an independently approved HPC storage requirement.

#### CORTX

**Jupyter Notebook; Apache-2.0.** Latest published GitHub non-prerelease: [2.0.0-790](https://github.com/Seagate/cortx/releases/tag/2.0.0-790), **2022-06-09**. [Pinned source/license](https://github.com/Seagate/cortx/tree/7c6b0f80b2155b6b9f28039ac6aa18f042c97a0e); [repository metadata](https://api.github.com/repos/Seagate/cortx).

Seagate-origin multi-component object-storage stack; umbrella repo language
statistics describe tooling/notebooks, not its C/C++/Go component implementation
([component map][cortx-readme]). Archived repository and 2022 release fail K2
for a new adoption. **Reference only** for historical architecture; no stack
insertion or own-catalog dependency. Do not revive an abandoned upstream as a
shortcut to durability engineering.

#### OpenIO SDS

Historic distributed object store with C and Python services and an S3 front end,
maintained historically by OpenIO; [20.04 architecture/build docs][openio-docs]
still describe it. The historic documented repo at `open-io/oio-sds` returned
404, so latest release/date, current license grant and current governance are
**not found** ([API][openio-api], reviewed 2026-12-25). Historical license often
quoted elsewhere is not substituted for a verified current grant.
**Not relevant**: stale public distribution/evidence makes it a dead-end for
this screening, but archival status or legal project death is **not found**.
No basis to add it below Lakekeeper or to depend on its code for an own build.

#### Riak CS

**Erlang; Apache-2.0.** Latest published GitHub non-prerelease: [2.1.2](https://github.com/basho/riak_cs/releases/tag/2.1.2), **2019-04-09**. [Pinned source/license](https://github.com/basho/riak_cs/tree/2b4b685bae5d72a3cc004c2c00b4a52879768f48); [repository metadata](https://api.github.com/repos/basho/riak_cs).

Basho-origin Erlang S3 layer over Riak, requiring the wider Riak ecosystem.
The repository is archived and the last GitHub release is from 2019; that is a
concrete K2 failure. **Not relevant** for the current architecture; historic
bucket-policy/distributed-blob design only, not a credential-vending solution
for Lakekeeper/davit. Treat old “S3 compatible” comparisons as historical.

#### LeoFS

**Erlang; Apache-2.0.** Latest published GitHub non-prerelease: [1.4.4](https://github.com/leo-project/leofs/releases/tag/1.4.4), **2020-06-02**. [Pinned source/license](https://github.com/leo-project/leofs/tree/4ff701e0f4a4cf39a968dbe078b9c2412a22f995); [repository metadata](https://api.github.com/repos/leo-project/leofs).

Leo-project/community Erlang distributed object storage with gateway, manager
and storage roles ([README][leofs-readme]). Last published release is 2020,
well beyond the 18-month K2 window; a newer security release was **not found**.
**Not relevant**: do not add a stale storage stack under modern Iceberg clients.
The repo need not be archived to fail our maintenance gate; avoid confusing it
with unrelated products using the same name.

Silo, MaxIOFS and VaultS3 are also engines. Their releases, features and maturity
are in [RESERVES](RESERVES.md); all three receive **Evaluate** here, with
**Evaluate later** as the architecture verdict. None becomes an approved
shortlist addition. S3Proxy and Versity below are gateway choices, not a new
source of backend durability.

## Data versioning: what exactly gets branched?

### lakeFS: object namespace versioning above a store

**Go; BSL-1.1 (current); Apache-2.0 at 1.86.0.** Latest published GitHub non-prerelease: [v1.89.1](https://github.com/treeverse/lakeFS/releases/tag/v1.89.1), **2026-12-23**. [Pinned source/license](https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91); [repository metadata](https://api.github.com/repos/treeverse/lakeFS).

Treeverse Labs-led Go service. **Reference only** for current adoption: latest
code is BSL-1.1, with production additional-use restrictions to unmodified,
internal use and a four-year Apache-2.0 conversion, not present-day OSI open
source ([pinned LICENSE][lake-license]). Release [v1.87.0, 2026-09-22][lake-change]
explicitly changed license from Apache-2.0 and removed pluggable IAM/ACL reference
server support. **v1.86.0 (2026-08-05)** has an [Apache-2.0 license at its own
commit][lake-old-license]; security maintenance of that old line is **not found**.
Do not silently freeze an old version as a supported solution. This new evidence
changes the landscape assessment, not the already-screened engine shortlist.

Architecture, at the reviewed current source/docs boundary:

- A lakeFS repository maps a logical path at a branch/commit/tag to an immutable
  physical object. Branch creation shares existing committed metadata/data;
  commits publish a staged change set; merges reconcile histories and may
  report conflicts. It does not copy the entire bucket per branch
  ([Graveler source][lake-graveler], [architecture][lake-architecture]).
- The service has a **key/value metadata store** for mutable references/staging,
  with source backends for local storage, PostgreSQL, DynamoDB and Cosmos DB;
  committed range/metarange metadata lives in object storage. Therefore it
  introduces a metadata control-plane dependency as well as retained data
  ([KV source][lake-kv], [committed metadata][lake-committed]).
- S3 Gateway translates repository/reference paths and proxies bytes. A client
  using resolved physical locations/presigned access can bypass the gateway;
  the Enterprise Iceberg REST path returns physical table locations. These are
  different security boundaries ([gateway source][lake-gateway],
  [Iceberg guide][lake-iceberg], [architecture][lake-architecture]).
- Hooks gate or react to commit/merge operations: embedded Lua, synchronous
  webhooks and Airflow trigger support are documented. A pre-commit validation
  failure can stop promotion; asynchronous jobs are not a transaction on the
  backend ([hooks][lake-hooks], [source][lake-actions]).
- GC must trace retained branches/commits and retention rules before deleting
  unreferenced physical objects. Versioned object-store expiry alone cannot
  understand those references. Older Spark GC documentation remains public;
  current standalone GC is labeled Enterprise and mark-only, and hosted
  managed GC is a commercial service. Do not infer all GC variants are free
  ([retention source][lake-retention], [Spark GC][lake-gc],
  [standalone GC][lake-sgc], [managed GC][lake-mgc]).

Credential/auth model, important for our stack:

- lakeFS API/S3 Gateway keys identify a **lakeFS** identity, not the backend's
  access key. Backend credentials belong to the service; authorization must
  protect the logical repository/reference and any physical path it discloses
  ([auth source][lake-auth], [gateway source][lake-gateway]).
- Current vendor edition docs describe Community single-user versus Enterprise
  access control, SSO/audit, multi-tenancy, mount and Iceberg REST catalog;
  Cloud is managed Enterprise. These are vendor-documented edition boundaries,
  not features proved in the public community binary ([editions][lake-editions],
  [hosted][lake-hosted]).
- The versioned Iceberg integration guide describes Enterprise REST catalog
  and table-data permissions separately from metadata permissions. Vending uses
  configured S3 STS roles/policies where supported; unsupported backend/location/
  permission combinations cannot be assumed to return credentials. Validate
  client refresh, 900-second sessions and error/fallback semantics before any
  use with SeaweedFS STS ([v1.75 guide][lake-iceberg-vend]).

**Fit:** potentially useful for reproducible *unstructured* datasets and
promotion hooks; it does not replace erasure coding or backup. For Iceberg,
putting both Lakekeeper and lakeFS in charge of table pointer/version authority
would need an explicit integration design. Direct physical vending also changes
whether logical branch policies protect data. First compare native Iceberg refs
and Nessie; current license and Enterprise scope make lakeFS a design reference
for own catalog/DataFusion, not a component we need today. Current commercial
license compatibility for later hosted mode is not approved.

### Project Nessie

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [nessie-0.110.2](https://github.com/projectnessie/nessie/releases/tag/nessie-0.110.2), **2026-12-18**. [Pinned source/license](https://github.com/projectnessie/nessie/tree/0b3d209e44a73e0462c3828ece617045cb990425); [repository metadata](https://api.github.com/repos/projectnessie/nessie).

Project Nessie community, Java; a transactional, Git-like catalog across tables,
with branches/tags/commits/merges at **catalog metadata** level rather than an
S3 gateway versioning arbitrary objects ([source][nessie-source]).
**Evaluate**: a plausible catalog alternative/reference when cross-table
promotion becomes a requirement; do not run two independent authorities over
the same Iceberg table. Existing Lakekeeper/davit integration would be replaced
or explicitly bridged, not merely accelerated. Nessie's GC traces retained refs;
its [0.110.2 GC docs][nessie-gc] matter before snapshot expiry. Credential vending
is detailed below. Trino/Sail/PyIceberg compatibility with our exact profiles
remains not verified; own DataFusion could use its REST interface later.

### Native Iceberg branches and tags

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [apache-iceberg-1.12.0](https://github.com/apache/iceberg/releases/tag/apache-iceberg-1.12.0), **2026-09-30**. [Pinned source/license](https://github.com/apache/iceberg/tree/212aa894e919ff9fdf89160da4aadcbe6858ac01); [repository metadata](https://api.github.com/repos/apache/iceberg).

ASF-governed format and Java reference implementation, not another storage
service. Branches retain mutable snapshot references; tags name retained
snapshots; per-ref retention interacts with snapshot expiration
([versioned branch/tag docs][iceberg-refs], [spec][iceberg-spec]).
**Adopt-candidate** for a minimal versioning capability study: use the existing
catalog/store and check support separately in Trino, Sail, PyIceberg and later
own DataFusion/catalog. This avoids an extra object namespace service, but
single-table refs do not automatically give Nessie-style multi-table atomic
promotion or arbitrary-file branches. Those are architectural distinctions,
not a claim that every current client supports every ref operation.

### DVC

**Python; Apache-2.0.** Latest published GitHub non-prerelease: [3.67.1](https://github.com/iterative/dvc/releases/tag/3.67.1), **2026-03-31**. [Pinned source/license](https://github.com/iterative/dvc/tree/356dfa03278058b02df42124f243c2c345329dae); [repository metadata](https://api.github.com/repos/iterative/dvc).

Iterative/community Python tool: Git tracks lightweight dataset/pipeline
metadata; content is cached and stored in remote backends such as S3
([source][dvc-source]). **Evaluate** for model/training data reproducibility
outside transactional Iceberg; long release lineage, but exact backend/client
matrix here is not verified. It fits beside the lakehouse as a client workflow,
not between Lakekeeper and SeaweedFS, and does not vend per-table engine STS.
No new catalog is needed merely to store DVC artifacts.

### Dolt

**Go; Apache-2.0.** Latest published GitHub non-prerelease: [v2.9.1](https://github.com/dolthub/dolt/releases/tag/v2.9.1), **2026-12-24**. [Pinned source/license](https://github.com/dolthub/dolt/tree/2ed0f350835d77d1091a6da1a8e03649576549d4); [repository metadata](https://api.github.com/repos/dolthub/dolt).

DoltHub-led Go SQL database with Git-like branches/merges ([source][dolt-source]).
**Reference only**: useful semantics for conflicts and data review, but relational
storage/query execution overlaps our engines and is not an S3 object layer or
Iceberg REST catalog. Release activity does not make its storage interchangeable
with SeaweedFS. Study UX/merge contracts for the own-catalog decision, not a
second database under Trino/Sail/PyIceberg.

### Hugging Face Xet / xet-core

**Rust; Apache-2.0.** Latest published GitHub non-prerelease: [v1.8.2](https://github.com/huggingface/xet-core/releases/tag/v1.8.2), **2026-12-08**. [Pinned source/license](https://github.com/huggingface/xet-core/tree/3ff166d55c89838e4600715e9c304f4d0f42cacf); [repository metadata](https://api.github.com/repos/huggingface/xet-core).

Hugging Face-led Rust content-addressed transfer/deduplication client core for
large model/dataset files ([source][xet-source]). **Reference only**: relevant
for later ML artifact distribution and chunk deduplication. It is not a general
S3 server or Iceberg catalog; the hosted HF service has separate terms and a
continuous release lifecycle, with backend internals/license **not found** in
this client repository. Lakekeeper's table authority and SeaweedFS STS remain
unchanged; own DataFusion may read resulting files without adopting this protocol.

## Catalogs and credential vending

All five below are catalog-layer choices. **None repairs a backend that ignores
session-policy scope.** “S3-compatible” alone does not mean an AWS STS service
exists. Reuse R-VEND-001–010 and qualify exact endpoint, role, duration,
read/write policy, response refresh and indirect-target authorization.

### Lakekeeper (baseline)

**Rust; Apache-2.0.** Latest published GitHub non-prerelease: [v0.15.3](https://github.com/lakekeeper/lakekeeper/releases/tag/v0.15.3), **2026-12-11**. [Pinned source/license](https://github.com/lakekeeper/lakekeeper/tree/b347211addeb40ff50755776f79ab45e48bc8210); [repository metadata](https://api.github.com/repos/lakekeeper/lakekeeper).

Lakekeeper project/community, Rust with PostgreSQL catalog state; active pre-1.0
release line, already the platform's catalog baseline ([source][lk-source],
[platform requirements](REQUIREMENTS.md#catalog-vended-credentials)).
**Adopt-candidate (retain baseline)**: keep davit in front and SeaweedFS STS
under it. It is also the closest language/reference fit for an own Rust catalog.

[Storage docs at the pin][lk-s3] configure STS vending on S3/S3-compatible stores
with endpoint/path-style/role settings. Current [storage overview][lk-storage]
lists S3 (including compatible stores/R2/OSS), ADLS via SAS and GCS tokens;
these rolling docs are not proof every option shipped in 0.15.3. Store-side STS
and policy intersection must exist. Disable remote signing for our isolated
warehouses even when an upstream example offers it. Exact Trino/Sail/PyIceberg
and 900-second profile behavior remains governed by the platform evidence,
not by the broader latest-doc matrix.

### Apache Polaris

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [apache-polaris-1.9.1](https://github.com/apache/polaris/releases/tag/apache-polaris-1.9.1), **2026-11-29**. [Pinned source/license](https://github.com/apache/polaris/tree/7bee99eab42b19ac2172aa63c19d055b989ea1df); [repository metadata](https://api.github.com/repos/apache/polaris).

ASF-governed Java Iceberg REST catalog with catalog/principal/role permissions.
Recent 1.x lineage; operational/upgrade behavior here is desk evidence only.
**Evaluate** as a vending/policy reference for own catalog, not an immediate
Lakekeeper/davit replacement ([source][polaris-source]).

[Version 1.9.0 S3 docs][polaris-s3] describe `AssumeRole` and subscoped credentials
for AWS and STS-capable compatible stores, configurable S3/STS endpoints and
path style. `stsUnavailable` skips vending rather than inventing scoped keys;
client static credentials in that mode do **not** meet R-VEND-010. Public cloud
storage integrations also include Azure/GCS in the [pinned source][polaris-source];
our SeaweedFS dialect and client refresh are **not verified**. The own-catalog
lesson is to keep storage integration, trust, base credentials and session-policy
generation explicit, independent of REST metadata authorization.

### Unity Catalog OSS

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [v0.8.0](https://github.com/unitycatalog/unitycatalog/releases/tag/v0.8.0), **2026-12-10**. [Pinned source/license](https://github.com/unitycatalog/unitycatalog/tree/9b024ca1ec65aaedbc49d3d6df4db7e57d1c00d7); [repository metadata](https://api.github.com/repos/unitycatalog/unitycatalog).

Unity Catalog open-source project (Databricks-origin), Java; models tables,
volumes and other data/AI assets, not only Iceberg ([source][uc-source]).
**Evaluate** for credential/external-location design; broader object model may
be unnecessary beside Lakekeeper. OSS behavior must not be inferred from
Databricks' commercial catalog feature list.

[Current vendor/project vending docs][uc-vend] describe AWS STS AssumeRole,
Azure delegation SAS and GCS downscoping. [S3-compatible settings model][uc-s3] and current vending documentation describe
external-location credentials, endpoint/path style, optional role-based STS
scope, and explicit static-key fallback modes; [pinned credential code][uc-code]
and [scope tests][uc-tests] are release-specific evidence, not a test run here.
Without enforcing STS, static key vending is not prefix isolation. Server key
storage/encryption and Iceberg REST endpoint compatibility need explicit review
before substituting it for Lakekeeper/davit. Exact SeaweedFS request compatibility,
900-second issuance and Sail/Trino/PyIceberg matrix remain **not verified**.

### Apache Gravitino

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [v2.0.0](https://github.com/apache/gravitino/releases/tag/v2.0.0), **2026-12-07**. [Pinned source/license](https://github.com/apache/gravitino/tree/8c686b88569e9416f5802cc2d53ba4763fde094a); [repository metadata](https://api.github.com/repos/apache/gravitino).

ASF-governed Java metadata federation service, with an Iceberg REST server among
other catalog/connectivity surfaces ([source][gravitino-source]). A maintained
2.0 release adds integration scope, not automatic fit with a small self-hosted
lakehouse. **Evaluate** as federation/vending reference for the own catalog;
no need to add a metalake service just to keep today's SeaweedFS credentials.

[2.0.0 credential docs][gravitino-vend] distinguish token providers (S3 STS,
Alibaba OSS, GCS, ADLS, COS in supported catalog combinations) from static
secrets. S3 uses role-based scoped tokens; [1.1.0 docs][gravitino-sts] explicitly
document an alternative STS endpoint for compatible stores. Exact 2.0 client/
backend combinations require the versioned matrix; do not say all providers
work for every catalog. Static credentials do not enforce per-table grants.
Trino/Sail/PyIceberg/davit interoperability and 900-second behavior are **not
verified**. Useful lesson: make token-vending privilege distinct from secret export.

### Nessie vending

Nessie's release/license/governance are above. **Evaluate** as the same component,
not a second install. [0.110.2 configuration][nessie-config] includes S3 endpoint,
STS session cache and client/server IAM options; [REST guide][nessie-rest]
distinguishes STS vending from remote request signing. S3-compatible stores need
an STS endpoint; GCS downscoping and ADLS support have different scope boundaries
and maturity. The guide warns that ADLS privilege scope is at filesystem level,
not identical to S3 prefix scope. [Trino docs][nessie-trino] require credential
vending rather than S3 remote signing. SeaweedFS-specific roles/session policies,
Sail/PyIceberg and exact engine refresh remain **not verified**. Choose this
catalog only for its versioned-table semantics, not to duplicate Lakekeeper's
existing vending responsibility.

## Caching, acceleration and filesystem layers

### Alluxio

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [v2.9.4](https://github.com/Alluxio/alluxio/releases/tag/v2.9.4), **2024-06-11**. [Pinned source/license](https://github.com/Alluxio/alluxio/tree/07a622a201e23edece004b5577247173b5cc0658); [repository metadata](https://api.github.com/repos/Alluxio/alluxio).

Alluxio project/company-led Java data orchestration/cache layer between compute
and remote storage ([source][alluxio-source]). Latest public GitHub release is
2024-06-11; current commercial product cadence is a separate channel and public
security-fix maintenance for this pin is **not found** here.
**Reference only**: distributed caching could help repeat Parquet reads, but
adds consistency, credentials and recovery boundaries. No cache benchmark or
SeaweedFS-session propagation is verified; do not introduce it in front of
Trino/Sail/PyIceberg before measuring cache misses and redundant reads.

### JuiceFS

**Go; Apache-2.0.** Latest published GitHub non-prerelease: [v1.4.2](https://github.com/juicedata/juicefs/releases/tag/v1.4.2), **2026-10-22**. [Pinned source/license](https://github.com/juicedata/juicefs/tree/46af7afa9f819b8c9ddafd475fb828d22fe9dd17); [repository metadata](https://api.github.com/repos/juicedata/juicefs).

Juicedata/community Go POSIX filesystem over object storage, with a separate
metadata engine (Redis/SQL-compatible choices) and local/distributed caching
([source][juice-source]). It is maintained; metadata HA and restore add another
system. **Evaluate** for future workloads that require POSIX/model-file access,
not as a default S3 acceleration layer. The gateway exposes S3 over the
filesystem; it does not make SeaweedFS STS table policies automatically protect
all FUSE users. Keep native S3 for Lakekeeper/Trino/Sail/PyIceberg; own DataFusion
can use an S3 library without a filesystem mount.

### foyer (Rust)

**Rust; Apache-2.0.** Latest published GitHub non-prerelease: [v0.22.6](https://github.com/foyer-rs/foyer/releases/tag/v0.22.6), **2026-09-09**. [Pinned source/license](https://github.com/foyer-rs/foyer/tree/dd46245c45071d1036331e4e2c48e15386017b96); [repository metadata](https://api.github.com/repos/foyer-rs/foyer).

Community Rust library for memory+disk caching, not a distributed S3 service
([source][foyer-source]). Pre-1.0 public API is a maturity consideration, not
proof of bad cache correctness. **Evaluate** inside an own DataFusion worker or
front gateway after measuring repeated reads. Keys must include object version /
identity and tenant scope; never let a cache bypass authorization or return old
Iceberg metadata. No standalone foyer deployment or new component is needed now.

### AIStore acceleration / native engine caches

AIStore's pinned release and license are above; **Evaluate** only for a measured
AI prefetch/cache workload. Before any separate cache, compare [Ceph D3N][ceph-d3n]
and [RustFS object data cache][rust-cache] at the screening pins; both are
**Reference only** for this survey, not new shortlist entries. Cache state is
reconstructible acceleration, while correctness depends on origin identity and
credential handling. Built-in caches are not proof of parity in eviction,
tenant accounting or Range-read behavior. SeaweedFS baseline performance comes
first (R-PERF-001/002).

## Gateways, policy and transport proxies

### Versity Gateway

**Go; Apache-2.0.** Latest published GitHub non-prerelease: [v1.12.0](https://github.com/versity/versitygw/releases/tag/v1.12.0), **2026-12-07**. [Pinned source/license](https://github.com/versity/versitygw/tree/830eaa9e09dc69ac2c9305d27bc1682d264f83c9); [repository metadata](https://api.github.com/repos/versity/versitygw).

Versity Software-led Go S3 interface over filesystem/backend adapters, with
IAM/STS surfaces in the [pinned project][versity-source]. Maintained releases
and a public conformance suite make it worth watching, but durability is the
backend's responsibility. **Evaluate** for a possible auth front/gateway
option C, not as a redundant wrapper around a working SeaweedFS S3 endpoint.
[SCREENING](SCREENING.md#versity-gateway) keeps exact policy/session, signature
and platform admission gaps open. Lakekeeper/davit compatibility must be tested;
this is not permission to expose filesystem paths around table grants.

### S3Proxy

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [s3proxy-4.3.0](https://github.com/gaul/s3proxy/releases/tag/s3proxy-4.3.0), **2026-11-28**. [Pinned source/license](https://github.com/gaul/s3proxy/tree/e3add035382e6d61909467e338f5ed97082e8056); [repository metadata](https://api.github.com/repos/gaul/s3proxy).

Andrew Gaul/contributors' Java S3-to-jclouds backend adapter. Maintained but
backend-dependent; [experimental GetFederationToken][s3proxy-sts] is distinct
from AssumeRole. **Evaluate** narrowly for adapters/conformance fixtures;
architecture verdict **Evaluate later** in [RESERVES](RESERVES.md#s3proxy).
Lakekeeper would need a driven equivalent vending adapter and complete signature/
policy validation before it could secure an unsupported store. Do not add it
merely to hide Garage's missing STS or to change backend encryption semantics.

### Envoy

**C++; Apache-2.0.** Latest published GitHub non-prerelease: [v1.40.2](https://github.com/envoyproxy/envoy/releases/tag/v1.40.2), **2026-10-27**. [Pinned source/license](https://github.com/envoyproxy/envoy/tree/b2d89e0ae53916f28770771fbdd49c5c99c5c5a2); [repository metadata](https://api.github.com/repos/envoyproxy/envoy).

Envoy/CNCF community C++ transport proxy. Mature release lineage, with
[external authorization][envoy-auth] and [AWS request signing][envoy-sign]
filters at the pinned version. **Evaluate** for a separately designed S3 front
boundary if nginx cannot cover requirements. Upstream signing creates outgoing
signatures; it is not a complete incoming S3 SigV4/STS/session-policy server.
External auth must see every meaning-changing field/body and every indirect
key. Preserve SeaweedFS STS by default; own DataFusion/catalog do not require
an Envoy-specific protocol.

### nginx

**C; BSD-2-Clause.** Latest published GitHub non-prerelease: [release-1.31.11](https://github.com/nginx/nginx/releases/tag/release-1.31.11), **2026-12-09**. [Pinned source/license](https://github.com/nginx/nginx/tree/e9b917e3736f8088f5e950cd118a9767760cb3b4); [repository metadata](https://api.github.com/repos/nginx/nginx).

NGINX/F5-led C reverse proxy; [auth_request][nginx-auth] can ask an external
authorizer, while TLS/routing live at the proxy. **Adopt-candidate (existing
platform pattern)** for transport coverage, not as an S3 IAM engine. Mature
project; exact platform nginx-ubi image/profile evidence comes from
[REQUIREMENTS](REQUIREMENTS.md#immutable-source-register), not this upstream tag.
A header-only allow/deny check does not authorize each DeleteObjects key/copy
source or validate streamed payloads. Keep the store's STS boundary intact.

### OpenResty

**C; BSD-style core; bundled licenses separate.** Latest published GitHub non-prerelease: [v1.31.9.1](https://github.com/openresty/openresty/releases/tag/v1.31.9.1), **2026-11-25**. [Pinned source/license](https://github.com/openresty/openresty/tree/fd029bbd07cd4bcf0a152c002063a631db4dfeb7); [repository metadata](https://api.github.com/repos/openresty/openresty).

OpenResty community bundles nginx, LuaJIT and modules; core copyright/license
is BSD-style, bundled components have separate grants ([license][openresty-license]).
It lets developers implement policy/routing scripts beside the proxy;
**Reference only** for a possible policy prototype. A custom Lua S3 verifier
would be security-critical software we own, not a free STS implementation.
No SeaweedFS vending compatibility or indirect-body checks were verified.
Rust gateway option C should compare qualified libraries before adding a second
language/security implementation.

### External policy servers (OPA-style pattern)

A policy decision server evaluates supplied attributes; it is not the service
that authenticates S3 signatures, extracts every key or enforces the response.
For a concrete maintained integration, Ceph's [pinned OPA adapter][ceph-opa]
(Ceph pin/license/governance above) is **Reference only**. A separate policy
server release/language/license has **not been selected** here. The own-gateway
lesson is to keep extraction, authentication, policy decision and enforcement
as separately testable duties. This pattern cannot repair unchecked storage
paths by itself, and adds an availability dependency to engine reads.

## Encryption and KMS

### OpenBao

**Go; MPL-2.0.** Latest published GitHub non-prerelease: [v2.7.4](https://github.com/openbao/openbao/releases/tag/v2.7.4), **2026-12-17**. [Pinned source/license](https://github.com/openbao/openbao/tree/d4c90227aed1b223f313500d5aaccef7c39fdc3f); [repository metadata](https://api.github.com/repos/openbao/openbao).

OpenBao community/Linux Foundation project, Go secrets/key service with Transit
and authentication components ([source][bao-source]). Maintained MPL-2.0 fork
line; availability, unseal/restore and access policies still need qualification.
**Adopt-candidate** for a later shared key-service design. It can sit beside
SeaweedFS/RustFS as a key backend, outside table catalog transactions; own
catalog must back up references/secrets without treating it as an object store.
Prefer existing documented adapters before adding KES or a custom key server.

### HashiCorp Vault

**Go; BSL-1.1 (current).** Latest published GitHub non-prerelease: [v2.2.3](https://github.com/hashicorp/vault/releases/tag/v2.2.3), **2026-12-21**. [Pinned source/license](https://github.com/hashicorp/vault/tree/3631218127df4bcfc3abc48622ac262e43d48470); [repository metadata](https://api.github.com/repos/hashicorp/vault).

HashiCorp/IBM-led Go secrets manager. Current [source license][vault-license]
is BSL-1.1, converting individual versions after four years to MPL-2.0;
additional-use terms restrict competitive hosted/embedded offerings. Older
MPL releases do not establish current maintenance. **Reference only** for key
service/auth/lease patterns, not a new OSS managed-mode dependency. Engine
Vault adapters are not proof that a given OpenBao version is interchangeable;
qualify the needed Transit operations and authentication path.

### MinIO KES

**Go; AGPL-3.0 (source grant review required for reuse).** Latest published GitHub non-prerelease: [2025-03-12T09-35-18Z](https://github.com/minio/kes/releases/tag/2025-03-12T09-35-18Z), **2025-03-12**. [Pinned source/license](https://github.com/minio/kes/tree/3516828509b215fe55dde6676f219f79f101aea8); [repository metadata](https://api.github.com/repos/minio/kes).

MinIO's Go Key Encryption Server fronts external keystores and controls data-key
operations ([source][kes-source]). Repository metadata is archived and its
README marks deprecation; **Reference only**, not a fresh KMS recommendation.
It is neither object storage nor the final durable keystore. Community MinIO's
node→KES→KMS model is useful, but inherits KES availability and external key
backup dependencies. [Silo's maintained fork link](RESERVES.md#silo-pgstyminio-now-pgstysilo)
is worth checking only if Silo is later chosen.

### KMIP implementations

**Python; Apache-2.0.** Latest published GitHub non-prerelease: [v0.10.0](https://github.com/OpenKMIP/PyKMIP/releases/tag/v0.10.0), **2020-02-25**. [Pinned source/license](https://github.com/OpenKMIP/PyKMIP/tree/53fa326bd43e8da1e7cc910c3188756184ee0758); [repository metadata](https://api.github.com/repos/OpenKMIP/PyKMIP).

PyKMIP/OpenKMIP community Python implementation, useful for protocol learning
and tests ([source][pykmip-source]); old public release and production key-server
qualification **not found**. **Reference only**; do not make it the platform's
key authority without a separate maintenance/HA/security review.

**Rust; BSL-1.1.** Latest published GitHub non-prerelease: [cosmian-kms-5.31.0](https://github.com/Cosmian/kms/releases/tag/cosmian-kms-5.31.0), **2026-12-18**. [Pinned source/license](https://github.com/Cosmian/kms/tree/82343aeb88fbbb8a88075cc6e0cf4b4fcd4d8e2f); [repository metadata](https://api.github.com/repos/Cosmian/kms).

Cosmian-led Rust server with KMIP interfaces ([source][cosmian-source]). Its
[pinned BSL-1.1 license][cosmian-license] adds production CPU limits and excludes
third-party service use, with later MPL conversion. **Reference only**, despite
the useful Rust implementation: not an OSI dependency candidate for managed mode.
A KMIP protocol choice does not select a qualified server, HSM, restore process
or license.

### SSE-KMS in the four engines

All rows dated 2026-12-25, at SCREENING pins; support means source/doc evidence,
not verified encryption correctness, external KMS interoperability or tenant isolation.

| Engine | SSE-KMS desk evidence | Architecture implication |
| --- | --- | --- |
| SeaweedFS 4.59 | [SSE-KMS implementation][sw-kms] and [backend tree][sw-kms-tree] include local, AWS, Azure, GCP and OpenBao implementations. | KMS selection/credentials are service configuration. Qualify local versus external failure/restore behavior; do not assume per-tenant key separation. |
| RustFS 1.1.0 | [OpenBao compatibility][rust-bao], [Vault auth][rust-vault] and [AWS backend guide][rust-aws]. | Direct backend integrations; compare rotation, authentication, outage behavior and Range/multipart scope. No need to inherit MinIO KES automatically. |
| Garage 2.6.0 | [Compatibility][garage-s3] documents SSE-C; SSE-KMS **not found**. | An external KMS alone does not create a missing S3 server feature. Disk/client encryption have different keys and semantics. |
| Ceph RGW 21.2.2 | [Encryption][ceph-sse], [Vault][ceph-vault], [Barbican][ceph-barbican], [KMIP][ceph-kmip]. | RGW is encryption boundary, RADOS stores encrypted objects. Key-server HA/backup remains separate; exact OpenBao compatibility not verified. |

## Backup, replication and migration

### rclone

**Go; MIT.** Latest published GitHub non-prerelease: [v1.76.1](https://github.com/rclone/rclone/releases/tag/v1.76.1), **2026-12-09**. [Pinned source/license](https://github.com/rclone/rclone/tree/90b51bb9bccc1df9ab0edb9524b30345315ab00b); [repository metadata](https://api.github.com/repos/rclone/rclone).

Community Go transfer/sync tool with many backends including S3 ([source][rclone-source]).
Long-lived release lineage; object metadata/version/lock preservation depends
on backend and flags. **Adopt-candidate** for a future migration/independent copy
runbook, not a catalog-consistent live backup by itself. Coordinate a retained
catalog snapshot and reachable files; avoid sync deletion propagating an operator
mistake into the backup. Use separate credentials from Lakekeeper's table grants.
Own DataFusion needs no special integration.

### restic

**Go; BSD-2-Clause.** Latest published GitHub non-prerelease: [v0.20.0](https://github.com/restic/restic/releases/tag/v0.20.0), **2026-11-19**. [Pinned source/license](https://github.com/restic/restic/tree/9c88ff768f10c192dc6a87619a65a16374080e33); [repository metadata](https://api.github.com/repos/restic/restic).

Community Go encrypted/deduplicated backup client for files and repository
backends, including S3 ([source][restic-source]). **Adopt-candidate** for control
plane/configuration and selected file backups. It does not natively make an
arbitrary live Iceberg namespace/catalog snapshot atomic. Plan metadata/object/
key restore order and retention; repository maintenance/deletion permission must
be separated from append-only backup credentials. No backup or restore was run.

### Velero

**Go; Apache-2.0.** Latest published GitHub non-prerelease: [v1.19.0](https://github.com/vmware-tanzu/velero/releases/tag/v1.19.0), **2026-11-23**. [Pinned source/license](https://github.com/vmware-tanzu/velero/tree/037f46918b63b9d4141e4051a22380802c2d615a); [repository metadata](https://api.github.com/repos/vmware-tanzu/velero).

Velero community/VMware-origin Go Kubernetes backup controller for cluster
resources and persistent volumes ([source][velero-source]). **Evaluate** if
our deployment adopts Kubernetes. It complements object-store exports and
PostgreSQL/catalog backups; a saved Deployment manifest is not a bucket backup.
No reason to add it to a non-Kubernetes self-hosted stack. Plugin snapshots and
application-consistent restore require later qualification.

### Native replication and immutable copies

**Adopt-candidate (design pattern)**: inspect [SeaweedFS replication][sw-source],
[RustFS site/bucket replication][rust-site] and [Ceph multisite][ceph-multi] at
the pins above before a separate replicator. Garage's [geo replicas][garage-arch]
are within its own cluster design. These are not additional projects with
independent release/licenses. Replication may faithfully propagate deletes,
corrupt application writes or compromised credentials. Independent backups
need a distinct recovery authority, plus complete catalog and key state.

**Object Lock for ransomware** is a capability, not a backup product. MinIO's
[retention reference](MINIO-FEATURE-CATALOG.md#metadata-and-retention) compares
S/R/G/C evidence; compliance/governance/legal hold must be exercised under an
attacker-independent identity and retention policy. It cannot protect a lost
KMS key, a compromised catalog pointer, or all underlying administrator disk
operations. This is recovery design analysis against R-OPS-004, not a regulatory
certification or an assurance that backups are immutable today.

## Rust building blocks (only if existing solutions leave a proved gap)

### Apache OpenDAL

**Rust; Apache-2.0.** Latest published GitHub non-prerelease: [v0.60.0](https://github.com/apache/opendal/releases/tag/v0.60.0), **2026-12-08**. [Pinned source/license](https://github.com/apache/opendal/tree/5680570a88347660c075d9d190c880e78adab4b4); [repository metadata](https://api.github.com/repos/apache/opendal).

ASF-governed Rust storage access abstraction for many backends ([source][opendal-source]).
**Adopt-candidate (library study)** for own gateway/maintenance clients, not a
storage engine. Backend adapters, retry/observability layers and capability
reporting avoid implementing every client API. They do not provide table IAM,
STS issuance, durable placement, an Iceberg catalog or a complete S3 server.
Compare its contract to DataFusion's object_store integration before choosing.

### object_store (Arrow Rust ecosystem)

**Rust; Apache-2.0.** Latest published GitHub non-prerelease: [v0.14.3](https://github.com/apache/arrow-rs-object-store/releases/tag/v0.14.3), **2026-12-13**. [Pinned source/license](https://github.com/apache/arrow-rs-object-store/tree/f6b63d9be6524fdf5af0a7fd6142ea9318c16cd7); [repository metadata](https://api.github.com/repos/apache/arrow-rs-object-store).

ASF Rust object-store client abstraction, now in its own repository rather than
assuming current code remains inside arrow-rs ([source][os-source]).
**Adopt-candidate (first library to inspect)** for own DataFusion integration:
async object access, ranges and conditional operations match our engine work.
It does not supply distributed replication or policy enforcement. Check refresh
callbacks for vended STS, endpoint/path style and client checksum behavior.
The separate [arrow-rs release][arrow-release] is not its crate version.

### s3s

Apache-2.0, Rust, Nugine/project contributors. Latest non-yanked stable crate
**0.17.0**, **2026-09-24** ([registry][s3s-crate]); GitHub release publication
**not found** in `s3s-project/s3s` API. Source snapshot
[`81dccd0cef57`][s3s-source] declares protocol/policy/SigV4-related crates.
**Evaluate** as the first server-protocol library for gateway option C; a
framework still needs our credential store, authorization, tenant boundaries,
streaming-body validation and backend consistency. No security/conformance
claim follows from generated API types. Do not begin an engine just because a
server can answer PUT/GET.

### RustFS and Garage crate reuse

**Evaluate** RustFS Apache-2.0 [workspace/source boundaries][rust-crates] for
protocol/IAM/EC components; **Reference only** Garage AGPL-3.0-only
[workspace][garage-crates] pending O3. Same versions/governance as above;
independent stable library release/contracts were **not found** here. RustFS's
EC implementation is described as crate-private in its [architecture contract][rust-ec].
A source tree full of crates is not a supported SDK. Forking internal crates
inherits format, upgrade, dependency and advisory maintenance; review licenses
and public APIs before estimating reuse savings for own DataFusion/catalog.

### Erasure-coding libraries

- **reed-solomon-erasure**: Rust, MIT, community/darrenldl lineage; latest
  non-yanked stable crate **6.0.0**, **2022-09-23** ([registry][rse-crate],
  [source][rse-source]). The source project says it is seeking maintainers.
  **Reference only** until maintenance is resolved. Encoding/reconstruction
  routines do not decide shard placement, fsync, quorum, repair scheduling or
  durable metadata.
- **reed-solomon-simd**: Rust, **MIT AND BSD-3-Clause**, Anders Trier/project
  contributors; stable crate **3.1.0**, **2025-10-14** ([registry][rss-crate],
  [versioned docs][rss-docs]). **Evaluate** for algorithm/backend portability
  only after an engine build is justified; exact native amd64/arm64 behavior
  is **not verified**. Field/format interoperability must be explicit:
  [RustFS's EC contract][rust-ec] distinguishes its modern MinIO-compatible
  GF(2^8) codec from legacy GF(2^16) objects. Do not swap codecs by name alone.

No crate installation or new dependency is authorized by these verdicts.

## Reusable conformance suites

### ceph/s3-tests

**Python; MIT.** Latest published GitHub non-prerelease: **not found** ([release API](https://api.github.com/repos/ceph/s3-tests/releases)); source snapshot `5b3987116eca`. [Pinned source/license](https://github.com/ceph/s3-tests/tree/5b3987116eca0b4b8fa57d6b10f3db57bab196b6); [repository metadata](https://api.github.com/repos/ceph/s3-tests).

Ceph/community Python integration tests (MIT grant in source), no GitHub release
publication found; repo metadata currently says archived. **Adopt-candidate
(test corpus)**, not a live dependency to auto-follow. Pin a reviewed source
commit and preserve unsupported cases as explicit gaps, even if upstream moved
maintenance elsewhere. Cover S3 operations, versioning, ACL/policy/STS subsets
as present; no suite alone proves our R-TLS, R-VEND, crash or Iceberg requirements
([source][s3tests-source]). Maintained successor location is **not found** in
this review, so do not infer active upstream support from its historical name.

### MinIO Mint

**Go; Apache-2.0.** Latest published GitHub non-prerelease: [1.0.0](https://github.com/minio/mint/releases/tag/1.0.0), **2018-06-29**. [Pinned source/license](https://github.com/minio/mint/tree/37a6cd87380a89e50a65b284906dfdfe03e5a87a); [repository metadata](https://api.github.com/repos/minio/mint).

MinIO-led multi-SDK compatibility suite; Apache-2.0, primarily Go with other
language runners ([source][mint-source]). Archived repo and very old published
release: **Reference only** for reusable cases. A containerized bundle is neither
a fresh SDK matrix nor license/security maintenance. Any reuse must pin code
and client versions in later approved CI; no Mint image was acquired here.

### Versity's suite

Same release/license/governance as Versity Gateway above. Suite is **inside
`versity/versitygw/tests`**, not an assumed separate `versitygw-tests` repository.
Shell/Bats plus REST/SDK fixtures are described in its [pinned tests README][versity-tests].
**Adopt-candidate (test corpus)**: compare it with ceph/s3-tests and the sibling
STS/signature suites, preserving expected errors and conditional/versioning
semantics. Backend-specific exclusions must never turn into unreported passes.
Not run here; exact selected-client coverage remains **not verified**.

### Iceberg REST and platform integration suites

ASF Iceberg's [REST implementation/tests][iceberg-tests] (same 1.12.0/Apache-2.0
pin above) and [RustFS Tables harness][rust-tables] are **Evaluate** sources for
protocol cases, not a universal certification. Client libraries differ in
refresh, FileIO, addressing and conditional writes. The platform's six existing
suites plus pinned PyIceberg/Trino/Sail/Lakekeeper/davit integration remain the
mandatory starting corpus ([REQUIREMENTS suite register](REQUIREMENTS.md#six-suite-port-register)).
An S3 CRUD pass does not establish catalog transaction or scoped-vending behavior.

## Managed services: feature references only

All entries below are **Reference only**, not self-hosted candidates. **License:
commercial service terms; implementation language/source/license: not found;
latest downloadable server release/date: not applicable** (continuous service).
Governance is the named vendor. Maturity is public service documentation, not
our availability/security qualification. Every feature statement is **vendor
states, reviewed 2026-12-25**. No account was accessed and no prices are used.

### Cloudflare R2 and Basin Catalog (formerly R2 Data Catalog)

Cloudflare operates S3-compatible storage, location hints, scoped tokens and
advertises zero egress charges ([R2 docs][r2-docs]). Current docs call the
built-in Iceberg REST offering **Basin Catalog**, generally available, formerly
R2 Data Catalog ([catalog docs][r2-catalog]). Useful managed-mode references are
object/catalog identity, maintenance and engine access; do not confuse a managed
catalog with an S3 engine. Lakekeeper/SeaweedFS remain self-hosted; own catalog/
DataFusion can study endpoint and credential contracts without adopting Cloudflare.

### Backblaze B2

Backblaze operates native and S3-compatible APIs; docs describe presigned
GET/PUT, SSE-B2/SSE-C and limits in ACL/tagging/POST behavior ([S3 API][b2-docs]).
That page, updated 2025-12-10, is not evidence about a newer separately documented
IAM-STS API. Current complete STS/table-vending compatibility is **not found**
here. Useful lesson for our managed mode: publish precise API exceptions, not
“works with S3” marketing. No impact on current catalog or engine selection.

### Wasabi

Wasabi operates commercial S3-compatible storage. [Object Lock API docs][wasabi-lock]
describe governance/compliance and per-object retention; a separate bucket
“Compliance” feature must not be conflated with standard S3 Object Lock
([distinction][wasabi-compliance]). Useful reference for backup administration
and tenant recovery UX. Per-table SeaweedFS-style STS integration and exact
Trino/Sail/PyIceberg behavior are **not verified**; no vendor account is needed
for this architecture reference.

### Tigris

Tigris operates S3-compatible distributed object storage. Vendor docs describe
global placement/caching, snapshots/forks and shadow-bucket migration
([overview][tigris-docs]). Useful reference for managed dataset forks and
migration workflows; these are vendor claims, not measured consistency or
zero-downtime guarantees. A bucket fork does not automatically coordinate an
Iceberg catalog fork. Keep existing catalog/credentials and study retention/
namespace semantics for the later own catalog.

### AWS S3 Express One Zone

AWS operates a directory-bucket storage class localized to one Availability Zone
([docs][aws-express]). Useful reference for an explicit latency versus failure-
domain product choice; vendor performance percentages are not copied as results.
It has a different bucket/API/session surface from general S3. **Not a goal to
clone by default**: current self-hosted Trino/Sail/PyIceberg need ordinary object
semantics and verified durability first.

### AWS S3 Tables

AWS operates table buckets containing Iceberg tables and automated compaction,
snapshot management and unreferenced-file removal ([docs][aws-tables]).
Useful reference for later managed-table maintenance and catalog/storage joint
operations, not proof that maintenance belongs in the storage engine. Compare
RustFS Tables, Lakekeeper and Amoro before own catalog design; own DataFusion
should remain a client of a clear commit protocol.

### AWS S3 Vectors

AWS operates vector buckets/index APIs with similarity queries and metadata
filters; current docs also list full-text/hybrid search ([docs][aws-vectors]).
This is a separate API, not evidence that an S3 PUT/GET store performs vector
search or that Iceberg files become a vector index. Useful product reference for
managed AI storage only. It does not solve today's credential or catalog gates.

## Table maintenance, lineage and AI surfaces

### Apache Amoro

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [v0.9.0-incubating](https://github.com/apache/amoro/releases/tag/v0.9.0-incubating), **2026-11-10**. [Pinned source/license](https://github.com/apache/amoro/tree/18d12b99d5297dbd0bb4eb72517c4855d75210f6); [repository metadata](https://api.github.com/repos/apache/amoro).

ASF incubating Java lakehouse management service with optimizer workers,
compaction/layout/data-expiration responsibilities, and Iceberg support
([source][amoro-source]). **Evaluate** for later table maintenance. It adds a
service and job lifecycle; keeping ordinary Iceberg tables versus its mixed
formats is an explicit choice. Start with native Iceberg maintenance procedures
and catalog-safe retention before inserting AMS beside Lakekeeper/davit.
Own DataFusion could execute maintenance later, but must use catalog commit
concurrency rules and preserve retained snapshots/branches.

### OpenLineage

**Java; Apache-2.0.** Latest published GitHub non-prerelease: [1.56.0](https://github.com/OpenLineage/OpenLineage/releases/tag/1.56.0), **2026-12-14**. [Pinned source/license](https://github.com/OpenLineage/OpenLineage/tree/e7640aec5049810e8595161dd590c88d57d1b810); [repository metadata](https://api.github.com/repos/OpenLineage/OpenLineage).

LF AI & Data community project defining run/job/dataset events with Java/Python
integrations and a JSON model ([source][lineage-source]); primarily Java in repo
statistics, multi-language in use. **Adopt-candidate (event model)** for later
lineage rather than inventing an object-event-only lineage scheme. Storage
notifications identify file operations; query/catalog execution knows table
commits and input/output jobs. Correlate those signals instead of claiming a
PUT proves an Iceberg transaction. No new event backend or Trino/Sail connector
is selected by this survey; own DataFusion/catalog can emit the model later.

### Native table/vector surfaces versus application services

[AIStor's current tables/agent-memory reference](MINIO-FEATURE-CATALOG.md#aistor-additions-separate-commercialcurrent-doc-reference),
[RustFS Tables][rust-tables] and [Vectors matrix][rust-vectors] at 1.1.0 are
**Reference only** as integrated-product ideas (their release/license/governance
are above or in SCREENING). Supported subsets and maintenance boundaries matter
more than endpoint names. A later managed platform may package table maintenance,
lineage and artifact indexing around SeaweedFS without changing the engine.
Vector/agent features are not new required S3 gates, and no AI feature justifies
weakening least privilege or object durability.

## What to look at next (ranked top 8)

1. **Native Iceberg refs + Project Nessie** — decide whether we need single-table
   snapshots or cross-table promotion before adding a Git-for-data layer.
2. **Lakekeeper vending internals + Polaris** — compare scoped policy generation,
   refresh and endpoint handling as input to the own-catalog-later decision.
3. **RustFS 1.1 Tables / metadata / EC contracts** — determine how much already
   exists before estimating an own storage engine or embedded catalog.
4. **OpenBao with SeaweedFS/RustFS/Ceph adapters** — define key ownership, outage,
   rotation and backup contract; transport encryption alone does not cover it.
5. **ceph/s3-tests + Versity tests + sibling suites** — reuse a pinned corpus
   while retaining the platform-specific STS/integrity assertions.
6. **object_store + OpenDAL + s3s** — separate the cost of a Rust client, front
   gateway and full durable store; inspect stable APIs before proposing reuse.
7. **Silo and MaxIOFS reserves** — watch maintained MinIO continuity versus a
   small independent engine; qualify auth/durability before shortlist promotion.
8. **Native Iceberg maintenance / Amoro + rclone/restic recovery** — prioritize
   complete catalog/data/key recovery and safe GC before distributed caching.

lakeFS remains useful reading for object branches and hooks, but its current
license/edition boundaries lower adoption priority. Alluxio/foyer/AIStore need a
measured caching workload before they warrant architecture changes.

## Evidence limits

No candidate conformance, binary provenance verification, dual-architecture
execution, benchmark, crash/recovery exercise, cloud IAM flow, legal review or
commercial entitlement verification occurred. Exact active-maintainer counts,
bus factors, service implementation languages and unpublicized releases are
**not found** unless stated. Source licenses take precedence over repository
license classifiers. Rolling docs are dated observations, not immutable release
contracts; version-specific claims link pinned code or versioned docs. References
to commercial features identify what a vendor documents, not independently
verified outcomes. Follow the existing options ladder before any own build.

[lake-license]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/LICENSE
[lake-graveler]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/pkg/graveler
[lake-kv]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/pkg/kv
[lake-committed]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/pkg/graveler/committed
[lake-gateway]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/pkg/gateway
[lake-actions]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/pkg/actions
[lake-auth]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/pkg/auth
[lake-retention]: https://github.com/treeverse/lakeFS/tree/ef2c0524a3c4082c9fbacd301f5a926a2fd61d91/pkg/graveler/retention
[nessie-source]: https://github.com/projectnessie/nessie/blob/0b3d209e44a73e0462c3828ece617045cb990425/README.md
[dvc-source]: https://github.com/iterative/dvc/blob/356dfa03278058b02df42124f243c2c345329dae/README.rst
[dolt-source]: https://github.com/dolthub/dolt/blob/2ed0f350835d77d1091a6da1a8e03649576549d4/README.md
[xet-source]: https://github.com/huggingface/xet-core/blob/3ff166d55c89838e4600715e9c304f4d0f42cacf/README.md
[lk-source]: https://github.com/lakekeeper/lakekeeper/blob/b347211addeb40ff50755776f79ab45e48bc8210/README.md
[lk-s3]: https://github.com/lakekeeper/lakekeeper/blob/b347211addeb40ff50755776f79ab45e48bc8210/docs/docs/storage-s3.md
[polaris-source]: https://github.com/apache/polaris/blob/7bee99eab42b19ac2172aa63c19d055b989ea1df/README.md
[uc-source]: https://github.com/unitycatalog/unitycatalog/blob/9b024ca1ec65aaedbc49d3d6df4db7e57d1c00d7/README.md
[uc-code]: https://github.com/unitycatalog/unitycatalog/tree/9b024ca1ec65aaedbc49d3d6df4db7e57d1c00d7/server/src/main/java/io/unitycatalog/server/service/credential/aws
[uc-tests]: https://github.com/unitycatalog/unitycatalog/blob/9b024ca1ec65aaedbc49d3d6df4db7e57d1c00d7/server/src/test/java/io/unitycatalog/server/sdk/tempcredential/S3CompatibleCredentialScopeTest.java
[gravitino-source]: https://github.com/apache/gravitino/blob/8c686b88569e9416f5802cc2d53ba4763fde094a/README.md
[daos-readme]: https://github.com/daos-stack/daos/blob/933c60759f23caed9bbabe7ec7bba1c43b4de1c1/README.md
[cortx-readme]: https://github.com/Seagate/cortx/blob/7c6b0f80b2155b6b9f28039ac6aa18f042c97a0e/README.md
[leofs-readme]: https://github.com/leo-project/leofs/blob/4ff701e0f4a4cf39a968dbe078b9c2412a22f995/README.md
[alluxio-source]: https://github.com/Alluxio/alluxio/blob/07a622a201e23edece004b5577247173b5cc0658/README.md
[juice-source]: https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/README.md
[foyer-source]: https://github.com/foyer-rs/foyer/blob/dd46245c45071d1036331e4e2c48e15386017b96/README.md
[versity-source]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/README.md
[versity-tests]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/tests/README.md
[s3proxy-sts]: https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/docs/STS.md
[envoy-auth]: https://github.com/envoyproxy/envoy/blob/b2d89e0ae53916f28770771fbdd49c5c99c5c5a2/api/envoy/extensions/filters/http/ext_authz/v3/ext_authz.proto
[envoy-sign]: https://github.com/envoyproxy/envoy/blob/b2d89e0ae53916f28770771fbdd49c5c99c5c5a2/api/envoy/extensions/filters/http/aws_request_signing/v3/aws_request_signing.proto
[nginx-auth]: https://github.com/nginx/nginx/blob/e9b917e3736f8088f5e950cd118a9767760cb3b4/src/http/modules/ngx_http_auth_request_module.c
[bao-source]: https://github.com/openbao/openbao/blob/d4c90227aed1b223f313500d5aaccef7c39fdc3f/README.md
[vault-license]: https://github.com/hashicorp/vault/tree/3631218127df4bcfc3abc48622ac262e43d48470/LICENSE
[kes-source]: https://github.com/minio/kes/blob/3516828509b215fe55dde6676f219f79f101aea8/README.md
[pykmip-source]: https://github.com/OpenKMIP/PyKMIP/blob/53fa326bd43e8da1e7cc910c3188756184ee0758/README.rst
[cosmian-source]: https://github.com/Cosmian/kms/blob/82343aeb88fbbb8a88075cc6e0cf4b4fcd4d8e2f/README.md
[cosmian-license]: https://github.com/Cosmian/kms/tree/82343aeb88fbbb8a88075cc6e0cf4b4fcd4d8e2f/LICENSE
[rclone-source]: https://github.com/rclone/rclone/blob/90b51bb9bccc1df9ab0edb9524b30345315ab00b/README.md
[restic-source]: https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/README.md
[velero-source]: https://github.com/vmware-tanzu/velero/blob/037f46918b63b9d4141e4051a22380802c2d615a/README.md
[opendal-source]: https://github.com/apache/opendal/blob/5680570a88347660c075d9d190c880e78adab4b4/README.md
[os-source]: https://github.com/apache/arrow-rs-object-store/blob/f6b63d9be6524fdf5af0a7fd6142ea9318c16cd7/README.md
[s3tests-source]: https://github.com/ceph/s3-tests/blob/5b3987116eca0b4b8fa57d6b10f3db57bab196b6/README.rst
[mint-source]: https://github.com/minio/mint/blob/37a6cd87380a89e50a65b284906dfdfe03e5a87a/README.md
[amoro-source]: https://github.com/apache/amoro/blob/18d12b99d5297dbd0bb4eb72517c4855d75210f6/README.md
[lineage-source]: https://github.com/OpenLineage/OpenLineage/blob/e7640aec5049810e8595161dd590c88d57d1b810/README.md
[sw-source]: https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/README.md
[sw-kms]: https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/weed/s3api/s3_sse/sse_kms.go
[sw-kms-tree]: https://github.com/seaweedfs/seaweedfs/tree/60e76eee9075655a9020b59f1251431b2241f40a/weed/kms
[rust-cache]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/operations/object-data-cache.md
[rust-bao]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/operations/kms-openbao-compatibility.md
[rust-vault]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/operations/vault-kms-authentication.md
[rust-aws]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/operations/kms-aws-backend-guide.md
[rust-site]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/operations/site-replication-operations.md
[rust-crates]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/crate-boundaries.md
[rust-ec]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/erasure-coding.md
[rust-tables]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/s3-tables-support-matrix.md
[rust-vectors]: https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/s3-vectors-support-matrix.md
[garage-s3]: https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/s3-compatibility.md
[garage-arch]: https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/design/internals.md
[garage-crates]: https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/Cargo.toml
[ceph-d3n]: https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/d3n_datacache.rst
[ceph-opa]: https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/opa.rst
[ceph-sse]: https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/encryption.rst
[ceph-vault]: https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/vault.rst
[ceph-kmip]: https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/kmip.rst
[ceph-barbican]: https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/barbican.rst
[ceph-multi]: https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/multisite.rst
[lake-change]: https://github.com/treeverse/lakeFS/releases/tag/v1.87.0
[lake-old-license]: https://github.com/treeverse/lakeFS/blob/36fad6476e23c118b91247523a0c7fb045cead4e/LICENSE
[lake-architecture]: https://docs.lakefs.io/concepts/architecture/
[lake-iceberg]: https://docs.lakefs.io/integrations/iceberg.html
[lake-hooks]: https://docs.lakefs.io/guides/hooks/
[lake-gc]: https://docs.lakefs.io/v1.77/howto/garbage-collection/gc/
[lake-sgc]: https://docs.lakefs.io/admin/garbage-collection/standalone-gc/
[lake-mgc]: https://docs.lakefs.io/admin/garbage-collection/managed-gc/
[lake-editions]: https://docs.lakefs.io/v1.83/enterprise/
[lake-hosted]: https://docs.lakefs.io/admin/install/hosted/
[lake-iceberg-vend]: https://docs.lakefs.io/v1.75/integrations/iceberg-rest-catalog/
[openio-docs]: https://docs.openio.io/latest/source/sandbox-guide/build_from_source.html
[openio-api]: https://api.github.com/repos/open-io/oio-sds
[iceberg-refs]: https://github.com/apache/iceberg/blob/212aa894e919ff9fdf89160da4aadcbe6858ac01/docs/docs/branching.md
[iceberg-spec]: https://github.com/apache/iceberg/blob/212aa894e919ff9fdf89160da4aadcbe6858ac01/format/spec.md
[iceberg-tests]: https://github.com/apache/iceberg/tree/212aa894e919ff9fdf89160da4aadcbe6858ac01/core/src/test/java/org/apache/iceberg/rest
[nessie-config]: https://projectnessie.org/nessie-0-110-2/configuration/
[nessie-rest]: https://projectnessie.org/guides/iceberg-rest/
[nessie-trino]: https://projectnessie.org/nessie-0-110-2/trino/
[nessie-gc]: https://projectnessie.org/nessie-0-110-2/gc/
[lk-storage]: https://docs.lakekeeper.io/docs/latest/storage/
[polaris-s3]: https://polaris.incubator.apache.org/releases/1.9.0/configuration/configuring-polaris-for-production/configuring-aws-s3-cloud-storage-specific/
[uc-vend]: https://unitycatalog.io/docs/explanation/credential-vending/
[uc-s3]: https://github.com/unitycatalog/unitycatalog/blob/9b024ca1ec65aaedbc49d3d6df4db7e57d1c00d7/api/Models/S3CompatibleSettings.md
[gravitino-vend]: https://gravitino.apache.org/docs/2.0.0/security/credential-vending/
[gravitino-sts]: https://gravitino.apache.org/docs/1.1.0/security/credential-vending/
[openresty-license]: https://github.com/openresty/openresty/blob/fd029bbd07cd4bcf0a152c002063a631db4dfeb7/COPYRIGHT
[arrow-release]: https://github.com/apache/arrow-rs/releases/tag/60.2.0
[s3s-crate]: https://crates.io/api/v1/crates/s3s/0.17.0
[s3s-source]: https://github.com/s3s-project/s3s/tree/81dccd0cef5784cb437f72ebc7ac5e773434571b
[rse-crate]: https://crates.io/api/v1/crates/reed-solomon-erasure/6.0.0
[rse-source]: https://github.com/rust-rse/reed-solomon-erasure/tree/ac2b561e406fedcccd144a436580921906d3eee9
[rss-crate]: https://crates.io/api/v1/crates/reed-solomon-simd/3.1.0
[rss-docs]: https://docs.rs/reed-solomon-simd/3.1.0/reed_solomon_simd/
[r2-docs]: https://developers.cloudflare.com/r2/
[r2-catalog]: https://developers.cloudflare.com/basin-catalog/
[b2-docs]: https://www.backblaze.com/docs/cloud-storage-s3-compatible-api
[wasabi-lock]: https://docs.wasabi.com/apidocs/object-lock-with-the-wasabi-s3-api
[wasabi-compliance]: https://docs.wasabi.com/docs/en/immutability-compliance-and-object-locking
[tigris-docs]: https://www.tigrisdata.com/docs/overview.md
[aws-express]: https://docs.aws.amazon.com/AmazonS3/latest/userguide/directory-bucket-high-performance.html
[aws-tables]: https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html
[aws-vectors]: https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors.html
