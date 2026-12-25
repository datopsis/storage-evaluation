# storage-evaluation

Deep-dive evaluation of S3-compatible object stores for the datopsis lakehouse.

SeaweedFS is the platform's object store today and stays so while this
evaluation runs. This repository compares it with the alternatives (RustFS,
Garage and others) against the requirements the platform already relies on,
and decides whether the gaps justify building our own.

- [Plan](docs/PLAN.md): candidates, requirements, method, phases.
- [Decisions](docs/DECISIONS.md): dated owner decisions.
- [Screening](docs/SCREENING.md): pinned candidate desk review and proposed shortlist.
- [Requirements](docs/REQUIREMENTS.md): stable IDs and suite port mappings.
- [S3 operations](docs/S3-OPERATIONS.md): CI evidence limits and source-derived inventory.
- [MinIO feature catalogue](docs/MINIO-FEATURE-CATALOG.md): community architecture and separate AIStor reference.
- [Wider landscape](docs/LANDSCAPE.md): engines, catalogs, versioning, gateways and other layers.
- [Reserves](docs/RESERVES.md): Silo, MaxIOFS, VaultS3, S3Proxy and Versity explained.

Status: phase 1 desk review ready for shortlist confirmation. The S3 operation
inventory combines a measured TLS-probe subset with source inspection; complete
request measurement remains open. No runtime
evaluation has run.

Licensed under the [Apache License 2.0](LICENSE).
