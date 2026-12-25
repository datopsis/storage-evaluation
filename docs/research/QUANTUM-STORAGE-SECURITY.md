# Quantum-era storage security and implementation gaps

Defensive engineering desk review, **2026-12-25**. No cryptanalysis, hardness
assessment, custom cryptographic construction, runtime negotiation or cloud
access. Standards below guide use of established implementations. “Supported”
means documented capability, not qualified deployment or cryptographic-module
validation. All source links reviewed on this date.

## Platform alignment

The binding sibling [PQ plan](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/docs/PQ-PLAN.md)
sets `hybrid-pq` as default: TLS 1.3, prefer X25519MLKEM768, explicit approved
classical TLS 1.3 fallback, TLS 1.2 only for named outside legacy clients.
Crypto agility is mandatory: validated named profiles and config-plus-restart
switches for already supported algorithms, fail-closed startup and observed
negotiation. A library version alone is not evidence a hop selected hybrid.

The plan's current opening explicitly retains **Java 25** for Trino and classical
outbound residuals; Java 27 is manual-only. Historical tables later in that file
must not be read as current deployment claims. Default `hybrid-pq` is not a
strict CNSA 2.0 compliance claim. We do not alter that policy or sibling files.
Map acceptance to R-TLS-001–006, R-PKG-003/006 and R-OPS-004 in
[requirements](../REQUIREMENTS.md).

## Standards and dated transition guidance

| Primary source | Status / publication date | Practical implication |
| --- | --- | --- |
| NIST [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) | Final, 2024-08-13, ML-KEM | Use supported standardized KEM implementations/protocol integrations |
| NIST [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) | Final, 2024-08-13, ML-DSA | Signature primitive; does not establish JOSE, X.509 or artifact-verifier interoperability |
| NIST [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) | Final, 2024-08-13, SLH-DSA | Stateless hash-based signature alternative; evaluate supported ecosystem and payload sizes |
| NIST [SP 800-227](https://csrc.nist.gov/pubs/sp/800/227/final) | Final, 2025-09, KEM recommendations | Key establishment/lifecycle guidance, not bulk object encryption or a signature protocol |
| NIST [IR 8547](https://csrc.nist.gov/pubs/ir/8547/final) | Final, 2026-10; replaces reliance on the 2024 draft | Use current transition guidance and inventory priorities; do not cite the draft as current policy |
| NSA [CNSA Suite page](https://www.nsa.gov/Resources/CNSA-Suite/) | Living primary guidance, reviewed 2026-12-25 | Current page describes transition through 2031 and CSfC milestones 2026/27/28/30; applicability is NSS/CSfC-specific |
| NSA [FAQ internally dated December 2024 v2.1](https://www.nsa.gov/Portals/75/documents/CNSA%20Suite%20documents%2009-2026/CSI_CNSA_2.0_FAQ_.pdf) | Retrieved URL includes 09-2026 but document internal version controls | New deployments from 2027-01-01 and field transition by 2030-12-31 subject to profiles; reported newer FAQ v2.2 not verified here |

Treat dates by document scope/version. Older [CNSA algorithm guidance](https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF)
has product-class milestones including 2033; it must not override a newer
applicable requirement. Exact current acquisition obligations and newer advisory
primary text are **not verified**; coordinator must resolve applicable scope
before making an NSS/compliance commitment. This commercial storage review
establishes no legal deadline or validated FIPS boundary.

## Confidentiality and key management

NIST's [migration project](https://csrc.nist.gov/projects/post-quantum-cryptography)
and the pinned platform plan motivate inventorying data whose confidentiality
outlives migration time. Retained network traffic, encrypted objects, backup
archives and archived wrapped keys have different exposure paths. Prioritize
long-lived sensitive data and key-distribution links; a TLS proxy protects only
the hops it terminates and reconnects with the required profile.

At rest, retain established authenticated symmetric encryption such as AES-256
with safe key/nonce lifecycle and library-managed formats. NIST's
[PQ FAQ](https://csrc.nist.gov/projects/post-quantum-cryptography/faqs)
continues to recommend symmetric cryptography rather than replacing bulk AES
with a KEM. Its quantum-era guidance discusses Grover; this document performs
no attack-cost or strength calculation. Cipher choice alone does not protect
plaintext process memory, leaked DEKs, weak wrapping or deleted recovery keys.

Proposed inventory hierarchy, following [NIST key management guidance](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
and SP 800-227: object DEKs; versioned KEKs/wrapping service; KMS root/seal/HSM
custody; backup/escrow authority; authenticated KMS transport. Record actual
algorithms and key versions at every level, including imported/exported and
archived keys. ML-KEM establishes shared keys in a supported protocol; it is
not a drop-in AES wrapping mode. Do not invent a “ML-KEM encryption” envelope or
claim a TLS hybrid automatically changes stored wrapped DEKs. Use released,
reviewed envelope/KMS formats, with a documented rewrap/reencrypt migration path.

Rotation is not retroactive: old plaintext keys, old wrapped DEKs and backup
copies retain their original exposure. Keep old decrypting versions until every
required retained object is restored or migrated and policy allows retirement.
Deletion/crypto-erasure must include key copies and recovery obligations. These
are proposed controls; full platform key-custody evidence is **not found**.

## Signatures and integrity

FIPS 204/205 standardize signatures, not wire formats for every application.
Plan separate compatibility work for artifact attestations, CA/leaf certificates,
JWT/JWS/JWKS, object-integrity manifests and long-lived audit records. Every
consumer needs released algorithm identifiers, trusted key distribution,
configured issuer/audience/algorithm allowlists and bounded key-rotation overlap
(the pinned platform plan). Do not add algorithms based on untrusted token headers.

STS is an interface, not a universal signature primitive: SigV4 request HMAC,
implementation-specific session tokens and TLS certificates are distinct.
A JWT-based candidate STS token may need a signature migration; an opaque token
or symmetric MAC has a different inventory. Actual per-candidate token format,
signer algorithm and all verifier agility are **not verified**. Preserve the
AWS-shaped protocol and restrictive policy semantics; no invented SigV4 variant.

CRC/xxHash/HighwayHash bitrot checks detect storage errors in their supported
formats; they are not automatically durable third-party authenticity proofs.
Use established SHA-256 or profile-appropriate SHA-384/512/SHA-3 for cryptographic
integrity manifests, binding object identity, version, length and snapshot to an
authenticated manifest. Pick algorithms through policy, not a new homegrown
format. References: [NIST hash standards](https://csrc.nist.gov/projects/hash-functions),
[AWS checksum boundary](AWS-S3-INTERNALS.md) and pinned platform PQ plan.

## Shortlisted engines: documented capability versus gap

Pins and source/library facts inherit the [2026-12-25 screening](../SCREENING.md).
Vendor states for encryption features below; no new runtime or security finding.

| Engine | Transport / internal hops | At rest / KMS documentation | PQ gap and required evidence |
| --- | --- | --- | --- |
| SeaweedFS 4.59 | Pinned Go toolchain source can support hybrid; internal gRPC identity limitations recorded in baseline. Exact group/config hooks not verified | [Pinned README](https://github.com/seaweedfs/seaweedfs/blob/60e76eee9075655a9020b59f1251431b2241f40a/README.md) advertises SSE-S3/KMS/C and providers; use exact deployment mode | Observe S3, filer/volume/master, DB and KMS hops; profile agility/identity, persistent wrapping and PQ token signing not verified |
| RustFS 1.1.0 | rustls/aws-lc source capability for X25519MLKEM768; actual build/group and complete per-target mTLS not verified | [Encryption docs](https://docs.rustfs.com/en/security-compliance/encryption) and [OpenBao integration](https://docs.rustfs.com/en/security-compliance/encryption/openbao) describe Local/Vault KV2/Transit | OpenBao API compatibility does not show PQ wrapping. Qualify client provider, each internal hop, KMS HTTPS, rewrap and restores |
| Garage v2.6.0 | S3 requires TLS proxy; internal shared-secret RPC is not certificate mTLS per pinned screening | [Encryption guide](https://garagehq.deuxfleurs.fr/documentation/cookbook/encryption/) for external encryption options; native SSE/KMS PQ envelope not found | Proxy alone cannot close native internal R-TLS-003/005. Inventory tunnel endpoints and disk/backup encryption separately |
| Ceph RGW v21.2.2 | Beast/OpenSSL capability depends on linked build; msgr2 secure/cephx is a distinct protocol, not automatically hybrid certificate mTLS | [Pinned encryption](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/encryption.rst), [Vault](https://github.com/ceph/ceph/blob/8d786039e2c281d4fabce0ca5097a5873a169fc7/doc/radosgw/vault.rst), [KMIP](https://docs.ceph.com/en/umbrella/radosgw/kmip/) | Need linked library, negotiated ingress/KMS evidence; no end-to-end PQ msgr2, envelope or session-token signature qualification found |

## KMS options (not adopted by this review)

- **OpenBao v2.7.4**, MPL-2.0/Go (register in [categories](CATEGORIES.md)).
  Upstream [2.7 announcement](https://openbao.org/blog/release-v2-7-0/) states
  ML-KEM in TLS and ML-DSA in TLS/PKI/Transit; [versioned changelog](https://github.com/openbao/openbao/blob/v2.7.4/CHANGELOG.md)
  and [Transit docs](https://openbao.org/docs/secrets/transit/) distinguish key
  types. [ML-KEM Transit RFC](https://openbao.org/community/rfcs/transit-mlkem/)
  is a proposal, not proof of a released production wrapping API. Exact deployed
  engine client compatibility, seal, HSM and recovery profile: **not verified**.
- **Vault-compatible KV2/Transit APIs** are integration protocols, not a guarantee
  every version/provider has the same cryptographic support. HashiCorp license
  and enterprise feature terms require version-specific review; no adoption or
  new dependency is authorized. See Ceph/RustFS integration links above.
- **KMIP / HSM-backed key providers** can isolate custody; PQ key types/mechanisms,
  wrapping formats, validated module boundary and native architecture support
  depend on the selected product/firmware, **not found** for an adopted platform
  choice. A KMIP client integration is not evidence of PQ cryptography.
- **Local KMS keys/disk encryption** can use established symmetric controls, but
  root custody, backup, tenant separation and host-compromise exposure remain.
  Cloud KMS providers are documentation leads only; no account is accessed.

## Acceptance work and unresolved evidence

Proposed next owning-repo work: inventory S3 and catalog clients, internal RPC,
metadata DB, KMS, backup transfer, artifact verifier and admin access as separate
hops/purposes. Record expected/supported/observed algorithms in a CBOM, linked to
pins/profile digest and real-operation CI evidence on both native CPUs. Test
identity, fallback, unsupported-profile startup, credential refresh and old-key
restore without retaining secrets/session keys in artifacts. Measure larger
handshake/signature/header limits through actual consumers.

Priority gaps: complete internal-hop hybrid and identity; algorithm controls in
all native clients; independently recoverable KMS/root/seal material; supported
PQ artifact/PKI/token verifier chain; object/backup envelope migration and old-key
retention; meaningful negotiated telemetry. None is closed by this desk PR.
No engine receives a “fully PQ” or CNSA/FIPS qualified label. No unpublished flaw
was discovered or disclosed through these public-document checks.
