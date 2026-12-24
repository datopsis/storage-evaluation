# Agent guidance

This repository hosts the deep-dive evaluation of S3-compatible object stores for
the datopsis lakehouse. SeaweedFS stays the platform's object store while the
evaluation runs (owner decision, 2026-12-24). Read `README.md`,
`docs/PLAN.md` and `docs/DECISIONS.md` before changes.

## Binding rules

- Plan first. No evaluation runs, workers or CI benchmarks until the owner has
  approved `docs/PLAN.md`.
- CI-first credit policy. Cloudroom sandboxes cost credits; GitHub Actions on
  this public repository does not. Run only lightweight checks locally (lint,
  unit tests, YAML/LF checks). Image builds, artifact downloads, scanners,
  container/runtime tests, benchmarks and architecture validation run only in
  GitHub Actions. Read logs with `gh run view --log-failed` instead of
  reproducing runs. Watch CI with one `gh pr checks --watch` at a time and stop
  every watcher, server and background job when done.
- Native amd64 and arm64 for every runtime claim. No QEMU or emulation.
- Pinned, reproducible inputs: candidate versions by tag plus digest or commit,
  actions by full commit SHA, Python tools hash-locked. Never auto-follow a
  moving tag.
- Every claim cites evidence: candidate version, digest, architecture,
  topology, configuration and CI run. Unmeasured means "not verified", never
  "pass".
- Security tests assert that the secure behaviour holds (for example "a
  request altered after signing is rejected"). Never write exploits.
- Security findings about candidate projects are disclosure-sensitive. Keep
  the details only in the local, never-committed `.private/` folder and tell
  the owner. The owner files any advisory personally. Public text stays
  neutral until the owner decides.
- Never touch a real AWS account or any cloud account. Mock cloud APIs.
- No new dependencies (tools, actions, packages, images) without the owner's
  approval.
- Never weaken a check, skip a failing test, or add an exemption to get green.

## Git and GitHub

- Never push to `main`; every change goes through a pull request.
- Never force-push, rewrite pushed history, or delete branches you did not
  create. Run `git pull --rebase` before every push.
- Never merge without the owner's OK.
- No AI or Co-Authored-By trailers. End PR descriptions with
  `Built with [Cloudroom](https://cloudroom.dev)`.
- Never change repository or organization settings, rulesets, secrets or
  permissions. Report the need instead.
- LF line endings only (`.gitattributes`). Install the local hook with
  `pre-commit install` if you use pre-commit; CI enforces the same rule.

## Decisions

Every owner decision gets a dated row in `docs/DECISIONS.md` in the same PR or
an immediate follow-up. Disclosure-sensitive decisions go only in
`.private/`.
