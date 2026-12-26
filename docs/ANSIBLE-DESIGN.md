# Ansible host and benchmark design

**Design only, 2026-12-26. No executable playbooks added.** Proposed layout lives
in **this repository**; infrastructure and inventory remain owned by
`datopsis/aws-infrastructure`. Owner approval must precede dependencies and
resource creation. This design implements the proposed
[performance protocol](PERF-PLAN.md) and consumes the
[AWS inventory contract](AWS-REQUIREMENTS.md#artifact-and-inventory-handoff).
It never acquires AWS credentials or invokes AWS provisioning APIs.

All paths, defaults, roles and behavior below are design choices. Host layout
facts are from [HOST-FILESYSTEM-EC2](research/HOST-FILESYSTEM-EC2.md#per-engine-host-boundary),
reviewed **2026-12-25**; artifact identities originate in
[screening](SCREENING.md#release-pins), reviewed **2026-12-25**, then must be
resolved to the **same immutable artifacts used for conformance** before running.

## Dependencies and future layout

Propose **ansible-core==2.22.1**, **needs owner approval** as a new dependency;
publication identity: [PyPI version record](https://pypi.org/project/ansible-core/2.22.1/),
reviewed **2026-12-26**. This is a proposed reproducibility pin, not a claim of
latest version, current security fitness or approval. Before adoption review its
support/security and Python requirements, then hash-lock its complete dependency
closure for an approved controller image. If the owner chooses a different
supported patch, revise the pin and harness identity before any execution.
No package is installed now. Ansible's
[builtin assertion module documentation](https://github.com/ansible/ansible/blob/v2.22.1/lib/ansible/modules/assert.py)
(reviewed 2026-12-26) is the design reference; all actual tasks remain unverified.

Prefer builtin modules; filesystem/container/time-sync packages, extra collections,
transport plugins, S3 tools and ansible-lint would each be new dependencies unless
already covered by an explicit prior approval. Identify exact pins/hashes, licenses
and approval records before implementation; no unpinned Galaxy install or role
that silently installs packages. Use the approved AMI's existing tools or request
a reviewed image change; verify native architecture at entry.

```text
ansible/                         proposed, not created by this PR
  ansible.cfg                    strict host identity; bounded forks/timeouts
  requirements.lock.txt          approved ansible-core and hashes/closure
  playbooks/
    preflight.yml                inventory/approval/expiry/device/admission checks
    prepare.yml                  host facts, time, kernel, storage, mount readiness
    deploy.yml                   select one candidate/composite adapter
    benchmark.yml                execute only planned missing keys, five repeats
    collect.yml                  redacted results/manifests/hash verification
    cleanup.yml                  stop owned services, remove transient credentials
  roles/
    host_prepare/
    candidate_seaweedfs/
    candidate_rustfs/
    candidate_garage/
    candidate_ceph_rgw/
    candidate_versity/            explicit backend role/config dependency
    benchmark_run/
    result_collect/
    cleanup/
benchmarks/                      proposed declarative manifests/schema/planner
  workloads/                     W1..W8; frozen timing/seed/cache/reset policy
  topologies/                    membership, metadata, EC/replication, port map
  schemas/                       inventory, input key, summary and cost plan
  planner/                       stdlib-only design target, no implementation now
evidence/perf/                   proposed reviewed JSON summaries, committed later
```

Inventory is supplied as a private external file, not discovered through EC2
plugins. An existing infrastructure-controlled runner/controller executes these
playbooks against approved guests; GitHub CI can request/validate plans and retain
results without acquiring AWS credentials. If SSM transport needs a cloud plugin
or intermediate storage, the infrastructure agent owns that mechanism, dependencies
and cost; prefer a supplied private SSH route if it avoids new transport dependencies.
No public CI runner can be assumed to reach a private subnet directly.

## Role responsibilities

**Preflight / host_prepare:** verify approval/plan hash, accepted-result lookup,
budget reservation and infrastructure expiry confirmation before touching a host.
Validate expected host counts/native arch, CPU, AMI/kernel and devices against
handoff facts. Gather time offset; configure the approved time service and wait
for stable offset. Record all package/driver-visible facts and current kernel
parameters. Propose explicit sysctl/scheduler values in the manifest, apply only
reviewed values and reboot only within the approved lifetime when necessary.
Never use cargo-cult tuning or turn off persistence for speed. Changing a kernel
or mount setting after key construction must stop/re-plan.

Use an **explicit disk wipe gate**: matching campaign/cell approval, disposable
resource tag evidence from handoff, stable volume serial+ID, expected size and
non-root identity; refuse mounted/root/unknown devices. A destructive wipe is
allowed once per fresh-cell initialization, with an on-disk cell marker outside
the payload area. Re-entry checks the marker and filesystem identity; it does not
wipe again. A requested reset for a different cell needs its approved device
manifest. No AWS disk operations from Ansible. Raw diagnostics run only before
deploy, if separately approved, on the same disposable allowlist.

Prepare XFS/UUID mounts for the supported SeaweedFS/RustFS/Garage payload paths;
record mkfs version/options, mount policy, capacity and permissions. Start with
explicit `defaults,noatime` and normal flush/barrier behavior as a proposed
baseline; confirm candidate compatibility before pinning. Bind service startup
to mount readiness so a missing mount never writes to root. Garage metadata
uses its selected pinned backend/layout, independently recorded from payload.
Ceph data devices stay raw for BlueStore: do not mkfs/mount underneath an OSD.
Ceph monitor/RGW state and other candidates' metadata reside on declared persistent
paths within the approved disk allocation. If a topology needs a new physical
metadata device or unsupported host package, stop and re-quote/review.

**Candidate roles:** each consumes a lock entry and effective config from the
same candidate-neutral conformance inputs, not an independent release selection.
Use qualified UBI image digests if those were used in conformance, or exactly the
same pinned upstream binary/image and source provenance; never change packaging
between conformance and performance without a new keyed experiment. Verify staged
checksums, image platform and native runtime. Tag/commit alone is not an image
digest. Downloads/builds belong only to separately authorized CI, not these roles
or local execution. Record scan failures as evidence per owner decision of
2026-12-26; do not silently eliminate a candidate or weaken image shipping gates.

SeaweedFS role declares master quorum, volume replication, filer instances and
chosen HA metadata backend; the backend selection/approval is **not found** and
blocks three-node execution. RustFS role validates actual erasure set/drive map,
parity, mounts and host failure domain before launch (six-drive 4+2 remains
**not verified**). Garage role declares factor/zones, selected metadata DB and
layout readiness. Ceph role declares monitors/managers/RGW and OSD placement,
replicated index/metadata pools, CRUSH host domains and optional EC data pool;
xlarge resource floor **not verified**. Versity role declares the separate gateway
host and exact supported SeaweedFS backend adapter/mount; adapter configuration
**not found**, so no invented S3-to-S3 support is assumed. These are admission
blockers to resolve with desk/CI evidence, not excuses to allocate extra AWS
resources or hide missing tests.

Deploy services declaratively with non-root/read-only/capability restrictions
matching conformance where supported; declare unavoidable exceptions as evidence.
Readiness verifies actual topology/quorum/placement, then a small exact-byte
operation, outside timed workload. No credentials printed in commands/logs.
Candidate package/config handlers restart only when effective content changes;
do not restart healthy services every Ansible invocation.

**benchmark_run:** re-evaluate result reuse before load; only run a `must-run`
cell whose key matches actual host facts and owner-approved plan. Create an
attempt marker and immutable input manifest; acquire the infrastructure key/budget
reservation to prevent concurrent duplicates. Inject short-lived synthetic store
credentials through an approved ephemeral channel (protected tmpfs file), not
through Git, inventory or command-line arguments. Maintain authentication validity
for all repeats; token renewal schedule is fixed in the workload key. W4 issuance
measurement is separate from those operational renewals. Run on the load group
with bounded duration/concurrency/bytes, never on storage guests.

Perform the exact preload/reset/warm-up/five-repeat sequence in PERF-PLAN;
persist progress after each repeat. Readiness and byte-correctness validation
are separate from latency timing. Capture useful bytes, wire bytes, all requests/
errors/retries/timeouts, per-op histograms and environmental telemetry. W8 guest
process/network controls are allowlisted, isolated from control access and have
an unconditional restore handler; cloud API faults go back to the infrastructure
agent. A partially executed repeat is incomplete, not a statistical success.

**result_collect:** fetch within deadline to the controller's protected staging
area, redact secrets before any artifact upload, check inventory/result hashes
and schema, correlate fault/repair timestamps with foreground requests and emit
per-cell JSON plus raw manifest. Export to the agreed private CI/storage artifact,
record checksum, immutable ID and expiry, and propose only complete summaries
for review in Git. The PR acceptance record, not a success exit code, creates an
accepted reuse entry. Never commit raw credentials, host private keys, tokens or
unreviewed raw logs. Failed attempts retain enough redacted diagnostic evidence
without becoming cache hits.

**cleanup:** stop only services/processes created for this cell (known units/PIDs),
restore guest fault controls, remove temporary credentials and unmount disposable
paths after collection when safe. Report failures and resource ledger to
infrastructure; do not stop/delete other work. Infrastructure terminates guests,
volumes and associated resources independently of playbook success. Never wait
past expiry for an upload. Local cleanup is not proof of AWS teardown.

## Idempotency, retries and failure paths

Host/deploy roles converge without wiping, reformatting or regenerating data on
ordinary re-entry. Benchmark measurement is deliberately **not** a convergent task:
it executes only with a new approved attempt and unaccepted result key. `--check`
can render config/preflight changes but must never run wipe/load/fault tasks;
it does not prove a safe destructive operation.

A resumed controller collects completed repeat artifacts and reports remaining
work; it never automatically replays completed repeats or starts fresh after a
connection loss. Only verified complete repeats from the exact frozen environment
can be retained; an interrupted repeat cannot be counted. Any additional paid
attempt/remaining repeats must appear in a newly costed approval. Never interpret
a missing accepted result as permission to launch without that approval.

Conceptual YAML sketch, not a real playbook:

```yaml
- name: Execute one approved cell
  hosts: benchmark
  gather_facts: true
  any_errors_fatal: true
  tasks:
    - name: Validate handoff and frozen inputs
      ansible.builtin.assert:
        that:
          - approved_plan_hash == resolved_plan_hash
          - actual_cell_key == approved_cell_key
          - infrastructure_expiry_confirmed | bool
          - infrastructure_budget_reserved | bool
          - not accepted_result_exists
    - name: Run bounded measurement and always collect or clean
      block:
        - name: Execute the frozen repeat bundle
          ansible.builtin.include_role:
            name: benchmark_run
      always:
        - name: Collect redacted partial or complete evidence
          block:
            - ansible.builtin.include_role:
                name: result_collect
          always:
            - name: Clean this cell even when collection fails
              ansible.builtin.include_role:
                name: cleanup
```

Implement inventory/device/role preflight with explicit schemas, timeouts,
`no_log` for secret-handling tasks, strict controller identity checks and a
nested cleanup path even when collection fails. Shell tasks, if unavoidable,
have explicit changed/failed conditions and quoted arguments. `always` cannot
survive controller death; the infrastructure expiry mechanism is mandatory.

## Later lint and validation plan

This PR uses only the repository docs lint, unit tests, LF check and parsing of
fenced YAML with **existing system PyYAML**. No Ansible or load tool is installed.
When implementation is approved, CI (not the local sandbox) will perform:

1. Existing lint plus schema tests for manifests, key canonicalization/reuse,
   dependency scoping, expiry, cost arithmetic and budget refusal using fixtures.
   Test that docs-only commits and other candidates' changes produce zero reruns.
2. Approved pinned `ansible-playbook --syntax-check` and `ansible-inventory --list`
   against synthetic inventories without AWS calls/secrets. Validate root-disk
   rejection and missing-mount refusal; no real device wipes in lint.
3. A proposed pinned ansible-lint run **only after separate owner dependency
   approval**; no new action/collection without approval. Pin actions by full SHA.
4. Authorized CI fixture checks for host/deploy idempotency, interrupted collection
   cleanup and native artifacts on both architectures. A repeated `prepare` on
   a fixture must not wipe/change a valid volume. No performance conclusions from
   those CI fixtures. AWS execution requires its own owner-approved infrastructure
   plan after all prerequisites are resolved.
