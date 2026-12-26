# storage-evaluation

Deep-dive evaluation of S3-compatible object stores for the datopsis lakehouse.

SeaweedFS is the platform's object store today and stays so while this
evaluation runs. This repository compares it with the alternatives (RustFS,
Garage and others) against the requirements the platform already relies on,
and decides whether the gaps justify building our own.

- [Plan](docs/PLAN.md): candidates, requirements, method, phases.
- [Decisions](docs/DECISIONS.md): dated owner decisions.

Status: planning. No evaluation has run yet.

Licensed under the [Apache License 2.0](LICENSE).
