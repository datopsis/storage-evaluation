# AWS infrastructure handoff for EC2 performance tests

**Design only, 2026-12-26.** Recipient: the `datopsis/aws-infrastructure` agent,
through the storage-evaluation coordinator. Authority: owner O5 of 2026-12-26,
[recorded here](https://github.com/datopsis/storage-evaluation/blob/89cc548c001a9079cd222a50dedcb881b4f4f504/docs/DECISIONS.md).
**The owner approves the exact costed plan before anything is created.**
This repository never holds AWS credentials and makes no AWS calls. It does not
provision resources, register runners or implement infrastructure. No resource
approval is requested by this PR. All numeric limits here are proposed.

The [benchmark plan](PERF-PLAN.md) defines the cells, exclusions, five-repeat
protocol, cost arithmetic and skip-unchanged contract; the
[Ansible design](ANSIBLE-DESIGN.md) consumes the inventory described below.
Facts about EC2/storage and dated rates are inherited from
[HOST-FILESYSTEM-EC2](research/HOST-FILESYSTEM-EC2.md#ec2-capabilities-and-limits),
reviewed **2026-12-25**. Requirements below are design choices, not verified
availability, quota, performance or physical-host isolation claims.

## Compute, placement and storage request

- Region: us-east-1 for compatibility with dated price inputs. Select **one AZ**
  offering both requested architectures. Availability/capacity/quota: **not found**.
  Use the same AZ and placement strategy for separate homogeneous runs.
- Native **amd64: m7i.xlarge**; native **arm64: m7g.xlarge**, including load and
  gateway hosts. No emulation, burstable substitutions, Spot interruptions or
  mixed-architecture clusters. Same OS release/kernel configuration per arch;
  return actual immutable AMI IDs and package manifest. IDs: **not found** until
  the authorized infrastructure agent resolves them. No auto-updates during runs.
- Exclusive benchmark guests, Linux shared-tenancy On-Demand. The quoted rates
  do not cover Dedicated Hosts/Instances or bare metal. Confirm this satisfies
  the owner; otherwise quote physical tenancy separately. Separate EC2 instance
  IDs do not establish separate physical machines/racks.
- Request a **single-AZ cluster placement group** for each active cell, using the
  same strategy across arches. If unsupported/unavailable, return a blocked plan;
  a changed placement strategy needs a changed manifest and quote. No spanning
  AZs. Placement is a network control, not evidence of distinct failure domains.
- One cell at a time; all instances of that cell use the same architecture and
  instance type. One **separate load-generator guest** per cell. Existing
  infrastructure control plane drives Ansible; no paid controller included.
- Every storage guest: **20 GiB gp3 root + 200 GiB gp3 data**, 3,000 baseline
  IOPS, 125 MiB/s, no paid additions. Gateway/load guests: **20 GiB gp3 root**
  only. Root/data encryption enabled under the infrastructure agent's approved
  default; no application AWS/KMS API permissions. Delete all volumes at expiry.
- No instance-store, io2, multi-AZ EBS, extra DB/WAL disk or snapshots in this
  initial matrix. Those are different keys and costs. Stable volume IDs/serials
  must distinguish root from disposable data; never infer identity from NVMe order.
- Data: XFS baseline for SeaweedFS/RustFS/Garage; Ceph BlueStore consumes its raw
  data device. Garage metadata backend and SeaweedFS filer backend must be frozen
  in the topology manifest. Any metadata services fit on the listed storage
  guests; no unpriced service, hidden external DB or weaker persistence mode.
  Host/data-disk readiness must fail closed if the intended device is absent.

| Retained topology | Storage guests | Gateway guests | Load guests | Total guests | Total gp3 |
| --- | --- | --- | --- | --- | --- |
| SeaweedFS single | 1 | 0 | 1 | 2 | 240 GiB |
| SeaweedFS/Garage/Ceph three-node | 3 | 0 | 1 | 4 | 680 GiB |
| RustFS/Ceph six-node EC | 6 | 0 | 1 | 7 | 1,340 GiB |
| Versity over single SeaweedFS | 1 | 1 | 1 | 3 | 260 GiB |

Three-node rows require independent **guest** storage domains and declared
replication/quorum plus HA metadata placement. Six-node rows propose one fragment
per host, 4+2 data EC; Ceph index/metadata pools stay replicated. Actual RustFS
set geometry, SeaweedFS HA filer backend and Ceph xlarge resource admission are
unresolved, not deployment claims. See the
[pruning and prerequisite matrix](PERF-PLAN.md#matrix-exclusions-and-pruning).
SeaweedFS 14-node sealed EC is deferred, **not requested**. Stop and re-quote if
capacity/resource needs or backend support do not fit; never emulate six hosts
inside one guest or allocate extra hosts without approval.

## Network, identity and access

Private subnet only, **no public IPs**, public endpoints, Internet ingress or NAT
for benchmark traffic. Artifacts/packages must be prestaged using the approved
infrastructure path; no uncontrolled downloads or moving package updates in runs.
Use synthetic data only. Provisioning agent decides **SSM or bastion/private SSH**
access and returns the exact control transport, controller location and cost.
Any paid endpoint/bastion is part of the quote and expiry, not an assumed free
service. Avoid a persistent bastion solely for this campaign.

Security groups: no world ingress; allow benchmark endpoint TLS only from the
load/gateway role groups, and enumerated candidate internal ports only between
storage role groups. Backend/internal ports are inaccessible to load clients.
Gateway can reach only its declared backend. Control-plane ingress, if SSH is
chosen, only from the private controller/bastion group. Supply a reviewed per-role
port map with source/destination role, protocol, port, purpose and expiry;
**actual candidate ports are not found** until configs are pinned. Do not use
unrestricted all-ports rules as the final design. Time sync/DNS/control export
paths must be explicit; block other egress.

**IAM: none on benchmark instances beyond the minimum SSM permissions if SSM is
chosen.** No S3/AWS data access, no cloud credentials in inventory, no teardown
rights on guests. Use distinct short-lived synthetic store credentials injected
at execution, with no authority outside this cell. SSH/SSM access and host keys
remain infrastructure-managed. Collect/delete/export using the infrastructure
controller, never by adding object-store or EC2 permissions to load guests.
The infrastructure agent owns AWS API calls even during W8 replacement faults.

## Cost, lifetime and teardown contract

Use the dated rates in [PERF-PLAN cost model](PERF-PLAN.md#cost-model-dated-inputs-bounds-and-unknowns)
as **planning inputs**, verify before asking the owner. Return quote date,
region/tenancy, SKU/rate sources, per-cell and cumulative instance/GiB-hours,
IOPS/throughput quantities, same-AZ traffic byte ceilings/rates, private access/
endpoint/export/log/artifact/alarm costs and applicable tax. Unknown = **not
found**, not zero. No request for paid snapshots or managed log ingestion.

- Minimum subset: 40 cells, 200 repeats, **$69.1105 compute/EBS**, proposed $25
  unknown-cost reserve => $94.1105 envelope, **$100 cumulative cap**.
- Full retained matrix: 92 cells, 460 repeats, **$184.4285 compute/EBS**, proposed
  $50 reserve => $234.4285 envelope, **$250 cumulative cap including any subset**.
- All-in verified total: **not found**. The reserves are proposed allowances,
  not price evidence. Block approval until every unknown is quoted and fits.
- Cell lifetime including provision, preload, idle, collection and deletion:
  **2 h W1–W7, 4 h W8**; max seven benchmark guests active. Set an absolute
  infrastructure-owned expiry before launch; no automatic lease renewal.
- Set budget notifications at 50/80/100% of the approved cumulative cap and
  report the notification destination to the owner. Alert latency does not make
  an alarm a hard cap. The controller must reserve worst-case cell cost before
  launch, count accrual and cleanup costs, and refuse launches exceeding cap.
- An independent expiry/cleanup reconciler must survive CI/controller failure;
  terminate instances and delete volumes, placement/access resources created
  solely for the cell, temporary identities and all remaining billable resources.
  Ensure root/data delete-on-termination. Stopped guests with retained volumes
  do not satisfy teardown. Do not delete pre-existing shared infrastructure.
- Tag **every taggable resource**: Project=storage-evaluation, Owner (real owner
  identifier supplied externally), Coordinator=thr_fahauxpxyv, CampaignId,
  CellKey, ApprovalId, Repository=datopsis/storage-evaluation, ExpiresAt UTC and
  ManagedBy=aws-infrastructure. Return an equivalent resource ledger for objects
  without tags. No credentials or security finding details in tags.
- Show the teardown dry-run, reconciler ownership, billing ledger/byte guard,
  expiry enforcement and failure recovery to the owner before creation. If this
  cannot be bounded, return blocked. Confirm actual deletion and final usage
  after every cell, including cancelled and failed attempts.

## Artifact and inventory handoff

Proposed host output directory: `/var/lib/storage-evaluation/results/<cell-key>/`.
Controller retrieves files over the approved private control transport, redacts
and checks hashes, and exports to an **access-controlled CI artifact** named
`perf-<cell-key>-<attempt-id>` (or owner-approved equivalent storage). No S3
credentials on guests or in this repo. Exact CI destination/artifact IDs and
retention price: **not found** until infrastructure returns the approved path.
No arbitrary public artifact upload. Seven-day raw retention, <=2 GiB staged logs
and <=1 GiB compressed/redacted export per cell; summaries retain aggregate
histograms/counts/provenance after raw expiry. Export must fit the cell lifetime.
If unavailable, preserve an explicit failed-collection record and tear down on time.

Return **static Ansible YAML inventory**, plus a machine-readable resource/quote
manifest, through an access-controlled artifact; inventory is not committed.
One homogeneous active cell per inventory. Include:

- All hosts grouped as `storage`, `gateway`, `load`, nested under `benchmark`;
  exactly one load host. Stable role names, private IP/DNS and Ansible transport/
  user/Python path plus infrastructure-controlled host-key verification method.
- Campaign/cell/attempt/approval IDs, plan hash, expiry UTC, region/AZ/placement
  group and tenancy, instance ID/type/native architecture, AMI ID, observed kernel
  and CPU platform facts. Return actual facts after creation for drift checks.
- Data/root volume IDs, stable serial/device identity, size, type, IOPS/throughput,
  encryption setting, disposable-device allowlist and expected mount/raw role.
- Candidate/backend immutable digests/config identities, topology membership,
  metadata roles, shard/replica placement, endpoints and TLS names/CA references.
  Credentials are references into approved ephemeral delivery, never values.
- Security-group/port map, control/access/export path, resource ledger, budget
  reservation/verified rate sheet and infrastructure teardown ownership.

Illustrative inventory only; placeholders deliberately prevent execution:

```yaml
all:
  children:
    benchmark:
      vars:
        campaign_id: REQUIRED
        cell_key: REQUIRED_SHA256
        approved_plan_hash: REQUIRED_SHA256
        approval_id: REQUIRED
        expires_at: REQUIRED_UTC
        region: us-east-1
        availability_zone: REQUIRED
        placement_group_id: REQUIRED
        tenancy: default
        native_arch: amd64
        ansible_connection: REQUIRED_PRIVATE_TRANSPORT
        ansible_user: REQUIRED
        ansible_python_interpreter: REQUIRED_ABSOLUTE_PATH
        result_export_ref: REQUIRED_PRIVATE_DESTINATION
      children:
        storage:
          hosts:
            store01:
              ansible_host: REQUIRED_PRIVATE_ADDRESS
              instance_id: REQUIRED
              instance_type: m7i.xlarge
              ami_id: REQUIRED
              expected_kernel: REQUIRED
              root_volume_id: REQUIRED
              data_devices:
                - volume_id: REQUIRED
                  stable_serial: REQUIRED
                  size_gib: 200
                  type: gp3
                  iops: 3000
                  throughput_mib_s: 125
                  disposable: true
        gateway:
          hosts: {}
        load:
          hosts:
            load01:
              ansible_host: REQUIRED_PRIVATE_ADDRESS
              instance_id: REQUIRED
              instance_type: m7i.xlarge
              ami_id: REQUIRED
              expected_kernel: REQUIRED
              root_volume_id: REQUIRED
              data_devices: []
```

Expand all storage hosts for the actual topology; the sketch is not a complete
provisioning manifest. Reject placeholders, mismatched architecture/counts,
missing volume identity, unsafe addresses, expired approvals or unsigned handoff
provenance before destructive host tasks. Infrastructure publishes approved
inventory/plan digests through its authenticated handoff, with no secrets here.
