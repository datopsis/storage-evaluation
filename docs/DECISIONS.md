# Decisions

Every owner decision gets a dated row here. Disclosure-sensitive decisions are
kept only in the local, never-committed `.private/` folder.

## Decided

| Date | Decision | Source |
| --- | --- | --- |
| 2026-12-24 | Keep SeaweedFS as the platform's object store. Create this public, Apache-2.0 repository for a deep-dive analysis of the alternatives (RustFS, Garage and others) and decide whether gaps justify building our own. | Owner, datopsis architecture discussion, item 5 |
| 2026-12-24 | O1: plan approved; start phase 1 (desk screening, requirements catalogue, measured S3 operation list; no runtime work). | Owner, coordinator thread |
| 2026-12-24 | Widen phase 1 desk research: (a) catalog MinIO community and AIStor features down to architecture level as a feature reference (MinIO stays dropped as a candidate), tagging what the platform needs; (b) map a wider landscape including non-engine layers (data versioning such as lakeFS, credential-vending catalogs, caching, gateways, KMS, backup, Rust building blocks, test suites, managed services as reference); (c) plain-language write-up of the reserves (Silo, MaxIOFS, VaultS3, S3Proxy) with an include-or-not verdict. Shortlist confirmation waited for this (confirmed 2026-12-25). | Owner, coordinator thread |
| 2026-12-24 | Start a continuing research track (desk only, one PR per topic): further categories and projects; published papers on data layouts, versioning, data handling and migration with trade-offs; host file-system needs and what can be tested on AWS EC2 (plan only; no AWS account use from this repository); quantum-related security for storage (transport, at rest, keys, signatures); distributed designs; how AWS S3 works from public sources; how to architect and calculate durability and backup/DR needs. | Owner, coordinator thread |
| 2026-12-24 | Product direction inherited from the platform: self-hosted first, designed so it can later run as a managed service. | Owner, datopsis architecture discussion, item 1 |
| 2026-12-25 | Shortlist confirmed. Engines for phases 2-4: SeaweedFS (baseline), RustFS, Garage (kept as "needs a gap fill": no STS, versioning or object lock), Ceph RGW. Versity Gateway is evaluated only as a front gateway (option C) over a chosen backend, not as a fifth engine. No reserves (Silo, MaxIOFS, VaultS3, S3Proxy) in runtime work. MinIO community and AIStor stay dropped; MinIO remains a feature reference only. | Owner, coordinator thread; evidence docs/SCREENING.md, docs/RESERVES.md |
| 2026-12-25 | O7: copy the seaweedfs-ubi STS, signature-coverage, S3 and Iceberg suites into this repository as a candidate-neutral conformance suite, recording each file's source commit; start phase 2 (port + SeaweedFS baseline in GitHub Actions, both architectures). The ported suites may bring exactly the dependencies they already use at the pinned source commit, pinned the same way; any other new dependency still needs owner approval. | Owner, coordinator thread |
| 2026-12-25 | O2: "Protect main" ruleset applied to this repository (id 30533464): no deletion or force-push, pull request required, required check `lint` on an up-to-date branch. | Owner, applied via the datopsis coordinator |
| 2026-12-25 | O3: for the evaluation, AGPL and LGPL candidates (Garage AGPL-3.0, Ceph LGPL) are allowed when run unchanged as a separate service, never linked into our code. For the platform, AGPL projects will not be adopted unless the evaluation produces a strong case for one; that case then comes back to the owner. | Owner, coordinator thread |
| 2026-12-26 | Image scans in this repository are evidence, not admission. Candidate and fixture images are still built and scanned with their source gates; a blocking result is recorded as a failed R-PKG-004 in the evidence record, and the conformance tests still run in the isolated, throwaway GitHub runner. The blocking shipping gates in the image repositories are unchanged. | Owner, coordinator thread (trigger: PR #13 run 51885064671, glibc and Go CVEs) |
| 2026-12-26 | O4: no automatic elimination. Every candidate is scored on every requirement, Gate (must-have) ones included; the report lists must-have results and category scores side by side and the owner makes the final decision from the compiled results. Category weights kept as proposed (25/20/15/15/15/5/5), revisit after phase 3. | Owner, coordinator thread |
| 2026-12-26 | O5: plan performance benchmarks on dedicated AWS EC2 hardware now (GitHub runners keep giving relative numbers). This repository writes the benchmark plan, a cost estimate the owner reviews, a rule that a cell is never re-run when none of its inputs changed (repeats needed for statistically sound results are kept), the infrastructure requirements, and the Ansible design for host preparation and benchmark runs. Provisioning and every AWS action belong to the datopsis/aws-infrastructure agent, which gets the requirements from this coordinator and asks the owner before any resource is created. No AWS access from this repository. | Owner, coordinator thread |
| 2026-12-26 | O6: no fixed build-our-own horizon; this is an evaluation and the owner decides case by case from the compiled report. For every gap the report records the candidate's documented roadmap (link, date, stated target release or "no roadmap found") and takes it into account. | Owner, coordinator thread |
| 2026-12-26 | EC2 benchmark scope (PR #14) is not chosen yet: first the datopsis/aws-infrastructure agent checks whether the AWS infrastructure and management can support the plan (readiness check only, nothing created). Scope, repeats, result age, retention, tenancy and tool approvals are asked one at a time after that report. | Owner, coordinator thread |
| 2026-12-26 | Pause: phase 3 (RustFS, Garage, Ceph adapters) and all further evaluation work wait until the AWS resources for the benchmarks are planned and configured by the datopsis/aws-infrastructure agent. | Owner, coordinator thread |

## Pending

All plan decisions (O1-O7) are answered.

| Item | Question | Recommendation |
| --- | --- | --- |
| PERF-1 | EC2 benchmark scope: 40 speed jobs first or all 92 (PR #14). | 40 first, $100 cap; asked after the AWS readiness report. |
| PERF-2 to PERF-6 | Repeats per job, result age, raw-data retention, shared or dedicated hosts, load tool (warp) and ansible-core approval. | 5; no expiry, re-run only on change; 7 days; shared; approve both. |
