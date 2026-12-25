# Candidate screening

Desk review dated **2026-12-25**. No candidate binary/image was acquired, built,
unpacked or run. Links to release assets establish publication only, not native
execution, signatures verified, conformance, security qualification or durability.
Unknowns are **not found**; runtime assertions are **not verified**.

## Scope and reproducibility

All ten candidates in [PLAN section 2](PLAN.md#2-candidates-and-screening) are
covered, plus maintained candidates discovered through the public S3 survey:
CubeFS, JuiceFS's gateway, Silo, VaultS3, MaxIOFS and S3Proxy. This is a bounded
survey, not proof of an exhaustive worldwide list. Initial discovery used
[the Garage comparison](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/s3-compatibility.md)
and the projects' own release/README references; decisions below use primary
sources, not third-party performance or security claims.

The release pin is the latest **published non-prerelease** returned by the
upstream release service at review time, not the lexically highest tag or a
moving `latest` URL. Exceptions and newer previews are stated. For example
CloudServer 9.6.12 was published after 9.7.2. Release date means publication,
not commit author date; Swift uses its annotated tag date. Ozone's GitHub
publication is 2026-10-30; its [ASF announcement](https://ozone.apache.org/release-notes/2.2.2/)
uses 2026-10-29. No candidate lock
or runtime admission is created in this phase.

Cadence window: **2025-06-25 through 2026-12-25 UTC**, inclusive. GitHub release
counts include prereleases unless separately broken out, exclude drafts and
use `published_at` (not tag creation dates). Pages were followed through the
window, including repositories with more than 100 releases. Counts are a dated
snapshot, not a maintenance score. Garage uses its authoritative Forgejo feed;
Ceph and Swift publish through their own release registers.

Advisory counts below are **published, non-withdrawn GitHub repository
advisories visible on 2026-12-25, all time**, with GitHub's severity labels.
They are not counts of exploitable defects in the pinned release, nor a CVE
or dependency-database census. Zero means no records in that feed, not no
vulnerabilities. Other publication channels are identified separately. Private
records are excluded. Public time-to-fix means report receipt to a shipped fix;
a GitHub advisory creation/publication timestamp does not establish report
receipt. Where a public timeline was not found, no elapsed time is invented.

## Knock-outs (unchanged)

The following are copied from PLAN section 2; the "needs a gap fill" exception
in K3 is retained even where no STS is currently offered:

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

A published source package/JAR is not proof of a native ARM deployment. Missing
prebuilt assets alone is not a proven K4 failure when a native source build may
exist. Such cases remain pending, not silently passed or dropped. K5 cannot be
closed for any candidate because [the retained integration logs measure only a TLS-probe subset, not
the exact complete client operation/header set](S3-OPERATIONS.md).

## Release pins

| Candidate | Release tag | Publication date UTC | Resolved source commit | Release evidence |
| --- | --- | --- | --- | --- |
| SeaweedFS | 4.59 | 2026-12-21 | `60e76eee9075655a9020b59f1251431b2241f40a` | [release](https://github.com/seaweedfs/seaweedfs/releases/tag/4.59) |
| RustFS | 1.1.0 | 2026-12-18 | `6fcef9a75995e4e97ac5c65b07c06ab853b0b8af` | [release](https://github.com/rustfs/rustfs/releases/tag/1.1.0) |
| Garage | v2.6.0 | 2026-11-24 | `9a4a1a2bdb0641f859f4458ff1e19f00a378e25c` | [release](https://git.deuxfleurs.fr/Deuxfleurs/garage/releases/tag/v2.6.0) |
| MinIO community | RELEASE.2025-10-15T17-29-55Z | 2025-10-16 | `9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a` | [release](https://github.com/minio/minio/releases/tag/RELEASE.2025-10-15T17-29-55Z) |
| Ceph RGW | v21.2.2 | 2026-12-21 | `8d786039e2c281d4fabce0ca5097a5873a169fc7` | [release](https://docs.ceph.com/en/umbrella/releases/umbrella/) |
| Apache Ozone S3 gateway | ozone-2.2.2 | 2026-10-30 | `01e1be11f064b770dec1c0452f3e669e1125563f` | [release](https://github.com/apache/ozone/releases/tag/ozone-2.2.2) |
| Zenko CloudServer | 9.6.12 | 2026-12-23 | `1806230fa43161e21f2c8770dd1b03a508721c2f` | [release](https://github.com/scality/cloudserver/releases/tag/9.6.12) |
| Versity Gateway | v1.12.0 | 2026-12-07 | `830eaa9e09dc69ac2c9305d27bc1682d264f83c9` | [release](https://github.com/versity/versitygw/releases/tag/v1.12.0) |
| OpenStack Swift s3api | 2.38.3 | 2026-10-21 (tag) | `a1bdaeba21bdcf64e11c7f93a025f24b33f4890c` | [release](https://releases.openstack.org/hibiscus/#swift) |
| CubeFS objectnode | v3.6.0 | 2026-08-12 | `f6a14a59e59960345fc7da9061ec546d39f8ee81` | [release](https://github.com/cubefs/cubefs/releases/tag/v3.6.0) |
| JuiceFS S3 gateway | v1.4.2 | 2026-10-22 | `46af7afa9f819b8c9ddafd475fb828d22fe9dd17` | [release](https://github.com/juicedata/juicefs/releases/tag/v1.4.2) |
| Silo (pgsty/minio) | RELEASE.2026-12-16T00-00-00Z | 2026-12-15 | `863e1f307ed264f79dbb4a54f49e31d99c9c9e2e` | [release](https://github.com/pgsty/minio/releases/tag/RELEASE.2026-12-16T00-00-00Z) |
| VaultS3 | v5.0.23 | 2026-12-21 | `06b14cb06e71961ad596f33c341e5041a1481a06` | [release](https://github.com/kodiqa-solutions/VaultS3/releases/tag/v5.0.23) |
| MaxIOFS | v1.12.0 | 2026-12-11 | `936da81c28dd08592025b320718f07ef983afd10` | [release](https://github.com/MaxIOFS/MaxIOFS/releases/tag/v1.12.0) |
| S3Proxy | s3proxy-4.3.0 | 2026-11-28 | `e3add035382e6d61909467e338f5ed97082e8056` | [release](https://github.com/gaul/s3proxy/releases/tag/s3proxy-4.3.0) |
| MinIO AIStor | RELEASE.2026-09-19T17-05-25Z (latest stable API) | 2026-09-19 | Closed source: commit not found; amd64 SHA-256 `bc7c22c306f18af89726c44200f4f0bb35c93cab6a67ce5cb8ba76b322f18aca`; arm64 `e2c132738afa72f2c2b368d783c81460ad8f79aa00b190162d7a3c6c12e99766` | [release API](https://dl.min.io/api/releases/aistor/latest) |

Garage's newer preview is `v3.0.0-beta1`, published 2026-11-25, commit
`0ed12c39962dd0d8481f5d9152663631cc20f4bb`; [release](https://git.deuxfleurs.fr/Deuxfleurs/garage/releases/tag/v3.0.0-beta1).
It does not replace the stable pin. AIStor's public [release viewer](https://dl.minio.io/releases)
also lists newer edge `11.0.13-edge` (2026-12-17); its source commit/digest was
not found in the reviewed metadata. The stable API and edge viewer are separate
channels, not evidence that September is the newest edge build. Stable AIStor
digests above are upstream checksum metadata
([amd64](https://dl.min.io/aistor/minio/release/linux-amd64/archive/minio.RELEASE.2026-09-19T17-05-25Z.sha256sum),
[arm64](https://dl.min.io/aistor/minio/release/linux-arm64/archive/minio.RELEASE.2026-09-19T17-05-25Z.sha256sum));
no binaries were fetched or independently hashed.

## Cadence, governance and security record

C/H/M/L = Critical/High/Medium/Low. Counts are repository-wide, including sibling
components where upstream uses a shared repository (notably SeaweedFS).
Policy links and governance evidence are pinned below or in the candidate
sections. Counts alone cannot establish active maintainer headcount, bus factor,
response speed or severity comparability across projects.

| Candidate | Releases in window | Governance / maintainer evidence | Published GHSA feed: C/H/M/L | Public report-to-fix time |
| --- | --- | --- | --- | --- |
| SeaweedFS | [70 total, 66 non-prerelease; 56 core 4.x releases](https://api.github.com/repos/seaweedfs/seaweedfs/releases?per_page=100) | Contributor project with chrislusf publication namespace; [project README](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/README.md) | [58: 19/24/15/0](https://api.github.com/repos/seaweedfs/seaweedfs/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| RustFS | [131 total, 9 non-prerelease](https://api.github.com/repos/rustfs/rustfs/releases?per_page=100) | RustFS organization; [project README](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/README.md) | [53: 4/20/25/4](https://api.github.com/repos/rustfs/rustfs/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| Garage | [10 Forgejo publications, including 3.0 beta; 9 stable](https://git.deuxfleurs.fr/api/v1/repos/Deuxfleurs/garage/releases?limit=100) | Deuxfleurs/core team; [Alex Auvolat package authorship](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/src/garage/Cargo.toml) | [0: 0/0/0/0](https://api.github.com/repos/deuxfleurs-org/garage/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| MinIO community | [4](https://api.github.com/repos/minio/minio/releases?per_page=100) | MinIO, Inc.; [repository archived](https://api.github.com/repos/minio/minio) | [27: 4/14/9/0](https://api.github.com/repos/minio/minio/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| Ceph RGW | [17 stable-line publications across Umbrella/Tentacle/Squid/Reef](https://github.com/ceph/ceph/blob/95c0b26c378635df3fa308071382a73335e4fd2c/doc/releases/releases.yml) | Ceph Foundation/community; [governance](https://ceph.io/en/foundation/) | [10: 0/8/2/0](https://api.github.com/repos/ceph/ceph/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| Apache Ozone S3 gateway | [6](https://api.github.com/repos/apache/ozone/releases?per_page=100) | Apache Software Foundation PMC; [project README](https://github.com/apache/ozone/blob/01e1be11f064b770dec1c0452f3e669e1125563f/README.md) | [0: 0/0/0/0](https://api.github.com/repos/apache/ozone/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| Zenko CloudServer | [234 total, 233 non-prerelease](https://api.github.com/repos/scality/cloudserver/releases?per_page=100) | Scality vendor-led; [package author](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/package.json) | [0: 0/0/0/0](https://api.github.com/repos/scality/cloudserver/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| Versity Gateway | [20](https://api.github.com/repos/versity/versitygw/releases?per_page=100) | Versity Software vendor-led; [project README](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/README.md) | [13: 1/3/7/2](https://api.github.com/repos/versity/versitygw/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| OpenStack Swift s3api | [19 signed release tags: 5 epoxy backports, 5 flamingo, 5 gazpacho, 4 hibiscus](https://github.com/openstack/releases/tree/1110f86dc91b0012b07cf6a5ba05a9370bb8ace4/deliverables) | OpenStack Swift team; [release register](https://releases.openstack.org/hibiscus/#swift) | [0: 0/0/0/0](https://api.github.com/repos/openstack/swift/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| CubeFS objectnode | [3](https://api.github.com/repos/cubefs/cubefs/releases?per_page=100) | CNCF project/community; [project README](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/README.md) | [5: 0/0/5/0](https://api.github.com/repos/cubefs/cubefs/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| JuiceFS S3 gateway | [13](https://api.github.com/repos/juicedata/juicefs/releases?per_page=100) | Juicedata/community; [project README](https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/README.md) | [0: 0/0/0/0](https://api.github.com/repos/juicedata/juicefs/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| Silo (pgsty/minio) | [17](https://api.github.com/repos/pgsty/minio/releases?per_page=100) | Pigsty community fork, inherited MinIO code; [fork README](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/README.md) | [0: 0/0/0/0](https://api.github.com/repos/pgsty/minio/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| VaultS3 | [134](https://api.github.com/repos/kodiqa-solutions/VaultS3/releases?per_page=100) | README explicitly identifies one-person project; [maintainer boundary](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/README.md) | [16: 1/9/6/0](https://api.github.com/repos/kodiqa-solutions/VaultS3/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| MaxIOFS | [38](https://api.github.com/repos/MaxIOFS/MaxIOFS/releases?per_page=100) | Author-led MaxIOFS project; [project README](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/README.md) | [0: 0/0/0/0](https://api.github.com/repos/MaxIOFS/MaxIOFS/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| S3Proxy | [12](https://api.github.com/repos/gaul/s3proxy/releases?per_page=100) | Andrew Gaul/contributors; [maintainer contact](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/SECURITY.md) | [3: 0/2/1/0](https://api.github.com/repos/gaul/s3proxy/security-advisories?state=published&per_page=100) | Not found in reviewed public records |
| MinIO AIStor | Exact 18-month count not found; viewer lists 59 releases/24 edge in its current UI, not a date-window count | MinIO, Inc., proprietary product | Separate product-wide severity census not found; community MinIO GHSA entries also name AIStor fixes | Not found |

No active-maintainer headcount or issue-response median was established for
any candidate. These project-health fields remain not found, not inferred from
stars or commit counts. AIStor feed evidence: [release viewer](https://dl.minio.io/releases).

Public advisory handling examples (not new findings):

- SeaweedFS repository, affected package `seaweed-block` (CSI node plugin, not SeaweedFS core): [GHSA-2rjc-x65p-524x](https://github.com/seaweedfs/seaweedfs/security/advisories/GHSA-2rjc-x65p-524x), medium, published 2026-12-16; upstream patched-version field: `1.1.4`. Report-receipt timeline not found.
- RustFS: [GHSA-5w3q-7xwp-p66h](https://github.com/rustfs/rustfs/security/advisories/GHSA-5w3q-7xwp-p66h), high, published 2026-12-21; upstream patched-version field: `1.1.0-preview.1`. Report-receipt timeline not found.
- Versity Gateway: [GHSA-95v6-hw2v-cpjg](https://github.com/versity/versitygw/security/advisories/GHSA-95v6-hw2v-cpjg), medium, published 2026-12-08; upstream patched-version field: `1.12.0`. Report-receipt timeline not found.
- VaultS3: [GHSA-86mj-x8hp-88hv](https://github.com/Kodiqa-Solutions/VaultS3/security/advisories/GHSA-86mj-x8hp-88hv), medium, published 2026-12-21; upstream patched-version field: `5.0.23`. Report-receipt timeline not found.
- CubeFS: [GHSA-qc6v-g3xw-grmx](https://github.com/cubefs/cubefs/security/advisories/GHSA-qc6v-g3xw-grmx), medium, published 2024-01-03; upstream patched-version field: `3.3.1`. Report-receipt timeline not found.
- Ceph: [GHSA-rmjq-ffrm-j6vj](https://github.com/ceph/ceph/security/advisories/GHSA-rmjq-ffrm-j6vj), high, published 2026-08-19; upstream patched-version field: `20.2.4, 19.2.6`. Report-receipt timeline not found.
- MinIO: [GHSA-xh8f-g2qw-gcm7](https://github.com/minio/minio/security/advisories/GHSA-xh8f-g2qw-gcm7), medium, published 2026-04-25; upstream patched-version field: `>= RELEASE.2026-04-14T21-32-45Z`. Report-receipt timeline not found.
- S3Proxy: [GHSA-966x-qw22-5rv3](https://github.com/gaul/s3proxy/security/advisories/GHSA-966x-qw22-5rv3), high, published 2026-09-10; upstream patched-version field: `patched version not specified`. Report-receipt timeline not found.

Other channels must not be hidden by an empty GitHub feed:

- Swift: the [OSSA index](https://security.openstack.org/ossalist.html) lists
  five Swift advisories in 2026 (014, 024, 030, 031, 041), with six CVE entries
  because 030 covers two. This is a dated 2026 subset, not an all-time count;
  a uniform severity breakdown and report-to-fix timeline were not found.
  [OSSA-2026-030](https://security.openstack.org/ossa/OSSA-2026-030.html) names
  S3 authorization fixes; [OSSA-2026-041](https://security.openstack.org/ossa/OSSA-2026-041.html)
  names fixed 2.38.2. No exploit material is reproduced here.
- Ozone: the [2.1.1 release notes](https://ozone.apache.org/release-notes/2.1.1/)
  discuss security/dependency updates and STS/Ranger authorization changes.
  A project-wide advisory count/severity/timeline census was not found;
  GitHub zero is not that census. [ASF reporting policy](https://www.apache.org/security/)
  applies to Apache projects.
- Garage's GitHub repository is a mirror. Its zero GHSA count is not an
  authoritative absence statement for the Forgejo project. Its pinned
  SECURITY.md names private email reporting and a response within a few weeks.
- CloudServer's pinned tree has no SECURITY.md found in this review. Scality's
  separate Vault/Arsenal and dependency advisories were not exhaustively counted.
- JuiceFS, Silo and MaxIOFS have no published repository GHSA entries found;
  inherited MinIO vulnerabilities and non-GitHub channels need separate triage.

## Candidate profiles

The library capability notes below are possibilities for phase 3 configuration,
not negotiated TLS evidence. A `go` directive is a source minimum, not proof of
the compiler used for an uploaded binary. Go crypto/tls in the cited 1.26/1.27
families supports TLS 1.3 and X25519MLKEM768; [Go 1.26 release notes](https://go.dev/doc/go1.26#crypto/tls)
also describe additional hybrid groups. [Go 1.24](https://go.dev/doc/go1.24#crypto/tls)
introduced X25519MLKEM768, also available in the [1.25 family](https://go.dev/doc/go1.25).
Restricting TLS 1.2 and choosing group
preferences still requires configuration and handshake measurements. OpenSSL
[3.5 TLS groups](https://docs.openssl.org/3.5/man3/SSL_CTX_set1_curves/) include
ML-KEM hybrids, but an unspecified OpenSSL dependency is not proof that a
candidate links 3.5. Rustls support similarly depends on version and provider.

### SeaweedFS

- **License/language:** Apache-2.0; Go with optional Rust volume-server subtree.
  [LICENSE](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/LICENSE), [go.mod](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/go.mod), [README.md](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/README.md).
- **Artifacts:** release lists `linux_amd64.tar.gz`, `linux_arm64.tar.gz`,
  corresponding `.md5` files and variants. MD5 is a checksum, not publisher
  identity. Detached binary signatures not found in the release asset list.
  [4.59 assets](https://github.com/seaweedfs/seaweedfs/releases/tag/4.59).
- **STS/policies:** 4.57 baseline docs document AssumeRole, role AND inline
  session-policy intersection, 900–43200 s with configured/role caps; bucket
  and IAM policies exist. Those qualified results are not transferred to 4.59;
  requalification is required. [Pinned baseline STS source](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/STS.md),
  [weed/iam/sts/token_utils.go](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/weed/iam/sts/token_utils.go).
- **SigV4/streaming:** source has V4 authentication; baseline signature suite
  covers signed payload and chunk variants. Full 4.59 verification not found.
  [weed/s3api/auth_signature_v4.go](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/weed/s3api/auth_signature_v4.go);
  [baseline suite](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/tests/signature-coverage.sh).
- **TLS/internal identity:** source requires Go 1.27.4; release workflows select
  `go.mod`. TLS 1.3/PQ are library-capable; default minimum and negotiated groups
  at 4.59 not verified. Internal gRPC mTLS exists; baseline per-target/hostname
  limitations are documented, not newly asserted flaws in 4.59.
  [go.mod](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/go.mod); [.github/workflows/binaries_release0.yml](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/.github/workflows/binaries_release0.yml);
  [baseline transport limits](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/TLS.md).
- **Durability/HA:** replication and erasure-coded volumes; masters use Raft,
  filers need an explicitly chosen metadata backend/HA arrangement. Baseline
  retained-volume/process-loss tests do not prove physical-host loss.
  [README.md](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/README.md);
  [baseline storage boundary](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/STORAGE.md).
- **Security policy:** [SECURITY.md](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/SECURITY.md): latest-release
  fixes, private reporting, trusted internal cluster boundary.

### RustFS

- **License/language:** Apache-2.0, Rust. [LICENSE](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/LICENSE), [Cargo.toml](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/Cargo.toml).
- **Artifacts:** Linux x86_64/aarch64 GNU and musl versioned ZIPs, DEB/RPM;
  SHA256SUMS, SHA512SUMS, provenance JSON, SBOM and release manifest listed.
  Detached signatures for those ZIPs not found in the asset list. Metadata is
  not verified provenance. [1.1.0 assets](https://github.com/rustfs/rustfs/releases/tag/1.1.0).
- **STS/policies:** AssumeRole and inline session policy documented; handler
  bounds are 900–43200 s (clamped, default 3600). Legacy STS query compatibility
  route exists. Role/session intersection and IAM/bucket policy conformance
  still require testing. [rustfs/src/admin/handlers/sts.rs](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/rustfs/src/admin/handlers/sts.rs), [rustfs/src/server/legacy_compat/sts_query_api_compat.rs](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/rustfs/src/server/legacy_compat/sts_query_api_compat.rs), [crates/iam/README.md](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/crates/iam/README.md).
- **SigV4/streaming:** signer source implements V4; streaming verification on
  this release is not verified by this desk review. [crates/signer/src/request_signature_v4.rs](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/crates/signer/src/request_signature_v4.rs).
- **TLS/internal identity:** workspace rustls 0.23.49, aws-lc-rs 1.20.0; runtime
  chooses aws-lc provider except FIPS selection. The pinned
  [rustls aws-lc provider](https://github.com/rustls/rustls/blob/b2228364e2f5165f81be82d9d1e8f871a22cf190/rustls/src/crypto/aws_lc_rs/mod.rs)
  supports TLS 1.3 and puts X25519MLKEM768 in its default group list. Actual
  release build features and negotiated group remain unverified. Internal
  TLS fixture exists; production mTLS/SAN/per-target policy completeness not
  found in inspected documentation. [Cargo.toml](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/Cargo.toml), [crates/tls-runtime/src/provider.rs](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/crates/tls-runtime/src/provider.rs), [crates/tls-runtime/Cargo.toml](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/crates/tls-runtime/Cargo.toml).
- **Durability/HA:** distributed erasure-coded storage and healing advertised;
  independent multi-node crash/quorum/repair evidence not found in this review.
  [README.md](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/README.md).
- **Security policy:** latest supported release only, private GitHub/email
  reporting, stated 48-hour acknowledgement. [SECURITY.md](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/SECURITY.md).

### Garage

- **License/language:** Rust; upstream package declares legacy SPDX `AGPL-3.0`
  (canonical version-only spelling `AGPL-3.0-only`); no separate commercial
  edition reviewed. Flag managed-service obligations for O3, do not drop.
  [src/garage/Cargo.toml](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/src/garage/Cargo.toml), [LICENSE](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/LICENSE).
- **Artifacts:** versioned Linux amd64/arm64 musl binaries appear in
  [upstream release index](https://garagehq.deuxfleurs.fr/_releases.html), under
  `/_releases/v2.6.0/`. Checksum files/detached binary signatures not found in
  that index; verification remains source tag/commit plus transport until
  phase 2 admission investigates further.
- **STS/policies:** AssumeRole/session policies not found; min/max lifetime not
  applicable to a feature not found. The compatibility page explicitly uses
  per-key/per-bucket permissions rather than bucket/IAM policies. Catalog-driven
  prefix isolation requires a gap fill. [doc/book/reference-manual/s3-compatibility.md](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/s3-compatibility.md).
- **SigV4/streaming:** V4 and path/virtual host support documented; exact
  streaming-signature variant qualification not found in that matrix.
  [doc/book/reference-manual/s3-compatibility.md](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/s3-compatibility.md).
- **TLS/internal identity:** S3 endpoint explicitly has no TLS and needs a
  reverse proxy. Workspace rustls 0.23 uses ring, not aws-lc; that client
  dependency does not add TLS/PQ to the S3 listener. Internal RPC uses shared
  network-secret authentication; certificate mTLS not found in configuration.
  [doc/book/reference-manual/configuration.md](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/configuration.md), [Cargo.toml](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/Cargo.toml).
- **Durability/HA:** replicated metadata and data with configurable replication
  factor/quorum and zones; no erasure coding found. Actual failure behavior
  remains unverified. [doc/book/design/internals.md](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/design/internals.md),
  [doc/book/reference-manual/configuration.md](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/reference-manual/configuration.md).
- **Security policy:** private email to core team, response within a few weeks.
  [SECURITY.md](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/SECURITY.md).

### MinIO community

- **License/language:** Go; AGPL-3.0-or-later in source-file grants (more precise
  than the repository API's legacy `AGPL-3.0` label).
  [cmd/sts-handlers.go](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/cmd/sts-handlers.go), [go.mod](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/go.mod), [LICENSE](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/LICENSE).
- **Artifacts:** latest community release has no attached official binaries or
  images in its GitHub asset list. Checksums/signatures/native dual-architecture
  assets at this pin not found. Source-native compilation is a separate claim.
  [release](https://github.com/minio/minio/releases/tag/RELEASE.2025-10-15T17-29-55Z).
- **STS/policies:** AssumeRole/inline policy path exists; duration/policy
  semantics are not requalified at this archived pin. Exact release-specific
  min/max in the inspected handler not found. Bucket/IAM policy support is
  described in the project. [cmd/sts-handlers.go](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/cmd/sts-handlers.go), [README.md](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/README.md).
- **SigV4/TLS:** V4 and streaming support historically provided; pinned streaming
  verification and shipped Go compiler/PQ profile not found in this review.
  Source declares Go 1.24.0/toolchain 1.24.8, whose TLS library includes
  X25519MLKEM768 support. Shipped build/configuration remains unverified. Internal TLS/mTLS guarantees at this pin not verified.
  [go.mod](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/go.mod), [README.md](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/README.md).
- **Durability/HA:** distributed erasure-coded architecture documented; no new
  runtime evidence. [README.md](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/README.md).
- **Maintenance/security:** repository API reports archived; current landing
  page says no longer maintained. Public advisories naming 2026 AIStor fixes do
  not revive this community release. [repository](https://github.com/minio/minio),
  [metadata](https://api.github.com/repos/minio/minio);
  [SECURITY.md](https://github.com/minio/minio/blob/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a/SECURITY.md).

### Ceph RGW

- **License/language:** C++; default source grant is
  `LGPL-2.1-only OR LGPL-3.0-only`; bundled files have additional licenses and
  docs CC-BY-SA-3.0. This is not one SPDX identifier for every package file.
  [COPYING](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/COPYING).
- **Artifacts:** native signed RPM repositories exist for x86_64/aarch64 at
  [21.2.2 EL9 index](https://download.ceph.com/rpm-21.2.2/el9/); release keys and
  package signature procedure in [doc/install/get-packages.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/install/get-packages.rst).
  Exact dependency closure, checksums and native runtime admission not verified.
- **STS/policies:** AssumeRole and WebIdentity, inline policy AND role
  permissions explicitly documented; minimum 900 s in source, maximum governed
  by role/configuration. Exact deployed maximum not found; do not assume a
  single fixed 12-hour value. Bucket and IAM policy subsets documented.
  [doc/radosgw/STS.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/STS.rst), [src/rgw/rgw_sts.h](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/src/rgw/rgw_sts.h), [src/rgw/rgw_sts.cc](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/src/rgw/rgw_sts.cc), [doc/radosgw/bucketpolicy.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/bucketpolicy.rst).
- **SigV4/streaming:** RGW implements V4 and its API subset; exact signed
  streaming/trailer variants at this release not verified by this review.
  [doc/radosgw/s3/authentication.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/s3/authentication.rst).
- **TLS/internal identity:** Beast HTTPS uses OpenSSL. TLS 1.3 possible with
  suitable linked library; exact shipped OpenSSL/PQ groups not found. Ceph's
  internal msgr2 secure mode/cephx is not certificate mTLS; internal transport
  requirement needs a deliberate mapping. [doc/radosgw/frontends.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/frontends.rst), [doc/rados/configuration/msgr2.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/rados/configuration/msgr2.rst).
- **Durability/HA:** replicated or EC RADOS pools, CRUSH failure domains, monitor
  quorum, multiple RGWs; multisite is distinct from local-cluster HA.
  [doc/rados/operations/erasure-code.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/rados/operations/erasure-code.rst), [doc/radosgw/multisite.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/multisite.rst).
- **Security policy:** coordinated reporting/public announcements documented in
  [doc/security/index.rst](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/security/index.rst); GHSA count is not Ceph's entire
  historical vulnerability record.

### Apache Ozone S3 gateway

- **License/language:** Apache-2.0, Java.
  [LICENSE.txt](https://github.com/apache/ozone/blob/01e1be11f064b770dec1c0452f3e669e1125563f/LICENSE.txt), [pom.xml](https://github.com/apache/ozone/blob/01e1be11f064b770dec1c0452f3e669e1125563f/pom.xml).
- **Artifacts:** Apache publishes versioned binary/source tarballs with SHA512
  and PGP signatures. A separate native Linux arm64 binary distribution and
  full JNI dependency coverage were not found; a Java tarball alone does not
  close K4. [2.2.2 release](https://ozone.apache.org/release-notes/2.2.2/),
  [verification instructions](https://ozone.apache.org/download/).
- **STS/policies:** pinned design has status `implementing`, describes
  AssumeRole, optional session policy intersected with a Ranger role and
  separate STS port. It is credible upstream work, not evidence of complete
  release behavior. Exact minimum/maximum lifetime and AWS bucket-policy/IAM
  API completeness not found. Native ACL/Ranger authorization is not an
  automatic Lakekeeper-compatible replacement.
  [hadoop-hdds/docs/content/design/ozone-sts.md](https://github.com/apache/ozone/blob/01e1be11f064b770dec1c0452f3e669e1125563f/hadoop-hdds/docs/content/design/ozone-sts.md).
- **SigV4/streaming:** S3 gateway and signature authentication documented;
  release-specific streaming-signature variant qualification not found.
  [README.md](https://github.com/apache/ozone/blob/01e1be11f064b770dec1c0452f3e669e1125563f/README.md).
- **TLS/internal identity:** Java/Netty/Hadoop security stack; pinned release
  notes upgrade Netty. Exact JDK/provider/OpenSSL linkage and TLS 1.3/PQ profile
  not found; certificates/internal secure RPC exist but verified per-target
  mTLS semantics were not established. [pom.xml](https://github.com/apache/ozone/blob/01e1be11f064b770dec1c0452f3e669e1125563f/pom.xml),
  [2.2.2 changes](https://ozone.apache.org/release-notes/2.2.2/).
- **Durability/HA:** replicated/erasure-coded data with OM/SCM HA and Ratis;
  independent failure/repair evidence not found in this phase.
  [README.md](https://github.com/apache/ozone/blob/01e1be11f064b770dec1c0452f3e669e1125563f/README.md).
- **Security policy:** ASF private reporting; project-wide public advisory
  inventory and response-time evidence not found. [ASF security](https://www.apache.org/security/).

### Zenko CloudServer

- **License/language:** Apache-2.0; JavaScript/Node.js, current package requires
  Node >=24. [LICENSE](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/LICENSE), [package.json](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/package.json).
- **Artifacts:** GitHub release has no attached binaries. Official source/npm
  package with native dependencies; exact dual-architecture image manifest,
  checksums/signatures not found. K4 stays pending.
  [9.6.12 release](https://github.com/scality/cloudserver/releases/tag/9.6.12); [package.json](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/package.json).
- **STS/policies:** package depends on Scality Vault client and AWS IAM/STS
  clients; a dependency on an STS client is not an STS server. Standalone
  AssumeRole/session intersection, min/max duration and OSS Vault deployment
  terms not found. Bucket-policy implementation exists in the source tree;
  complete standalone IAM boundary not verified.
  [package.json](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/package.json), [README.md](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/README.md).
- **SigV4/streaming:** source/project implements S3 protocol; exact signed
  streaming/trailer variant semantics not verified. Native HTTPS inherits the
  selected Node/OpenSSL build; exact OpenSSL/PQ support/default TLS floor and
  internal component mTLS not found. [package.json](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/package.json).
- **Durability/HA:** front-end can use file/in-memory or external backends;
  standalone backend is not evidence of RING/Zenko multi-node durability.
  Replication/EC and metadata HA depend on deployment components not pinned here.
  [README.md](https://github.com/scality/cloudserver/blob/1806230fa43161e21f2c8770dd1b03a508721c2f/README.md).
- **Security policy:** project-local SECURITY.md not found; published repository
  GHSA feed empty. Vendor/dependency advisory census not completed.

### Versity Gateway

- **License/language:** Apache-2.0, Go.
  [LICENSE](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/LICENSE), [go.mod](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/go.mod).
- **Artifacts:** versioned Linux x86_64/arm64 archives, DEB/RPM and
  `checksums.txt`. Detached archive signatures not found in release asset list.
  [v1.12.0](https://github.com/versity/versitygw/releases/tag/v1.12.0).
- **STS/policies:** IAM service now has AssumeRole, session-policy-bearing
  sessions and policy evaluator; this is more than the plan's unverified “STS
  scope”. Intersection and catalog interoperability need tests. Exact handler
  min/max lifetime not found in inspected files.
  [iamapi/internal/iammiddleware/assume_role.go](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/iamapi/internal/iammiddleware/assume_role.go), [iamapi/internal/iamutil/assumerole.go](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/iamapi/internal/iamutil/assumerole.go), [iamapi/types/sts.go](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/iamapi/types/sts.go).
- **SigV4/streaming:** S3 gateway supports signed S3 requests; exact streaming
  variant qualification not found. Source requires Go 1.26.0; release workflow
  uses moving `stable` compiler, so exact shipped Go version/PQ config not found.
  [go.mod](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/go.mod), [.github/workflows/goreleaser.yml](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/.github/workflows/goreleaser.yml).
- **TLS/internal identity:** Go TLS library can provide TLS 1.3/hybrid KEX;
  listener minimum and full gateway↔IAM/backend mTLS/SAN policy not verified.
  Certificate-generation script is not proof of mandatory mTLS.
  [genmtlscerts.sh](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/genmtlscerts.sh).
- **Durability/HA:** stateless gateway instances share a backend and can sit
  behind a load balancer; replication/EC/metadata HA belong to POSIX/ScoutFS,
  S3 or other selected backend. It is an option-C front gateway, not an
  independently qualified storage engine. [README.md](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/README.md).
- **Security policy:** [.github/SECURITY.md](https://github.com/versity/versitygw/blob/830eaa9e09dc69ac2c9305d27bc1682d264f83c9/.github/SECURITY.md); public
  advisories identify versioned fixes, but report-receipt timing not found.

### OpenStack Swift s3api

- **License/language:** Apache-2.0, Python. [LICENSE](https://github.com/openstack/swift/blob/a1bdaeba21bdcf64e11c7f93a025f24b33f4890c/LICENSE).
- **Artifacts:** source distribution/annotated signed tag, release automation
  PGP signatures. Official native dual-architecture deployment image/package
  manifest for 2.38.3 not found; source/Python portability is not K4 evidence.
  [release record](https://releases.openstack.org/hibiscus/#swift),
  [release signing policy](https://security.openstack.org/).
- **STS/policies:** S3 middleware with Keystone/S3 credentials and ACL mapping;
  AssumeRole/session-policy server and lifetime range not found. AWS bucket/IAM
  policy APIs not established by its compatibility table. Prefix-scoped catalog
  vending needs a gap fill. [doc/source/s3_compat.rst](https://github.com/openstack/swift/blob/a1bdaeba21bdcf64e11c7f93a025f24b33f4890c/doc/source/s3_compat.rst).
- **SigV4/streaming:** s3api compatibility and aws-chunked support have public
  fix history. Exact signed-streaming/trailer behavior at 2.38.3 not verified.
  [doc/source/s3_compat.rst](https://github.com/openstack/swift/blob/a1bdaeba21bdcf64e11c7f93a025f24b33f4890c/doc/source/s3_compat.rst);
  [OSSA-2026-014](https://security.openstack.org/ossa/OSSA-2026-014.html).
- **TLS/internal identity:** Python ssl/OpenSSL or proxy termination depending
  on deployment. Linked OpenSSL version/TLS 1.3 default/PQ ability and mandatory
  internal mTLS not found; do not infer these from the Python version.
  [etc/proxy-server.conf-sample](https://github.com/openstack/swift/blob/a1bdaeba21bdcf64e11c7f93a025f24b33f4890c/etc/proxy-server.conf-sample).
- **Durability/HA:** ring-based replicated or erasure-coded storage with proxy
  scale-out, replicated account/container metadata and repair daemons. Actual
  consistency/failure-domain behavior needs phase 4 evidence.
  [README.rst](https://github.com/openstack/swift/blob/a1bdaeba21bdcf64e11c7f93a025f24b33f4890c/README.rst).
- **Security policy:** OpenStack VMT coordinated process and OSSA record;
  GitHub mirror advisory feed is not authoritative.
  [VMT](https://security.openstack.org/vmt.html).

### CubeFS objectnode

- **License/language:** Apache-2.0, Go.
  [LICENSE](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/LICENSE), [go.mod](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/go.mod), [README.md](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/README.md).
- **Artifacts:** v3.6.0 lists amd64 Linux tarball, SHA256 and `.asc`; arm64
  artifact at that release not found. Native arm64 source build/complete
  dependency support remains a K4 evidence gap, not a proven impossibility.
  [assets](https://github.com/cubefs/cubefs/releases/tag/v3.6.0).
- **STS/policies:** objectnode implements GetFederationToken, accepts a policy;
  900–129600 s accepted range with out-of-range fallback to 43200 in inspected
  handler. AssumeRole and role/session intersection not found. This needs an
  equivalent catalog adapter. Bucket-policy parser exists; complete IAM server
  scope not found. [objectnode/sts.go](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/objectnode/sts.go), [objectnode/sts_handler.go](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/objectnode/sts_handler.go).
- **SigV4/TLS:** S3 objectnode/authentication present; streaming-signature
  variants, shipped compiler, TLS 1.3/PQ configuration and internal certificate
  mTLS semantics not found in reviewed docs. Source declares Go 1.18, predating Go's
  hybrid KEX support; a later shipped compiler must be established. [go.mod](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/go.mod),
  [README.md](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/README.md).
- **Durability/HA:** distributed filesystem/object access, replicated metadata
  and storage classes including erasure coding; native failure testing still
  required. [README.md](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/README.md).
- **Security policy:** [SECURITY.md](https://github.com/cubefs/cubefs/blob/f6a14a59e59960345fc7da9061ec546d39f8ee81/SECURITY.md); medium published
  GHSA records are not an all-component/dependency census.

### JuiceFS S3 gateway

- **License/language:** Apache-2.0, Go.
  [LICENSE](https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/LICENSE), [go.mod](https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/go.mod).
- **Artifacts:** Linux amd64/arm64 versioned archives and checksums.txt;
  detached binary signatures not found in release assets.
  [v1.4.2](https://github.com/juicedata/juicefs/releases/tag/v1.4.2).
- **STS/policies:** gateway uses a MinIO-derived front end; AssumeRole and
  restrictive session-policy integration for this gateway not found. MinIO
  lineage is not evidence it exposes all MinIO IAM APIs. Min/max duration and
  complete bucket/IAM policy scope not found. [cmd/gateway.go](https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/cmd/gateway.go).
- **SigV4/TLS:** S3 gateway implementation exists; streaming variants and exact
  compiler/TLS minimum/PQ profile not verified. Go crypto/tls capability must
  be checked against shipped build metadata. Internal mTLS depends on selected
  metadata/object backends and was not found as a universal gateway guarantee.
  [cmd/gateway.go](https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/cmd/gateway.go), [go.mod](https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/go.mod).
- **Durability/HA:** gateway fronts JuiceFS metadata service plus a chosen
  object store; replication/EC/quorum are delegated to those backends, rather
  than a new independent object durability engine. [README.md](https://github.com/juicedata/juicefs/blob/46af7afa9f819b8c9ddafd475fb828d22fe9dd17/README.md).
- **Security policy:** project-local SECURITY.md not found in the pinned tree;
  zero GHSA feed records is not a security qualification.

### Silo (pgsty/minio)

- **License/language:** Go; inherited AGPL-3.0-or-later grants in source, with
  fork project licensing in LICENSE. Managed use flagged under O3.
  [cmd/sts-handlers.go](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/sts-handlers.go), [LICENSE](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/LICENSE), [go.mod](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/go.mod).
- **Artifacts:** Silo-named Linux amd64/arm64 archives, DEB/RPM/APK, checksum
  manifests and Sigstore bundles/provenance/SBOMs listed. Verification not run.
  [release](https://github.com/pgsty/minio/releases/tag/RELEASE.2026-12-16T00-00-00Z).
- **STS/policies:** fork retains MinIO AssumeRole/session-policy handler;
  exact role/session and bucket/IAM behavior requires independent conformance.
  Min/max lifetime at the fork pin not found in reviewed handler dependencies.
  [cmd/sts-handlers.go](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/cmd/sts-handlers.go).
- **SigV4/TLS:** inherited S3 API; streaming behavior at the fork pin not
  qualified. Source Go 1.27.5; README explicitly describes ML-KEM defaults and
  Go TLS compatibility knobs. TLS 1.3/PQ library capability is credible, but
  default floor and negotiated groups/internal mTLS identity not verified.
  [README.md](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/README.md), [go.mod](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/go.mod).
- **Durability/HA:** inherits distributed erasure-coded MinIO layout; independent
  fork upgrade, on-disk compatibility and node-loss evidence not found here.
  [README.md](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/README.md).
- **Security policy:** [SECURITY.md](https://github.com/pgsty/minio/blob/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e/SECURITY.md); empty fork GHSA feed
  does not resolve inherited MinIO advisory applicability or establish response
  capacity. Keep as a reserve pending that review.

### VaultS3

- **License/language:** Go; LICENSE contains AGPLv3 and repository API reports
  legacy SPDX AGPL-3.0. A project-specific only/or-later grant was not found;
  exact modern SPDX qualifier remains not found. Treat as AGPL pending O3,
  not a permissive-license alternative. [LICENSE](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/LICENSE),
  [repository license metadata](https://api.github.com/repos/Kodiqa-Solutions/VaultS3).
- **Artifacts:** Linux amd64/arm64 tarballs/packages, signed checksums.txt,
  SBOMs and Sigstore provenance listed. Publisher trust and signatures not
  verified. [v5.0.23](https://github.com/kodiqa-solutions/VaultS3/releases/tag/v5.0.23).
- **STS/policies:** AssumeRole role/trust/inline-policy structures plus scoped
  session API exist. Default duration 3600, default role cap 43200; minimum
  lifetime for AWS-shaped AssumeRole not established. REST-issued sessions are
  not automatically AWS SDK AssumeRole compatibility. Full intersection and
  bucket/IAM scope need tests.
  [internal/iam/assume_role.go](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/internal/iam/assume_role.go), [internal/api/sts.go](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/internal/api/sts.go).
- **SigV4/TLS:** README lists V4, multipart, checksums and conditionals;
  signed-streaming variants not verified. Go 1.26.0 directive, toolchain
  1.26.12; TLS 1.3/hybrid library capability, deployment floor/internal mTLS
  not found as a proven guarantee. [go.mod](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/go.mod),
  [README.md](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/README.md).
- **Durability/HA:** README documents Reed–Solomon coding, Raft metadata and
  replicated data; explicitly labels multi-node clustering beta. No independent
  durability evidence was produced here. [README.md](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/README.md).
- **Security policy:** [SECURITY.md](https://github.com/kodiqa-solutions/VaultS3/blob/06b14cb06e71961ad596f33c341e5041a1481a06/SECURITY.md); public
  versioned advisories, report-to-fix timeline not found.

### MaxIOFS

- **License/language:** MIT, Go. [LICENSE](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/LICENSE), [go.mod](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/go.mod).
- **Artifacts:** versioned Linux amd64/arm64 binaries and DEB/RPMs listed;
  separate checksum/signature assets not found. GitHub asset digest metadata
  is not a detached publisher signature. [v1.12.0](https://github.com/MaxIOFS/MaxIOFS/releases/tag/v1.12.0).
- **STS/policies:** AssumeRole, roles and session restrictions documented;
  source distinguishes role policy mode and restrictive sessions. Minimum 900,
  default 3600, default maximum 43200 with configurable cap. Bucket/IAM APIs
  exist; intersection behavior and Lakekeeper compatibility need conformance.
  [docs/s3/sts.md](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/docs/s3/sts.md), [internal/auth/sts.go](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/internal/auth/sts.go), [internal/auth/sts_policy.go](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/internal/auth/sts_policy.go), [internal/server/sts_aws_api.go](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/internal/server/sts_aws_api.go).
- **SigV4/streaming:** S3 compatibility docs and aws_chunked parser exist; no
  runtime signed-chunk evidence from this review.
  [docs/reference/s3-compatibility.md](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/docs/reference/s3-compatibility.md), [pkg/s3compat/aws_chunked.go](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/pkg/s3compat/aws_chunked.go).
- **TLS/internal identity:** Go 1.27.5 source; crypto/tls can offer TLS 1.3/PQ.
  Cluster TLS config has CA/client certificate support and minimum TLS 1.2;
  mandatory server-side client-certificate validation and per-target trust
  guarantees are not established here. [go.mod](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/go.mod), [internal/cluster/tls.go](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/internal/cluster/tls.go).
- **Durability/HA:** local filesystem/Pebble metadata; cluster copies or parity
  and metadata synchronization advertised. Consensus/quorum guarantees for
  concurrent failure not found in inspected docs; do not infer Raft.
  [README.md](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/README.md).
- **Security policy:** [SECURITY.md](https://github.com/MaxIOFS/MaxIOFS/blob/936da81c28dd08592025b320718f07ef983afd10/SECURITY.md); no published
  repository GHSA found. Reserve pending supply-chain/HA review.

### S3Proxy

- **License/language:** Apache-2.0, Java; Java >=17 runtime documented.
  [LICENSE](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/LICENSE), [README.md](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/README.md), [pom.xml](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/pom.xml).
- **Artifacts:** release attaches architecture-neutral executable JAR `s3proxy`.
  Separate checksum/signature files not found in asset list. Native amd64/arm64
  JRE/dependency admission not established by a JAR alone. [4.3.0](https://github.com/gaul/s3proxy/releases/tag/s3proxy-4.3.0).
- **STS/policies:** GetFederationToken only, no AssumeRole; scoped policies with
  explicit-deny precedence and prefix/delimiter conditions; configured maximum
  900–129600 s. Exact minimum accepted request lifetime not found. It needs a
  catalog adapter, not transparent Lakekeeper AssumeRole compatibility. Full
  bucket/IAM policy APIs not established. [docs/STS.md](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/docs/STS.md).
- **SigV4/TLS:** V4 authorization documented; signed streaming verification not
  qualified. Jetty/Java TLS provider depends on deployed JRE; TLS 1.3/PQ group
  support and internal backend mTLS are not found as release-wide guarantees.
  [README.md](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/README.md), [pom.xml](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/pom.xml).
- **Durability/HA:** protocol gateway over filesystem and other storage
  providers; backend determines replication/EC/metadata HA. Gateway load
  balancing is not storage durability. [README.md](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/README.md).
- **Security policy:** private reporting, fixes on main/next release.
  [SECURITY.md](https://github.com/gaul/s3proxy/blob/e3add035382e6d61909467e338f5ed97082e8056/SECURITY.md).

### MinIO AIStor

- **License/editions:** proprietary; no OSI SPDX license identifier. Use
  `LicenseRef-MinIO-AIStor-Free` / `LicenseRef-MinIO-Commercial` as local labels,
  not SPDX-listed grants. Free Agreement currently limits non-commercial
  development/test to a single node and 10 TiB. Enterprise requires a commercial
  agreement; later service/OEM rights cannot be assumed from a subscription.
  [Free agreement](https://www.min.io/legal/aistor-free-agreement),
  [edition/license documentation](https://docs.min.io/aistor/operations/licenses/),
  [pricing](https://www.min.io/pricing). K1 fails regardless of a free price.
- **Artifacts/language:** Go server; stable API lists Linux amd64/arm64 binary,
  DEB/RPM. Versioned checksums above; `.asc`/`.minisig` publication is described
  by the release viewer. No artifact or signature verification was performed.
  [artifact reference](https://docs.min.io/aistor/operations/release-artifacts/),
  [releases](https://dl.minio.io/releases).
- **STS/policies:** product documents AssumeRole and session policies narrowing
  parent permissions; min/max 900–43200 s documented for the API, subject to
  configured limits. Source implementation is not open for inspection here.
  Bucket/IAM policy administration exists. [AssumeRole reference](https://docs.min.io/enterprise/aistor-object-store/developers/security-token-service/AssumeRole/).
- **SigV4/TLS:** S3/SigV4 interface documented; exact signed-streaming behavior,
  compiler and TLS/PQ implementation at this pin not found. TLS 1.3 and internal
  certificate identity require release/configuration-specific evidence rather
  than inheritance from community MinIO. [security documentation](https://docs.min.io/aistor/security/).
- **Durability/HA:** distributed erasure coding/server pools and replication
  offered commercially; Free single-node terms do not provide HA rights.
  [architecture](https://docs.min.io/aistor/architecture/),
  [license boundary](https://docs.min.io/aistor/operations/licenses/).
- **Security policy/record:** vendor reporting and community advisories name
  AIStor fixes; separate complete product count/severity and public fix-latency
  census not found. [MinIO security](https://github.com/minio/minio/security).

## Applying K1–K5 (all decisions dated 2026-12-25)

“Evidence” below means a desk indication, never a conformance pass. `Pending`
means the fact required to decide the knock-out was not found. Every row's
reason derives from its pinned profile and source links above. K5 is pending
for every row because the measured request set is missing; no missing required
operation with no workaround has yet been established.

| Candidate | K1 license | K2 maintenance | K3 catalog isolation | K4 native platforms | K5 basics | Disposition and dated reason |
| --- | --- | --- | --- | --- | --- | --- |
| SeaweedFS | Evidence: Apache | Evidence: recent releases | Evidence at 4.57; recheck 4.59 | Published both | Pending | **kept** — baseline; no established knock-out, latest release needs qualification. |
| RustFS | Evidence: Apache | Evidence: 1.1.0 stable | Advertised/implemented; conformance pending | Published both | Pending | **kept** — current stable Rust contender with STS; runtime security/durability not verified. |
| Garage | AGPL flagged, O3 | Evidence: releases | Missing STS/prefix policies | Published both | Pending | **kept, needs a gap fill** — strong replicated engine; catalog isolation and TLS front need design. K3 exception retained. |
| MinIO community | AGPL flagged | **Fails: archived** | Historical support | Binary publication gap | Pending | **dropped** — K2 archival, even though a release lies inside 18 months. |
| MinIO AIStor | **Fails: proprietary** | Maintained commercial releases | Documented support | Published both | Pending | **dropped** — K1, Free and Enterprise are not OSI open source. |
| Ceph RGW | Evidence: LGPL expression | Evidence: maintained releases | Documented intersection | Native RPMs both | Pending | **kept** — mature distributed design and catalog model; TLS/internal-identity and operational fit need qualification. |
| Apache Ozone | Evidence: Apache | Evidence: releases | Credible STS/Ranger design, completion pending | Pending native/JNI evidence | Pending | **kept, needs a gap fill** — retain upstream STS work; Java, platform and API proof outstanding. |
| Zenko CloudServer | Evidence: Apache | Evidence: releases | Standalone STS/Vault boundary pending | Pending | Pending | **kept, needs a gap fill** — no proven K4 failure; must pin complete OSS auth/storage deployment first. |
| Versity Gateway | Evidence: Apache | Evidence: releases | IAM AssumeRole source, test pending | Published both | Pending | **kept** — gateway comparison for option C; backend durability must be evaluated separately. |
| OpenStack Swift | Evidence: Apache | Evidence: releases/fixes | No catalog-shaped STS found | Pending deployment evidence | Pending | **kept, needs a gap fill** — strong storage backend under K3 exception; auth adapter/front required. |
| CubeFS | Evidence: Apache | Evidence: release | FederationToken equivalent; catalog gap | arm64 pending | Pending | **kept, needs a gap fill** — native ARM and catalog adapter proof outstanding. |
| JuiceFS gateway | Evidence: Apache | Evidence: releases | Restrictive vending not found | Published both | Pending | **kept, needs a gap fill** — backend composition and gateway authority need explicit design. |
| Silo | AGPL flagged, O3 | Evidence: maintained fork | Inherited AssumeRole, retest | Published both | Pending | **kept** — reserve; inherited advisory/upgrade review required before runtime selection. |
| VaultS3 | AGPL flagged; qualifier pending | Evidence: releases | Role/session API, AWS wire proof pending | Published both | Pending | **kept, needs a gap fill** — reserve; catalog compatibility and beta cluster boundary need proof. |
| MaxIOFS | Evidence: MIT | Evidence: releases | Source supports scoped AssumeRole | Published both | Pending | **kept** — reserve; upstream artifact verification and metadata-HA evidence thin. |
| S3Proxy | Evidence: Apache | Evidence: releases | Scoped FederationToken, not AssumeRole | Native JRE admission pending | Pending | **kept, needs a gap fill** — gateway reserve needing catalog adapter and runtime packaging evidence. |

## Proposed shortlist and owner questions

Propose **SeaweedFS baseline, RustFS, Garage and Ceph RGW** for the engine
comparison. Garage explicitly stays “needs a gap fill”; it is not viable as-is
for vended table credentials. Add **Versity Gateway only to the option-C front
gateway comparison**, with an explicitly selected backend, not as a fifth
independent storage engine. Retain Silo and MaxIOFS as reserves if owner wants a
wider conformance budget; do not launch extra runtime work from this document.

Reasons: SeaweedFS preserves the pinned baseline; RustFS now has a stable Rust
release and STS implementation; Garage tests whether a simpler replicated Rust
engine plus a front gateway closes the gap; Ceph tests a mature distributed
engine with documented role/session intersection. These are hypotheses for the
approved conformance method, not performance/security recommendations.

Owner/coordinator decisions still needed:

- Confirm shortlist and whether to include Versity's gateway lane or reserves.
- Resolve O3 (AGPL managed-service policy), then O4–O7 in the existing decision
  queue. Do not interpret this screening as license approval or method changes.
- Authorize a separate minimal lakehouse-integration observation change if the
  exact measured S3 operation list is needed to close K5. Proposal is in
  [S3-OPERATIONS](S3-OPERATIONS.md); nothing was implemented there.
- Decide which “not found” items justify additional desk work before phase 2:
  upstream artifact publisher identities, native ARM deployments for source/JVM
  projects, complete advisory channels, and precise session limits/intersection
  semantics for reserve gateways.

Not verified: any candidate runtime, native execution, signature trust,
container hardening, request authorization, negotiated TLS/PQ, complete internal
mTLS, power-loss semantics, durability/HA, upgrade/rollback, performance,
issue-response statistics or managed-service legal fitness. Published artifacts
and source/documentation claims are evidence leads only. Phase 1 changed no CI
job, cloud account, deployment, harness or owner decision.
