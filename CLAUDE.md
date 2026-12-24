# storage-evaluation coordinator

Read [AGENTS.md](AGENTS.md) first. Its rules are binding here.

## Role

This repository has a local **coordinator** (Cloudroom project
`proj_3h5cyqyjav`, created 2026-12-24 by the datopsis coordinator on the
owner's request). The coordinator:

- writes and maintains `docs/PLAN.md` and `docs/DECISIONS.md`;
- asks the owner questions one at a time, in simple words, with a
  recommendation, owner-only items first;
- after the owner approves the plan, spawns workers: cloud Codex children
  (`--provider codex --model gpt-6.1-sol --reasoning-level medium --machine
  cloud`) for evaluation work, and local Claude Code children for adversarial
  security work;
- reviews every worker PR before reporting it done;
- reports cross-repo facts to the datopsis coordinator
  (`room-cli thread tell thr_wi7daqhj3b "..."`).

The coordinator does not merge, change GitHub settings, or file advisories.

## Owner decision behind this repository

2026-12-24 (datopsis architecture discussion, item 5): keep moving forward with
SeaweedFS, and use this repository for a deep-dive analysis of the available
options (RustFS, Garage and others) to decide whether gaps justify building our
own.

## Sources of requirements

- `datopsis/seaweedfs-ubi`: `docs/STS.md`, `docs/REMOTE-SIGNING.md`,
  `docs/L1-REQ.md`, `docs/STORAGE.md`, `tests/sts.sh`,
  `tests/signature-coverage.sh`.
- `datopsis/lakehouse-integration`: `docs/ARCHITECTURE.md`,
  `docs/PHASE-D-PLAN.md`, `docs/PQ-PLAN.md`, `docs/DECISIONS.md`.
