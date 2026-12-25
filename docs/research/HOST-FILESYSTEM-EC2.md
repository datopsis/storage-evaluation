# Host storage requirements and a future EC2 test plan

Desk review **2026-12-25**. **PLAN ONLY**: no AWS/cloud access, instances, runtime,
containers, downloads of candidate artifacts or new CI jobs. Any eventual AWS
work belongs in `datopsis/aws-infrastructure` with separate owner authorization.
Engine pins are inherited from [screening](../SCREENING.md); documentation claims
below are upstream/vendor statements, not qualified behavior.

## Per-engine host boundary

All linked sources reviewed 2026-12-25. “Not found” means this review did not
establish a requirement; it does not mean a feature is absent.

| Engine | Documented layout / filesystem | Persistence and host questions for qualification |
| --- | --- | --- |
| SeaweedFS 4.59 | [Architecture](https://github.com/seaweedfs/seaweedfs/wiki/Architecture): volume files/indexes plus separate master/filer persistence; [platform storage boundary](https://github.com/datopsis/seaweedfs-ubi/blob/f14386e430e14f79cc5e89869d8d36b1ed82f31e/docs/STORAGE.md) | Plan dedicated mounted data directories and independent metadata-backend storage. An exclusive upstream XFS/ext4 recommendation not found; compare both. Packed volume files reduce inode pressure but need vacuum reserve and recoverable indexes |
| RustFS 1.1.0 | [Disk preparation](https://github.com/rustfs/docs.rustfs.com/blob/main/content/en/installation/requirement/disk-preparation.md): independent XFS filesystem per data disk, stable UUID mounts; [pinned EC layout](https://github.com/rustfs/rustfs/blob/6fcef9a75995e4e97ac5c65b07c06ab853b0b8af/docs/architecture/erasure-coding.md) | Match mount paths to actual dedicated devices; prevent missing mount falling back to root. xattrs, io_uring or O_DIRECT as mandatory universal prerequisites not found; trace the exact build/config before asserting them |
| Garage v2.6.0 | [Pinned deployment guidance](https://github.com/deuxfleurs-org/garage/blob/9a4a1a2bdb0641f859f4458ff1e19f00a378e25c/doc/book/cookbook/real-world.md): metadata on SSD, blocks on larger devices; XFS data, ext4 discouraged for inode limits; Btrfs/ZFS metadata or regular snapshots | Upstream documents LMDB unclean-shutdown recovery concerns and architecture-dependent files; SQLite alternative. Test supported metadata snapshots/rebuild, not byte-copying an open DB between CPU architectures |
| Ceph RGW v21.2.2 | [BlueStore devices](https://docs.ceph.com/en/umbrella/rados/configuration/bluestore-config-ref/): raw block device/partition/LV; optional faster block.db and block.wal | No XFS/ext4 underneath BlueStore payload path. BlueFS/RocksDB manage internal metadata; a shared DB device can couple several OSDs. Monitor/RGW persistent paths and replicated index pools still need recovery |

Proposed layouts: SW XFS data plus isolated filer DB/WAL and master state; RustFS
one XFS mount per erasure-set drive; Garage XFS blocks plus checksummed/snapshotted
metadata on faster storage; Ceph one raw OSD device with explicitly mapped DB/WAL.
These are plan choices derived from the cited guidance, not measured optima.
ZFS/Btrfs below every engine would add a second caching/COW layer; test supported
configurations first and distinguish filesystem snapshots from independent backup.

## Semantics that matter

Sources reviewed 2026-12-25: Linux [fsync](https://man7.org/linux/man-pages/man2/fsync.2.html),
[open flags/alignment](https://man7.org/linux/man-pages/man2/open.2.html),
[write-cache control](https://docs.kernel.org/block/writeback_cache_control.html),
[xattrs](https://man7.org/linux/man-pages/man7/xattr.7.html),
[io_uring](https://man7.org/linux/man-pages/man7/io_uring.7.html).

- `fsync`/`fdatasync` synchronize different metadata scopes; directory-entry
  durability may require synchronizing the parent directory. A successful write
  syscall alone is not a durable acknowledgement. Check error propagation too.
- `O_DSYNC` requests data-integrity completion; `O_DIRECT` mainly changes caching
  and alignment. Direct I/O alone is not equivalent to synchronous durability.
  Check supported memory/offset/length alignment for the actual filesystem/kernel.
- FUA and flush must propagate through filesystem, dm, driver and controller.
  A device completion can precede nonvolatile persistence with volatile caches.
  Guest traces prove request issuance, not a physical drive honoring it.
- Record logical/physical sectors, filesystem blocks, EC block size, torn-write
  assumptions and read-modify-write amplification. Do not invent a universal
  4 KiB atomic-write guarantee because a device reports 4 KiB sectors.
- Inodes, directories and per-version metadata scale differently from packed
  blobs. Test byte-full and inode-full conditions, large listing/GC and vacuum
  headroom. Host sparse allocation and compression can invalidate capacity tests.
- Extended attributes have filesystem-specific limits. Mandatory use in the
  four chosen current payload paths is **not found** as a universal requirement;
  do not import legacy Ceph FileStore xattr advice into BlueStore.
- io_uring is an asynchronous submission/completion interface, not a durability
  mode. Require the engine's documented support and kernel/security-policy fit;
  an async completion alone does not prove `fsync` happened.

## EC2 capabilities and limits

**AWS states**, reviewed 2026-12-25:

- [Instance-store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html):
  data normally survives reboot, but not stop/hibernate/terminate; instance store
  cannot be detached and reattached to another instance. A stop tests deliberate
  ephemeral-device loss, not a timed physical power cut.
- [EBS/NVMe](https://docs.aws.amazon.com/ebs/latest/userguide/nvme-ebs-volumes.html):
  Nitro exposes EBS through NVMe; names/order can change. Resolve device identity
  from stable IDs, not `/dev/nvme1n1` guesses. NVMe presentation is not proof it
  is local instance storage.
- [EBS overview](https://docs.aws.amazon.com/ebs/latest/userguide/): ordinary
  single-AZ gp3/io2 and newer multi-AZ volume configurations are distinct products.
  This plan prices **single-AZ** volumes; do not silently substitute multi-AZ
  durability/prices. EBS persists independently of the guest when retained;
  application-consistent backups still need catalog/data coordination.
- [Storage-optimized specifications](https://docs.aws.amazon.com/ec2/latest/instancetypes/so.html):
  i4i is x86_64, i4g is Graviton arm64, both offer local NVMe. Native CPUs exercise
  real ABI/compiler/crypto differences; no emulation. m7i/m7g EBS-only rows below
  isolate network block storage. Nitro is a virtualization/I/O architecture, not
  a user-controlled drive power switch.

EC2 can measure guest recovery, API-level host replacement, device disappearance,
partitions and rebuilds. It cannot expose controlled SATA/NVMe power rails,
disable a remote provider's physical cache, inject reproducible firmware faults,
or independently establish hardware power-loss protection. Even bare-metal EC2
does not grant controlled power-rail access. Alternative plan: owner-authorized
physical lab with documented drive/controller firmware, power-loss protection,
programmable power relay and an external acknowledged-write ledger. An emulator
of dropped/reordered writes is useful software evidence, not physical proof.

## Fault injection catalogue (described only)

Kernel/manual sources reviewed **2026-12-25**; target availability in any future
AMI/kernel is **not verified**. Need approved tools/modules before implementation.

| Mechanism / source | Planned fault and assertion | Evidence boundary |
| --- | --- | --- |
| [dm-flakey](https://docs.kernel.org/admin-guide/device-mapper/dm-flakey.html) | Periodic EIO/dropped writes; acknowledged inventory survives or errors are surfaced | Synthetic block behavior, not actual device cache loss |
| dm-error ([target interface](https://docs.kernel.org/admin-guide/device-mapper/dm-init.html)) | Permanent failing mapping, rebuild from surviving domains | Kernel/module presence unverified |
| [dm-dust](https://docs.kernel.org/admin-guide/device-mapper/dm-dust.html) | Bad-sector reads; detect/repair without returning wrong bytes | Local selected sectors, not a fleet UBER distribution |
| [dm-delay](https://docs.kernel.org/admin-guide/device-mapper/delay.html) | Delay read/write/flush separately; timeouts and repair backlog stay bounded | Does not reproduce every ordering/cache failure |
| [tc netem](https://man7.org/linux/man-pages/man8/tc-netem.8.html) | Delay/loss/reorder and directed partitions; no split-brain commit | Apply in both relevant directions; keep control channel isolated |
| Process kill | Terminate one known component PID at acknowledged-write boundaries; verify exact data and references | Kernel cache remains; distinct from host/power loss |
| [AWS FIS](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html) | Later orchestrated service/instance/network disruptions with stop conditions | AWS states it performs real resource actions; described only, not priced or used here |

## Test matrix and cost arithmetic (future plan only)

Price review **2026-12-25**, Linux shared-tenancy **On-Demand us-east-1**, USD,
no commitments/credits/free tier. Public rate sources:
[m7i/m7g](https://instances.usage.ai/aws/ec2/compare/m7g.xlarge-vs-m7i.xlarge),
[i4i](https://instances.aunomay.com/aws/ec2/i4i.large),
[i4g](https://instances.aunomay.com/aws/ec2/i4g.large) are third-party views of
public AWS price lists, not an authenticated quote; verify rates in the authorized
repo before execution. [AWS EBS rates](https://aws.amazon.com/ebs/features/):
gp3 $.08/GiB-month baseline, io2 $.125/GiB-month + $.065/provisioned IOPS-month
(first tier). EC2 rates/hour used: m7i.xlarge .2016; m7g.xlarge .1632;
i4i.large .1720; i4g.large .1544. These are planning inputs, not price guarantees.

Each row uses **4 h** including setup/verification, 20 GiB gp3 root/node retained
only for those 4 h; 730 h/month planning divisor. Data gp3: 200 GiB/node at
baseline 3000 IOPS/125 MiB/s. io2: 200 GiB + 3000 IOPS/node (IOPS are all billed).
Raw OSD and filesystem tests use alternative formats of disposable devices,
not simultaneous use of the same disk. Costs include compute/root/data only.

| Test / applicable engines | Instance types | Storage / nodes | Native architecture | Estimate per 4 h run x86 / arm |
| --- | --- | --- | --- | --- |
| H1 syscall/ack, small files, inode/full, crash; all engines with supported layouts | m7i.xlarge / m7g.xlarge | Single node, gp3 200 + root20; Ceph raw, other supported FS | amd64 / arm64 separately | $.9028 / $.7492 |
| H2 same assertions with latency/flush variation; all | m7i.xlarge / m7g.xlarge | Single node, io2 200/3000 IOPS + gp3 root20 | amd64 / arm64 | $2.0206 / $1.8670 |
| H3 local NVMe, synthetic faults and rebuild state; all | i4i.large / i4g.large | One local 468 GB SSD + root20; size is not equivalent to EBS row | amd64 / arm64 | $.6968 / $.6264 |
| H4 replicated metadata/data, node removal, partitions; SW/Garage/Ceph | 3 × m7i.xlarge / m7g.xlarge | Three independent guests, gp3 200 + root20 each | Homogeneous amd64 then arm64 | $2.7085 / $2.2477 |
| H5 RS4+2, repair/rebalance and degraded reads; RustFS/Ceph | 6 × m7i.xlarge / m7g.xlarge | Six guests, one gp3 200 + root20 each | Homogeneous amd64 then arm64 | $5.4170 / $4.4954 |
| H6 sealed-volume 10+4, shard loss and rebuild; SW | 14 × m7i.xlarge / m7g.xlarge | Fourteen guests, one gp3 200 + root20 each | Homogeneous amd64 then arm64 | $12.6397 / $10.4893 |

Example H1 x86: `4*.2016 + 4/730*(220*.08) = $.902838356`.
H2 x86: `4*.2016 + 4/730*(200*.125+3000*.065+20*.08) = $2.020646575`.
One execution of every row on both architectures totals **about $44.86**.
A deliberately loose envelope repeating the whole matrix for four engines is
**$179.44**, before exclusions; actual applicability avoids many repeats.
Three/six/fourteen guest rows do not prove distinct physical hosts or racks;
placement across AZs needs explicit later topology/pricing authorization.

Excluded: tax, cross-AZ/region/Internet transfer, public IPv4/NAT, logs/metrics,
snapshots, FIS, artifact retention and stopped-but-retained volumes. Price these
from the final byte/topology/time budget before approval; total all-in cost is
**not found**. No cost is incurred by this document. Multi-AZ EBS premiums are
also excluded. Four-hour bounds are allocated budgets, not measured completion
times; 14-node small-scale functional EC is not a petabyte rebuild benchmark.

For every eventual row: record CPU/kernel/filesystem/mount/firmware-visible IDs,
input pins and topology; maintain an external exact-byte acknowledged inventory;
inject one defined fault; verify objects, table snapshots and authorization after
recovery; retain repair timing/error logs. Native runtime/architecture admission
belongs only to authorized CI/infrastructure work. This desk PR adds no runner,
provisioning code or executable fault command.
