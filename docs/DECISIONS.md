# Decisions

Every owner decision gets a dated row here. Disclosure-sensitive decisions are
kept only in the local, never-committed `.private/` folder.

## Decided

| Date | Decision | Source |
| --- | --- | --- |
| 2026-12-24 | Keep SeaweedFS as the platform's object store. Create this public, Apache-2.0 repository for a deep-dive analysis of the alternatives (RustFS, Garage and others) and decide whether gaps justify building our own. | Owner, datopsis architecture discussion, item 5 |
| 2026-12-24 | O1: plan approved; start phase 1 (desk screening, requirements catalogue, measured S3 operation list; no runtime work). | Owner, coordinator thread |
| 2026-12-24 | Product direction inherited from the platform: self-hosted first, designed so it can later run as a managed service. | Owner, datopsis architecture discussion, item 1 |

## Pending

| Item | Question | Recommendation |
| --- | --- | --- |
| P1 | Apply the "Protect main" ruleset used by the other datopsis repositories (PR required, required checks green and up to date, no force-push or deletion). | Apply it; owner-only. |
| O3-O7 | Plan decisions: license policy, scoring weights, performance hardware, build horizon, suite porting. | See [PLAN.md section 10](PLAN.md#10-owner-decisions-needed). |
