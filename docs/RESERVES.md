# Reserve projects: what they would actually add

Desk review: **2026-12-25 UTC**. All facts, counts and judgments below carry
that date. Pins match [SCREENING](SCREENING.md); the Silo repository now resolves
to `pgsty/silo`, with no change to the screened commit. A reserve is an option
to watch, not an approved shortlist addition. SeaweedFS remains the platform
store. No binaries, images, runtime tests, scanners or benchmarks were used.
Unknown = **not found**; behavior under our workload = **not verified**.

The key distinction: **Silo continues MinIO; MaxIOFS and VaultS3 are independent
engines; S3Proxy and Versity translate S3 to another backend.** None is a
required companion to SeaweedFS. An engine replaces the storage layer; a gateway
adds a security/translation boundary; neither automatically replaces Lakekeeper
or the davit catalog gateway. See the [landscape](LANDSCAPE.md) for non-engine
alternatives and the [MinIO catalogue](MINIO-FEATURE-CATALOG.md) for feature terms.

## Verdicts at a glance

These are review recommendations, not owner decisions or conformance outcomes.

| Project | Include in our architecture? | Why / next condition |
| --- | --- | --- |
| Silo | **Evaluate later** | Most direct way to study maintained community MinIO behavior; no existing MinIO estate to preserve, and AGPL/support/durability qualification remain. |
| MaxIOFS | **Evaluate later** | MIT and integrated tenant/IAM surfaces are interesting; small independent engine must first meet session-policy and metadata/data failure requirements. |
| VaultS3 | **Evaluate later** | Broad features, explicit one-person/beta boundaries; catalog-callable prefix-scoped STS and multi-node durability remain open. |
| S3Proxy | **Evaluate later** | Useful backend adapter; experimental GetFederationToken is not Lakekeeper's AssumeRole dialect. Add only for a concrete unsupported backend/use case. |
| Versity Gateway | **Evaluate later** | Stronger gateway/test-corpus reserve; backend supplies durability. Qualify its STS and signature boundaries before option-C use. |

No reserve merits **Yes as component** today. That verdict follows from the
existing working baseline and open Gates, not a finding that these projects
are insecure or have no useful features. “No” would prematurely close useful
future options. Their LANDSCAPE verdict is **Evaluate**, with the narrower
architecture timing stated here.

## Silo (pgsty/minio, now pgsty/silo)

**What it is.** A community continuation of MinIO's open server, not AIStor and
not an authorization plugin for another store. PGSTY says it exists to maintain
builds, security fixes, packages and the fuller console after upstream's
community distribution/console retreat ([pinned README][silo-readme]).
This makes it the closest reserve to the [community feature reference](MINIO-FEATURE-CATALOG.md),
but compatibility remains release-specific.

**Who and how old.** PGSTY/Pigsty community; independent of MinIO, Inc.
The GitHub repository was created **2025-10-25**; that is the fork repository's
age, not the age of inherited MinIO code ([repository metadata][silo-repo]).
Pinned SECURITY identifies fork-specific contacts `ron@pgsty.com` and
`rh@vonng.com`; paid engineering headcount, active maintainer count and a
foundation governance structure were **not found** ([security policy][silo-security]).
The README records the rename from `pgsty/minio` to `pgsty/silo` on **2026-08-06**.
Use the new name when following releases; old URLs redirect.

**Pin / license.** **RELEASE.2026-12-16T00-00-00Z**, published **2026-12-15**,
commit `863e1f307ed264f79dbb4a54f49e31d99c9c9e2e`
([release][silo-release]); Go, inherited **AGPL-3.0-or-later** source grants
([STS source][silo-sts], [license][silo-license]). Managed-mode obligations
remain owner decision O3; a fork does not erase upstream obligations.

**What it brings.** These are source/project-documented capabilities, not passes:

- MinIO-family S3 object/versioning/retention behavior and local EC/healing;
  server pools and xl.meta storage lineage ([EC source][silo-ec],
  [object metadata][silo-xl]).
- IAM policies, users/groups/service accounts and STS APIs, including inline
  session-policy paths. This is relevant to Lakekeeper-style scoped vending,
  but inherited syntax does not establish all R-VEND assertions
  ([STS handler][silo-sts], [IAM][silo-iam]).
- Bucket/site replication, lifecycle/tiering and notification mechanisms as
  maintained by this fork ([replication][silo-rep], [site replication][silo-site]).
- Restored/maintained console, renamed client/package stack, multi-architecture
  delivery and release provenance/SBOM surfaces. Project claims of maintained
  compatibility need checking against actual server/console/client pins
  ([README][silo-readme], [release assets][silo-release]). No asset was fetched.

**Architecture in plain words.** Servers split object bytes into data/parity
shards across an erasure set. Each shard carries per-object metadata rather
than relying on a separate object metadata database; namespace locks and quorum
coordinate writes. The admin/identity/replication plane is part of the server
family, with separate console/client/KES-related repositories. It is a
replacement engine, not a lightweight module inside SeaweedFS
([sets][silo-ec], [xl.meta][silo-xl], [locks][silo-lock]).

**Security record and risk.** Public GitHub repository advisory feed returned
**0** published entries on the review date ([feed][silo-advisories]); that is
not an absence-of-vulnerabilities claim. Silo publishes a separate
[security ledger][silo-ledger], identified by the pinned security policy.
That policy records inherited **CVE-2025-62506** and source/fork fix identities;
the README also advertises subsequent security changes. Those are public
upstream records, not new findings. A uniform all-channel severity count and
public report-to-shipped-fix timeline were **not found** here. Do not transfer
MinIO's historical operational record or AIStor support promises to a small fork.

**Include? Evaluate later.** Move it up only if MinIO-specific compatibility is
valuable enough to justify AGPL review and a fifth engine's CI qualification.
For this platform there is no MinIO installation to rescue. Before promotion:
qualify 900-second vending, role/session intersection, indirect targets,
transport identities, crash/repair, format upgrade/rollback and real
multi-node failure domains (R-VEND, R-SIG, R-TLS, R-DUR, R-OPS). Run that only in
approved later CI. A forked KES is not needed simply because Silo exists.

## MaxIOFS

**What it is / why it exists.** An independent Go S3 server with an embedded
web console and tenant administration. Its project positions the integrated
console/IAM/backup experience as an alternative to assembling services or
buying a commercial tier; that is the maintainer's rationale, not evidence of
complete S3 compatibility ([pinned README][max-readme]). It is not a MinIO fork.

**Who and how old.** The README names **Aluisco Ricardo / MaxIOFS**, with
community contributions and paid services from the author. Public repo creation
is **2025-09-28** ([metadata][max-repo]); README copyright mentions 2024–2026,
which is not proof of a public 2024 release. Company/legal support scale and
active maintainer headcount are **not found**. Budget for an author-led support
relationship rather than assuming a large storage vendor.

**Pin / license.** **v1.12.0**, published **2026-12-11**,
commit `936da81c28dd08592025b320718f07ef983afd10`
([release][max-release]); **MIT**, Go server/React console
([license][max-license], [source][max-readme]). A permissive license makes reuse
possible; it does not qualify persistence or IAM.

**What it brings / explicit boundaries.** Project docs state:

- S3 CRUD/multipart/versioning, tags, Object Lock governance/compliance/legal
  hold, lifecycle and browser access features ([S3 source][max-s3]).
- Users/groups/roles, IAM protocol and policies, AssumeRole/GetSessionToken,
  LDAP/OIDC federation and tenant administration ([IAM docs][max-iam],
  [STS docs][max-sts]). Session permissions are described as base-policy AND
  session-policy intersection, with live permission changes and session
  revocation. **Condition and Principal are refused in session policies**.
  That matters: the platform's prefix-scoped ListBucket policy needs a
  compatible condition model, not merely object ARN restriction.
- Encryption at rest, per-object envelope keys, SSE-C, replication and cluster
  parity modes, quotas, metrics and audit/console administration
  ([key operations][max-keys], [README feature/limitations][max-readme]).
  External KMS/HSM and per-tenant encryption keys are listed as not provided;
  local lifecycle tiers are not remote-cloud transitions. Quotas are per node,
  not a proved cluster-wide hard limit.

**Architecture in plain words.** A single binary serves S3/admin/UI and keeps
its local metadata index in **Pebble**; object files/encrypted data live in its
storage directories. Cluster replication/parity must coordinate object bytes,
metadata and shared encryption configuration. That differs from MinIO's
per-shard metadata model and from SeaweedFS's filer/volume split. The project
states parity is **across nodes**, not EC across disks within one node; local
redundancy depends on the underlying filesystem/RAID ([README][max-readme],
[key recovery][max-keys], [module/source tree][max-tree]). Exact metadata
consensus/partition contract sufficient for R-DUR-004 was **not established**
by this review. A feature called “cluster” is not enough evidence.

**Security record and maturity.** Published GitHub advisory feed returned **0**
([feed][max-advisories]); other-channel complete CVE census and report-to-fix
statistics are **not found**. Pinned [security policy][max-security] says only
the latest release receives fixes and documents private reporting. Its stated
nightly security checks are upstream claims, not checks we ran. The README's
cluster-size/testing statements are also maintainer evidence, not our native
multi-host results. Small project age, author dependence, metadata failure
semantics and the narrow session-policy grammar are material uncertainties.

**Include? Evaluate later.** Interesting permissive-license reserve for managed
mode, especially administration/tenant UX. First resolve whether Lakekeeper's
listing/session policy can work without weakening R-VEND-001/003/006. Then
qualify atomic metadata/data persistence, partitions, repair, key restore and
upgrade/rollback. Do not add it as an extra service around SeaweedFS; it would
replace the engine, with its own migration plan.

## VaultS3

**What it is / why it exists.** A separate Go object server, explicitly a
**one-person project**. The maintainer says it was written after MinIO features
he used moved behind paid offerings, initially for personal use
([pinned README][vault-readme]). Do not confuse its name with HashiCorp Vault:
VaultS3 stores objects; Vault is a secrets/key service.

**Who and how old.** Public repository is owned by **Kodiqa Solutions** and
was created **2026-02-22** ([metadata][vault-repo]). Copyright identifies
Kodiqa Solutions; the README explicitly says there is no company support
organization behind the maintainer's commitment. Verified personal legal name,
corporate headcount and additional active maintainers are **not found**.
The under-one-year repo age is not a proxy for inherited dependency maturity.

**Pin / license.** **v5.0.23**, published **2026-12-21**,
commit `06b14cb06e71961ad596f33c341e5041a1481a06`
([release][vault-release]); Go/embedded React dashboard, **AGPL-3.0**
([license][vault-license], [project copyright/grant][vault-readme]). Exact
only-versus-or-later grant for every copied component needs file-level review
before reuse; managed-mode O3 remains open.

**Features and boundaries.** Project docs/source describe:

- Filesystem objects with BoltDB metadata, IAM/policies/OIDC, temporary
  credentials, object versioning/snapshots, retention controls and notifications
  ([architecture][vault-arch], [access control][vault-access]). Its documented
  REST session-token guide is not proof of AWS-wire interoperability. Screening
  found [role/trust/inline-policy source][vault-role]; exact Lakekeeper/davit
  interoperability, minimum lifetime and complete intersection remain
  **not verified**. Do not confuse implementation presence with qualification.
- Single-node multi-disk Reed–Solomon and background repair; optional
  Raft-replicated metadata with hash-ring object placement/replica repair;
  active-active cross-site work ([scaling][vault-scaling], [architecture][vault-arch]).
- SSE modes/local envelope-key service, lifecycle/tiering and scheduled backups;
  full-text/vector/FUSE/virus-scan surfaces are additional application features,
  not Iceberg requirements ([architecture][vault-arch], [security][vault-security]).
  The security policy explicitly says the HashiCorp Vault KMS provider does not
  work and startup refuses it. “SSE-KMS” must not be read as “external KMS qualified.”
- The maintainer's maturity table calls multi-node clustering and active-active
  **beta**, sharding **opt-in**, and backup/tiering **beta**. Tiering restrictions
  include single node and incompatibilities with EC/packing/versioned objects;
  backup restore is described as manual file copy ([maturity table][vault-readme]).
  These explicit limits are more useful than the feature count.

**Architecture in plain words.** In the simple case, a process handles S3 and
UI, stores byte files on disk and maintains a BoltDB index. Optional EC spreads
shards over local drives. Optional cluster mode adds Raft for metadata and a
separate object-placement/replica mechanism, so metadata agreement alone does
not establish current readable object bytes. Backup must preserve index,
objects, configuration and keys together ([architecture][vault-arch],
[scaling/operations][vault-scaling]). The public guide is the starting point;
no crash or failover behavior was reproduced.

**Security record.** Published GitHub feed contains **16** non-withdrawn
advisories: **1 critical, 9 high, 6 medium, 0 low** on the review date
([feed][vault-advisories], [screening census](SCREENING.md#cadence-governance-and-security-record)).
For example **GHSA-86mj-x8hp-88hv**, medium, published **2026-12-21**, names
**5.0.23** as patched ([public advisory][vault-example]). No new flaw is being
reported here. Pinned README states an August 2026 external white-box assessment
and fixes in 4.4.56; report scope/independence and a complete public report-to-fix
timeline are **not verified**. The [security policy][vault-security] promises
response targets; promises are not measured response times.

**Include? Evaluate later.** Useful reference for a small integrated server and
an unusually explicit maturity statement. Broad UI/search features do not close
the current Gate: catalog-callable narrow credentials and distributed durability.
Do not adopt the beta cluster as the platform's only copy of Iceberg data.
A promotion proposal needs scoped vending, byte/index atomicity, multi-host
fault tests, backup+keys restore and an ongoing support plan. None was done here.

## S3Proxy

**What it is / why it exists.** A Java adapter presenting the S3 API over
Apache jclouds-supported storage backends. Its purpose is to let S3 clients
access a backend that has another API, or provide a local/test endpoint.
It is not a distributed storage engine ([pinned README][proxy-readme]).

**Who and how old.** **Andrew Gaul and contributors**; private reporting contact
is `andrew@gaul.org` ([security policy][proxy-security]). Repo creation
**2014-07-27** gives it a much longer public lineage than the other three
reserves ([metadata][proxy-repo]). Active maintainer/team size and a funded
service-level commitment are **not found**. Age does not remove backend-specific
correctness risk.

**Pin / license.** **s3proxy-4.3.0**, published **2026-11-28**,
commit `e3add035382e6d61909467e338f5ed97082e8056`
([release][proxy-release]); Java, **Apache-2.0** ([license][proxy-license]).

**What it brings.** S3 request translation, backend adapters, middleware,
HTTPS/listener configuration and access logging ([README][proxy-readme]).
Versioning/retention/encryption depend on the backend and adapter; the README
lists unsupported bucket replication and backend-specific Object Lock/SSE
limits rather than promising universal semantics. Consult the
[encryption boundary][proxy-encryption] before fronting an encrypted store.

A particularly relevant new surface is **experimental STS GetFederationToken**
([pinned STS guide][proxy-sts]):

- Short-lived SigV4 credentials carry an inline policy; missing policy grants
  nothing. Supported conditions are a subset: StringEquals/StringLike on
  listing prefix/delimiter.
- Documented configurable maximum is **900–129,600 seconds**, with default
  configured maximum **3600 seconds**. Exact minimum accepted request lifetime is
  **not found**. Shared parent-secret configuration lets
  replicas accept tokens without session storage; rotating the parent secret
  revokes its sessions, individual early revocation is not supplied.
- **AssumeRole/GetSessionToken/GetCallerIdentity are not implemented** in that
  guide. Temporary credentials do not support browser POST policies/SigV2.
  Therefore this is not a drop-in Lakekeeper AssumeRole endpoint.

**Architecture in plain words.** A Java HTTP frontend verifies/translates a
request and calls a selected jclouds backend. Backend storage supplies replicas,
EC, metadata durability and any native retention; middleware may change semantics.
A stateless replicated gateway can still depend on a single non-HA backend
([README][proxy-readme], [STS token model][proxy-sts]). It cannot turn a POSIX
folder into a qualified distributed store just by adding an S3 URL.

**Security record.** Published repository GHSA feed returned **3** records:
**2 high, 1 medium** ([feed][proxy-advisories]). Public example
**GHSA-966x-qw22-5rv3**, high, published **2026-09-10**, has no patched version
specified in its upstream field ([advisory][proxy-example]). This is not a
finding that the pinned release is affected or fixed. Public report-to-fix
elapsed time and exhaustive dependency/backend advisories are **not found**.
The experimental STS guide's operational limitations should remain visible;
no independent authentication/security review was performed.

**Include? Evaluate later.** Keep for test fixtures or a concrete backend
translation need. Inserting it ahead of SeaweedFS would add another place to
check signatures and policies without a demonstrated need. For Garage, a
catalog-driven GetFederationToken adapter plus the full R-VEND/R-SIG corpus
would still be required; do not solve K3 by handing engines a broad parent key.
Own Rust gateway option C should compare this design and qualified Rust
libraries rather than assume jclouds translation supplies table isolation.

## Additional reserve: Versity Gateway

**What / who / age.** Versity Software-led Go S3 gateway, typically in front of
POSIX/ScoutFS or another selected backend. Repo created **2023-05-05**;
active maintainer headcount/company engineering size **not found**
([metadata][versity-repo], [README][versity-readme]). It exists to expose existing
storage through S3, not to supply a new EC engine. **v1.12.0**, published
**2026-12-07**, commit `830eaa9e09dc69ac2c9305d27bc1682d264f83c9`,
**Apache-2.0** ([release][versity-release], [license][versity-license]).

**Features / architecture.** Backend adapters, S3 API, IAM/STS surfaces and a
substantial [test corpus][versity-tests]. The separately visible
[AssumeRole handler][versity-sts] and [session policy path][versity-policy] make
it a closer option-C comparison than a generic header-auth proxy. Gateway and
backend/IAM dependencies must be included in the failure model; backend-native
replication/locks do not establish complete S3/STS semantics automatically.
Exact 900-second and policy-intersection behavior for our clients is **not verified**.

**Security / maturity.** [SCREENING's published GHSA census](SCREENING.md#cadence-governance-and-security-record)
records **13** entries (**1 critical, 3 high, 7 medium, 2 low**), with
[GHSA-95v6-hw2v-cpjg][versity-example] naming **1.12.0** as patched;
report-to-fix timing **not found**. Its [private-reporting policy][versity-security]
and current releases are useful maintenance evidence, not a clean security bill.

**Include? Evaluate later.** Worth the reserve slot and immediate test-corpus
reading, not another layer in today's data path. Promote only for a specific
backend/frontend gap that survives the options ladder and after Lakekeeper/davit
scoped-vending qualification. No reason to wrap SeaweedFS by default.

## What remains unverified

These dossiers did not verify artifact signatures, actual running version,
architecture support, TLS profiles, session-policy enforcement, complete S3
compatibility, multi-node fault behavior, fsync/power-loss semantics, performance,
external KMS, restore or upgrade safety. License obligations for a specific
managed deployment and commercial support/entitlements were not legally reviewed.
Advisory counts are feed observations, not vulnerability totals or comparisons
of project quality. No active-maintainer count or median response time was
invented. No unpublished flaw was investigated or found in this desk task.

[silo-repo]: https://api.github.com/repos/pgsty/silo
[silo-advisories]: https://api.github.com/repos/pgsty/silo/security-advisories?state=published&per_page=100
[silo-release]: https://github.com/pgsty/silo/releases/tag/RELEASE.2026-12-16T00-00-00Z
[silo-readme]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/README.md
[silo-license]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/LICENSE
[silo-security]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/SECURITY.md
[silo-tree]: https://github.com/pgsty/silo/tree/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e
[max-repo]: https://api.github.com/repos/MaxIOFS/MaxIOFS
[max-advisories]: https://api.github.com/repos/MaxIOFS/MaxIOFS/security-advisories?state=published&per_page=100
[max-release]: https://github.com/MaxIOFS/MaxIOFS/releases/tag/v1.12.0
[max-readme]: https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/README.md
[max-license]: https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/LICENSE
[max-security]: https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/SECURITY.md
[max-tree]: https://github.com/MaxIOFS/MaxIOFS/tree/936da81c28dd08592025b320718f07ef983afd10
[vault-repo]: https://api.github.com/repos/kodiqa-solutions/VaultS3
[vault-advisories]: https://api.github.com/repos/kodiqa-solutions/VaultS3/security-advisories?state=published&per_page=100
[vault-release]: https://github.com/kodiqa-solutions/VaultS3/releases/tag/v5.0.23
[vault-readme]: https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/README.md
[vault-license]: https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/LICENSE
[vault-security]: https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/SECURITY.md
[vault-tree]: https://github.com/kodiqa-solutions/VaultS3/tree/06b14cb06e71961ad596f33c341e5041a1481a06
[proxy-repo]: https://api.github.com/repos/gaul/s3proxy
[proxy-advisories]: https://api.github.com/repos/gaul/s3proxy/security-advisories?state=published&per_page=100
[proxy-release]: https://github.com/gaul/s3proxy/releases/tag/s3proxy-4.3.0
[proxy-readme]: https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/README.md
[proxy-license]: https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/LICENSE
[proxy-security]: https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/SECURITY.md
[proxy-tree]: https://github.com/gaul/s3proxy/tree/e3add035382e6d61909467e338f5ed97082e8056
[versity-repo]: https://api.github.com/repos/versity/versitygw
[versity-advisories]: https://api.github.com/repos/versity/versitygw/security-advisories?state=published&per_page=100
[versity-release]: https://github.com/versity/versitygw/releases/tag/v1.12.0
[versity-readme]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/README.md
[versity-license]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/LICENSE
[versity-security]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/.github/SECURITY.md
[versity-tree]: https://github.com/versity/versitygw/tree/830eaa9e09dc69ac2c9305d27bc1682d264f83c9
[silo-sts]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/sts-handlers.go
[silo-ec]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/erasure-sets.go
[silo-xl]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/xl-storage-format-v2.go
[silo-iam]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/iam.go
[silo-rep]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/bucket-replication.go
[silo-site]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/site-replication.go
[silo-lock]: https://github.com/pgsty/silo/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/internal/dsync/drwmutex.go
[max-s3]: https://github.com/MaxIOFS/MaxIOFS/tree/936da81c28dd08592025b320718f07ef983afd10/docs/reference/s3-compatibility.md
[max-iam]: https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/docs/console/iam.md
[max-sts]: https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/docs/s3/sts.md
[max-keys]: https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/docs/operations/encryption-keys.md
[vault-arch]: https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/docs/ARCHITECTURE.md
[vault-access]: https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/docs/ACCESS-CONTROL.md
[vault-scaling]: https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/docs/SCALING.md
[proxy-sts]: https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/docs/STS.md
[proxy-encryption]: https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/docs/Encryption.md
[versity-sts]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/iamapi/internal/iammiddleware/assume_role.go
[versity-policy]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/iamapi/internal/iamutil/assumerole.go
[versity-tests]: https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/tests/README.md
[silo-ledger]: https://silo.pgsty.com/about/security-advisories/
[vault-example]: https://github.com/Kodiqa-Solutions/VaultS3/security/advisories/GHSA-86mj-x8hp-88hv
[proxy-example]: https://github.com/gaul/s3proxy/security/advisories/GHSA-966x-qw22-5rv3
[versity-example]: https://github.com/versity/versitygw/security/advisories/GHSA-95v6-hw2v-cpjg

[vault-role]: https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/internal/iam/assume_role.go
