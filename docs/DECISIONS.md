# Decisions

Every owner decision gets a dated row here. Disclosure-sensitive decisions are
kept only in the local, never-committed `.private/` folder.

## Decided

| Date | Decision | Source |
| --- | --- | --- |
| 2026-12-24 | Keep SeaweedFS as the platform's object store. Create this public, Apache-2.0 repository for a deep-dive analysis of the alternatives (RustFS, Garage and others) and decide whether gaps justify building our own. | Owner, datopsis architecture discussion, item 5 |
| 2026-12-24 | O1: plan approved; start phase 1 (desk screening, requirements catalogue, measured S3 operation list; no runtime work). | Owner, coordinator thread |
| 2026-12-24 | Widen phase 1 desk research: (a) catalog MinIO community and AIStor features down to architecture level as a feature reference (MinIO stays dropped as a candidate), tagging what the platform needs; (b) map a wider landscape including non-engine layers (data versioning such as lakeFS, credential-vending catalogs, caching, gateways, KMS, backup, Rust building blocks, test suites, managed services as reference); (c) plain-language write-up of the reserves (Silo, MaxIOFS, VaultS3, S3Proxy) with an include-or-not verdict. Shortlist confirmation waits for this. | Owner, coordinator thread |
| 2026-12-24 | Start a continuing research track (desk only, one PR per topic): further categories and projects; published papers on data layouts, versioning, data handling and migration with trade-offs; host file-system needs and what can be tested on AWS EC2 (plan only; no AWS account use from this repository); quantum-related security for storage (transport, at rest, keys, signatures); distributed designs; how AWS S3 works from public sources; how to architect and calculate durability and backup/DR needs. | Owner, coordinator thread |
| 2026-12-24 | Product direction inherited from the platform: self-hosted first, designed so it can later run as a managed service. | Owner, datopsis architecture discussion, item 1 |

## Pending

| Item | Question | Recommendation |
| --- | --- | --- |
| P1 | Apply the "Protect main" ruleset used by the other datopsis repositories (PR required, required checks green and up to date, no force-push or deletion). | Apply it; owner-only. |
| O3-O7 | Plan decisions: license policy, scoring weights, performance hardware, build horizon, suite porting. | See [PLAN.md section 10](PLAN.md#10-owner-decisions-needed). |
