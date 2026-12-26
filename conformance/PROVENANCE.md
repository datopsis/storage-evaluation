# Conformance provenance

Every SHA-256 below identifies the original source blob before port changes.
Headers in each copied file identify its source repository, path, commit and changes.
The [machine-readable register](provenance.json) also retains every selected runtime dependency hash.

- [conformance/lib/s3client.py](lib/s3client.py)
  Source: `datopsis/seaweedfs-ubi`, `tests/lib/s3client.py`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `9a5b972f8037c69470d7c1a6376a046fcc3def32a7528ceca537c2f8b1299783`.
  Changes: Provenance header only; assertions unchanged.
- [conformance/lib/stschecks.py](lib/stschecks.py)
  Source: `datopsis/seaweedfs-ubi`, `tests/lib/stschecks.py`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `dbdd4b705c50fabbe7a03717764b829b59e5f9d305c17c90ae34baf233c661b5`.
  Changes: Provenance header only; assertions unchanged.
- [conformance/lib/sigcoverage.py](lib/sigcoverage.py)
  Source: `datopsis/seaweedfs-ubi`, `tests/lib/sigcoverage.py`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `ce8aac6ff47601ae83f407dc51546977791913efd36d4a737821b16280fdd3eb`.
  Changes: Provenance header only; assertions unchanged.
- [conformance/lib/iceberg_roundtrip.py](lib/iceberg_roundtrip.py)
  Source: `datopsis/seaweedfs-ubi`, `tests/lib/iceberg_roundtrip.py`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `63ace36ea9d4e0ccb2ef51dee3ddf9101802a216e6501eca8920f4bf3b3f47ce`.
  Changes: Provenance header only; assertions unchanged.
- [conformance/lib/listening_ports.py](lib/listening_ports.py)
  Source: `datopsis/seaweedfs-ubi`, `tests/lib/listening_ports.py`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `2283b145f1b54fc0c5cd3fc9b30b0301499cc3cd248629413dc03ed91a13050d`.
  Changes: Provenance header only; assertions unchanged.
- [conformance/s3.sh](s3.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/s3.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `13330a9204f217900a94644031c580de9a53b054141ba83388a94b7fca48d13e`.
  Changes: Normalize endpoint/credential contract; Extract shared client and secret-log assertions; adapter supplies setup, logs and teardown.
- [conformance/adapters/seaweedfs/s3.sh](adapters/seaweedfs/s3.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/s3.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `13330a9204f217900a94644031c580de9a53b054141ba83388a94b7fca48d13e`.
  Changes: Normalize endpoint/credential contract; Extract deployment, generated identities, readiness and teardown; assertions moved to shared wrapper.
- [conformance/signature-coverage.sh](signature-coverage.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/signature-coverage.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `e2cc9f1b0f5df29fdd2e5328fab505e864b6f7728b7b1ff481c12efb99a1ca63`.
  Changes: Normalize endpoint/credential contract; Extract shared client and secret-log assertions; adapter supplies setup, logs and teardown.
- [conformance/adapters/seaweedfs/signature-coverage.sh](adapters/seaweedfs/signature-coverage.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/signature-coverage.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `e2cc9f1b0f5df29fdd2e5328fab505e864b6f7728b7b1ff481c12efb99a1ca63`.
  Changes: Normalize endpoint/credential contract; Extract deployment, generated identities, readiness and teardown; assertions moved to shared wrapper.
- [conformance/sts.sh](sts.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/sts.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `509ae089d85ed3c5873422e0db9900d304a6ae6d87b343df14ec0f4a2c1d9d95`.
  Changes: Normalize endpoint/credential contract; Extract shared assertions and lifecycle sequence; replace process/port observations by mandatory adapter inspection hooks with unchanged expectations.
- [conformance/adapters/seaweedfs/sts.sh](adapters/seaweedfs/sts.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/sts.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `509ae089d85ed3c5873422e0db9900d304a6ae6d87b343df14ec0f4a2c1d9d95`.
  Changes: Normalize endpoint/credential contract; Extract fixtures and lifecycle; expose mandatory process/port inspection hooks without changing expected flags or ports.
- [conformance/iceberg.sh](iceberg.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/iceberg.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `40a56518e98027f429ed0ca9b579420878ed1619331e7266023ec2e3d858bbf2`.
  Changes: Extract storage adapter; authorized UBI PostgreSQL helper/SQL and 41-package hash-locked runtime; preserve Iceberg assertions.
- [conformance/adapters/seaweedfs/iceberg.sh](adapters/seaweedfs/iceberg.sh)
  Source: `datopsis/seaweedfs-ubi`, `tests/iceberg.sh`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `40a56518e98027f429ed0ca9b579420878ed1619331e7266023ec2e3d858bbf2`.
  Changes: Normalize endpoint/credential contract; Extract storage fixture configuration and startup only.
- [.github/workflows/conformance.yml](../.github/workflows/conformance.yml)
  Source: `datopsis/seaweedfs-ubi`, `.github/workflows/ci.yml`.
  Commit: `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  Source blob SHA-256: `e3b722fe2b4ac17bcdd6ca267815439fac73041292bacf10ff010a9e1338a602`.
  Changes: Extract native build/admission; pin source checkout; run shared port and retain sanitized evidence.
- [conformance/requirements.txt](requirements.txt)
  Source: `datopsis/lakehouse-integration`, `requirements.txt`.
  Commit: `efe9042e359adfb53189a60b6c3cd7b9f0eca804`.
  Source blob SHA-256: `4dceb903f9f979bf4b19c477c4bfc1b0f6583719f899a20da1cc798ebd321892`.
  Changes: Keep only PyIceberg/PyArrow runtime closure; preserve every selected version and hash.
- [conformance/lib/postgresql.sh](lib/postgresql.sh)
  Source: `datopsis/lakekeeper-ubi`, `tests/lib/postgresql.sh`.
  Commit: `9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8`.
  Source blob SHA-256: `2fabf531dc08edb6e2030b97f3b324b97039fec58d26dc46d3ea188c14dba4eb`.
  Changes: Provenance header only; fixture and assertions unchanged.
- [conformance/examples/postgres-init.sql](examples/postgres-init.sql)
  Source: `datopsis/lakekeeper-ubi`, `examples/postgres-init.sql`.
  Commit: `9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8`.
  Source blob SHA-256: `7b6f3953f9796d006438bbaa49afec0799ee64bd524ba596bceeb22570f56fe3`.
  Changes: Provenance header only; fixture and assertions unchanged.
- [.github/workflows/conformance.yml](../.github/workflows/conformance.yml)
  Source: `datopsis/lakekeeper-ubi`, `.github/workflows/ci.yml`.
  Commit: `9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8`.
  Source blob SHA-256: `9e934dc259af3d058b04ccced93776e3d470a23938769eac014bd6ea3a2e6d69`.
  Changes: Reuse native fixture build/admission; prefix source paths; no build cache; source-pinned revision labels; read-only token.
- [.github/workflows/conformance.yml](../.github/workflows/conformance.yml)
  Source: `datopsis/postgresql-lakekeeper-ubi`, `.github/workflows/ci.yml`.
  Commit: `9c59a868f2a4c59dd8590dc21f753d06ce3a4b53`.
  Source blob SHA-256: `75a45ad3251ed59b916888e79f67fc121381063f1b282dc8820fdcd737ec474c`.
  Changes: Reuse native fixture build/admission; prefix source paths; no build cache; source-pinned revision labels; read-only token.

Image build/admission scripts, locks and Containerfiles execute directly from the pinned
source checkouts. Their source files are never edited. The integration requirements
closure is selected through the source lock’s dependency annotations, rooted at
PyIceberg and PyArrow; all 41 selected package versions and hashes are retained.

Pending phase 4: `tests/replication.sh` and `tests/state-survival.sh`. Neither is copied or run.
