# Conformance provenance

Source repository: [datopsis/seaweedfs-ubi](https://github.com/datopsis/seaweedfs-ubi).

All source blobs below are from commit `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
SHA-256 refers to the original blob bytes before adding this port’s header or splitting shell fixtures.
The machine-readable register is [provenance.json](provenance.json).

- [lib/s3client.py ](lib/s3client.py)
  Source: `tests/lib/s3client.py` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `9a5b972f8037c69470d7c1a6376a046fcc3def32a7528ceca537c2f8b1299783`.
  Changes: Provenance header only; assertions unchanged.
- [lib/stschecks.py ](lib/stschecks.py)
  Source: `tests/lib/stschecks.py` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `dbdd4b705c50fabbe7a03717764b829b59e5f9d305c17c90ae34baf233c661b5`.
  Changes: Provenance header only; assertions unchanged.
- [lib/sigcoverage.py ](lib/sigcoverage.py)
  Source: `tests/lib/sigcoverage.py` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `ce8aac6ff47601ae83f407dc51546977791913efd36d4a737821b16280fdd3eb`.
  Changes: Provenance header only; assertions unchanged.
- [lib/iceberg_roundtrip.py ](lib/iceberg_roundtrip.py)
  Source: `tests/lib/iceberg_roundtrip.py` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `63ace36ea9d4e0ccb2ef51dee3ddf9101802a216e6501eca8920f4bf3b3f47ce`.
  Changes: Provenance header only; assertions unchanged.
- [lib/listening_ports.py ](lib/listening_ports.py)
  Source: `tests/lib/listening_ports.py` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `2283b145f1b54fc0c5cd3fc9b30b0301499cc3cd248629413dc03ed91a13050d`.
  Changes: Provenance header only; assertions unchanged.
- [s3.sh ](s3.sh)
  Source: `tests/s3.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `13330a9204f217900a94644031c580de9a53b054141ba83388a94b7fca48d13e`.
  Changes: Normalize endpoint/credential contract; Extract shared client and secret-log assertions; adapter supplies setup, logs and teardown.
- [adapters/seaweedfs/s3.sh ](adapters/seaweedfs/s3.sh)
  Source: `tests/s3.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `13330a9204f217900a94644031c580de9a53b054141ba83388a94b7fca48d13e`.
  Changes: Normalize endpoint/credential contract; Extract deployment, generated identities, readiness and teardown; assertions moved to shared wrapper.
- [signature-coverage.sh ](signature-coverage.sh)
  Source: `tests/signature-coverage.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `e2cc9f1b0f5df29fdd2e5328fab505e864b6f7728b7b1ff481c12efb99a1ca63`.
  Changes: Normalize endpoint/credential contract; Extract shared client and secret-log assertions; adapter supplies setup, logs and teardown.
- [adapters/seaweedfs/signature-coverage.sh ](adapters/seaweedfs/signature-coverage.sh)
  Source: `tests/signature-coverage.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `e2cc9f1b0f5df29fdd2e5328fab505e864b6f7728b7b1ff481c12efb99a1ca63`.
  Changes: Normalize endpoint/credential contract; Extract deployment, generated identities, readiness and teardown; assertions moved to shared wrapper.
- [sts.sh ](sts.sh)
  Source: `tests/sts.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `509ae089d85ed3c5873422e0db9900d304a6ae6d87b343df14ec0f4a2c1d9d95`.
  Changes: Normalize endpoint/credential contract; Extract shared assertions and lifecycle sequence; replace process/port observations by mandatory adapter inspection hooks with unchanged expectations.
- [adapters/seaweedfs/sts.sh ](adapters/seaweedfs/sts.sh)
  Source: `tests/sts.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `509ae089d85ed3c5873422e0db9900d304a6ae6d87b343df14ec0f4a2c1d9d95`.
  Changes: Normalize endpoint/credential contract; Extract fixtures and lifecycle; expose mandatory process/port inspection hooks without changing expected flags or ports.
- [iceberg.sh ](iceberg.sh)
  Source: `tests/iceberg.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `40a56518e98027f429ed0ca9b579420878ed1619331e7266023ec2e3d858bbf2`.
  Changes: Normalize endpoint/credential contract; Extract storage configuration/start into adapter; retain catalog, engine, assertions and exact dependency pins; use upstream bounded OCI pulls.
- [adapters/seaweedfs/iceberg.sh ](adapters/seaweedfs/iceberg.sh)
  Source: `tests/iceberg.sh` at `f14386e430e14f79cc5e89869d8d36b1ed82f31e`.
  SHA-256: `40a56518e98027f429ed0ca9b579420878ed1619331e7266023ec2e3d858bbf2`.
  Changes: Normalize endpoint/credential contract; Extract storage fixture configuration and startup only.

## Image build and admission

The new workflow copies the image build/admission steps from `.github/workflows/ci.yml` at the same commit.
Source blob SHA-256: `e3b722fe2b4ac17bcdd6ca267815439fac73041292bacf10ff010a9e1338a602`.
Changes: separate workflow triggers and 45-minute native matrix; two checkouts;
pinned source revision replaces evaluation revision in provenance checks;
run the shared port after admission; retain sanitized conformance evidence.

Image source is checked out separately at the pin, never vendored or edited.
Its artifact lock, Containerfile, entrypoint, acquisition scripts, download retry tests,
provenance checker and admission scripts execute directly from that checkout.
No assertion or security gate is replaced by a success stub.

## Pending

`tests/replication.sh` and `tests/state-survival.sh` are pending phase 4.
They are not copied, executed, or claimed passing by this phase.
