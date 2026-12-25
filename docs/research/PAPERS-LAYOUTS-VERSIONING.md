# Layouts, versioning and migration: annotated bibliography

Review date: **2026-12-25** for every link and annotation. Papers describe their
publication-era systems, not today's deployed services. Implications are our
engineering analysis, not measured candidate results. Open publisher, institution
and author links only; no PDFs are stored. Documentation is explicitly labelled
and has no invented conference venue. Citation author lists abbreviated with
“et al.” resolve to full author lists at the linked publication.

## Distributed layouts

### GFS

Sanjay Ghemawat, Howard Gobioff and Shun-Tak Leung. **The Google File System**.
SOSP 2003, pp. 29–43. [Author publication/download](https://research.google/pubs/the-google-file-system/).

Large chunks, replicated append-oriented data and a central metadata master fit
Google's original batch workloads. Clients move bytes directly to chunkservers.
Relaxed record-append semantics differ from transactional table commits.
For us: packed volume files reduce per-object host metadata, but master recovery,
acknowledgement semantics and metadata capacity need separate qualification.

### Colossus (public talks, not an open implementation)

Denis Serenyi. **Colossus: Successor to the Google File System**. PDSW-DISCS
keynote, 2017. [Organizer abstract](https://www.pdsw.org/pdsw-discs17/keynote.shtml).
Google Cloud Storage team. **Colossus under the hood: a peek into Google's
scalable storage system**, 2021, with linked Next '20 session.
[Vendor article/talk](https://cloud.google.com/blog/products/storage-data-transfer/a-peek-behind-colossus-googles-file-system).

Google states that distributed metadata, declustered placement and rebalancing
improve scale and resource utilization relative to GFS. Encoding can vary by
workload; the public account is not a complete durability specification.
For us: measure metadata separately and reserve bandwidth for background movement;
do not copy an unspecified proprietary placement algorithm.

### Bigtable

Fay Chang, Jeffrey Dean, Sanjay Ghemawat, Wilson C. Hsieh, Deborah A. Wallach,
Mike Burrows, Tushar Chandra, Andrew Fikes and Robert E. Gruber.
**Bigtable: A Distributed Storage System for Structured Data**. OSDI 2006,
pp. 205–218. [Author publication](https://research.google/pubs/bigtable-a-distributed-storage-system-for-structured-data/).

Sorted row ranges, column families and timestamped cells expose layout choices
while tablets distribute service. Immutable SSTables and compaction exchange
write efficiency for background work. Cell timestamps are not lakehouse snapshots.
For us: filer/catalog indexes need hotspot and compaction tests independently
of bulk object throughput.

### Dynamo

Giuseppe DeCandia, Deniz Hastorun, Madan Jampani, Gunavardhan Kakulapati,
Avinash Lakshman, Alex Pilchin, Swaminathan Sivasubramanian, Peter Vosshall and
Werner Vogels. **Dynamo: Amazon's Highly Available Key-value Store**.
SOSP 2007, pp. 205–220. [Author copy](https://www.amazon.science/publications/dynamo-amazons-highly-available-key-value-store).

Consistent hashing, configurable quorums, version reconciliation and hinted
handoff favor availability. Sloppy quorums and concurrent versions require
application conflict handling. This is not a specification of present-day S3.
For us: availability-oriented metadata cannot silently replace compare-and-swap
publication of a table head.

### Haystack and small-object packing

Doug Beaver, Sanjeev Kumar, Harry C. Li, Jason Sobel and Peter Vajgel.
**Finding a Needle in Haystack: Facebook's Photo Storage**. OSDI 2010,
pp. 47–60. [USENIX open paper/talk](https://www.usenix.org/conference/osdi10/finding-needle-haystack-facebooks-photo-storage).

Packing small immutable blobs into larger files reduces filesystem metadata I/O.
An in-memory index maps names to offsets; deletes leave reclaimable space.
Packing changes the corruption, compaction and recovery unit, not just throughput.
For us: SeaweedFS volume packing deserves index-rebuild, tombstone and interrupted
vacuum tests; host inode count alone is an incomplete capacity measure.

### f4

Subramanian Muralidhar et al. **f4: Facebook's Warm BLOB Storage System**.
OSDI 2014, pp. 383–398. [USENIX](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/muralidhar).

Separates less frequently accessed, mostly immutable blobs from the hot tier.
Erasure coding reduces capacity overhead but increases degraded-read and repair
work. Routing supports migration between tiers without changing clients.
For us: an EC policy needs a temperature threshold, sufficient spare bandwidth
and a measurable conversion backlog; not every small metadata object belongs in EC.

### Tectonic

Satadru Pan et al. **Facebook's Tectonic Filesystem: Efficiency from Exascale**.
FAST 2021, pp. 217–231. [USENIX open paper](https://www.usenix.org/system/files/fast21-pan.pdf).

Disaggregated metadata and shared chunk storage consolidate heterogeneous tenants.
Different workloads use different write/encoding paths, with shared resource pools.
Pooling improves utilization but requires explicit tenant performance isolation.
For us: isolate repair and compaction from interactive metadata traffic and measure
noisy-neighbor behavior rather than assuming quotas provide latency isolation.

### Azure Storage and LRC

Brad Calder et al. **Windows Azure Storage: A Highly Available Cloud Storage
Service with Strong Consistency**. SOSP 2011, pp. 143–157.
[Conference open copy](https://sigops.org/s/conferences/sosp/2011/current/2011-Cascais/printable/11-calder.pdf).

Separates front-end, partition and stream responsibilities; append-oriented
streams and partition ownership provide different scaling/failure boundaries.
The paper's treatment of expected partitions is not a general escape from CAP.
For us: distinguish atomic namespace updates, durable bytes and site replication;
all three must be recovered at a compatible point.

Cheng Huang, Huseyin Simitci, Yikang Xu, Aaron Ogus, Brad Calder, Parikshit
Gopalan, Jin Li and Sergey Yekhanin. **Erasure Coding in Windows Azure Storage**.
USENIX ATC 2012, pp. 15–26. [USENIX](https://www.usenix.org/conference/atc12/technical-sessions/presentation/huang).

Local Reconstruction Codes add local parity groups to reduce common repair reads.
Local and global parity have different failure-pattern coverage; parity count
alone cannot substitute for the code's distance and locality specification.
For us: compare repair bytes, CPU and placement constraints, not just storage ratio;
our simple MDS calculator must not label an LRC profile equivalent without analysis.

### Ceph, CRUSH, RADOS and BlueStore

Sage A. Weil, Scott A. Brandt, Ethan L. Miller, Darrell D. E. Long and Carlos
Maltzahn. **Ceph: A Scalable, High-Performance Distributed File System**.
OSDI 2006, pp. 307–320. [USENIX](https://www.usenix.org/legacy/event/osdi06/tech/full_papers/weil/weil_html/index.html).

Decouples filesystem metadata from object data and distributes object recovery.
Placement groups bound management granularity; clients reach object servers.
For us: RGW is a different front end over RADOS, so CephFS MDS requirements must
not be attributed to RGW. Metadata pools and monitor quorum still matter.

Sage A. Weil, Scott A. Brandt, Ethan L. Miller and Carlos Maltzahn.
**CRUSH: Controlled, Scalable, Decentralized Placement of Replicated Data**.
SC 2006. [Author paper register](https://ceph.io/en/news/publications/).

A deterministic hierarchy-aware function maps objects without a per-object
central location directory. Weight and topology changes remap a subset of data.
For us: configured host/rack rules must be checked against actual placement;
rebalancing load is part of failure recovery, not free capacity expansion.

Sage A. Weil, Andrew W. Leung, Scott A. Brandt and Carlos Maltzahn.
**RADOS: A Scalable, Reliable Storage Service for Petabyte-scale Storage
Clusters**. PDSW 2007. [Author paper register](https://ceph.io/en/news/publications/).

Object servers coordinate replication, failure detection and recovery using a
shared cluster map. Object storage is reusable below file/block/gateway services.
For us: gateway HA does not prove storage quorum HA; track control and data paths
independently during partitions and placement-map changes.

Abutalib Aghayev, Sage Weil, Michael Kuchnik, Mark Nelson, Gregory R. Ganger
and George Amvrosiadis. **File Systems Unfit as Distributed Storage Backends:
Lessons from 10 Years of Ceph Evolution**. SOSP 2019, pp. 353–369,
DOI 10.1145/3341301.3359656.
[Open ACM publication](https://dl.acm.org/doi/10.1145/3341301.3359656).

BlueStore replaces a general filesystem data path with raw-device management.
Local metadata, transactions, checksums and hardware adaptation motivated the
change; it does not show that every object store should bypass filesystems.
For us: benchmark the supported backend and its WAL/DB placement, not an assumed
XFS layer below BlueStore; recovery complexity belongs in the comparison.

### Placement and observed failure patterns

Asaf Cidon, Stephen M. Rumble, Ryan Stutsman, Sachin Katti, John Ousterhout and
Mendel Rosenblum. **Copysets: Reducing the Frequency of Data Loss in Cloud
Storage**. USENIX ATC 2013, pp. 37–48.
[USENIX](https://www.usenix.org/conference/atc13/technical-sessions/presentation/cidon).

Restricts combinations of nodes that jointly contain replicas, reducing the
number of distinct vulnerable combinations. Lower incident frequency may mean
more loss per incident and less recovery parallelism. Expected bytes and event
probability differ. For us: record distinct placement sets and correlated-domain
exposure; replica count is insufficient to predict fleet loss frequency.

Daniel Ford, Francois Labelle, Florentina Popovici, Murray Stokely, Van-Anh
Truong, Luiz Barroso, Carrie Grimes and Sean Quinlan. **Availability in Globally
Distributed Storage Systems**. OSDI 2010, pp. 61–74.
[Author publication](https://research.google/pubs/availability-in-globally-distributed-storage-systems/).

A fleet failure study motivates availability models using observed failure
patterns. Multi-tier infrastructure produces dependence and different outage
scales. For us: independent exponential disk failures are a sensitivity baseline,
not evidence for eleven nines; retain domain-level incidents and repair tails.

## Logs and codes

Mendel Rosenblum and John K. Ousterhout. **The Design and Implementation of a
Log-Structured File System**. ACM TOCS 10(1), 1992, pp. 26–52.
[Institutional author report](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1992/6267.html).

Batches changes into sequential segments and cleans old segments to reclaim space.
Cleaning amplifies writes as utilization rises; crash recovery relies on durable
log/checkpoint boundaries. For us: model free-space reserve and vacuum interference;
append-only payload files still need a safe index/checkpoint protocol.

Patrick O'Neil, Edward Cheng, Dieter Gawlick and Elizabeth O'Neil.
**The Log-Structured Merge-Tree (LSM-tree)**. Acta Informatica 33, 1996,
pp. 351–385, DOI 10.1007/s002360050048.
[Open academic copy](https://db.cs.berkeley.edu/cs286/papers/lsm-acta1996.pdf).

Buffers updates then merges sorted structures to trade reads and background work
for efficient ingestion. Compaction consumes temporary disk and I/O resources.
For us: measure metadata write stalls, read amplification and disk-full recovery;
a fast empty-cluster ingestion result hides steady-state costs.

Lanyue Lu, Thanumalayan Sankaranarayana Pillai, Hariharan Gopalakrishnan,
Andrea C. Arpaci-Dusseau and Remzi H. Arpaci-Dusseau. **WiscKey: Separating
Keys from Values in SSD-conscious Storage**. FAST 2016, pp. 133–148.
[USENIX](https://www.usenix.org/conference/fast16/technical-sessions/presentation/lu).

Leaves keys in the LSM while placing values in a separate log, reducing value
rewrites during compaction. Value garbage collection and ordering/range access
become explicit trade-offs. For us: compare key/value size distributions and
recovery of dangling pointers before selecting a filer metadata backend.

Irving S. Reed and Gustave Solomon. **Polynomial Codes over Certain Finite
Fields**. Journal of SIAM 8(2), 1960, pp. 300–304,
DOI 10.1137/0108018. [Publisher record](https://epubs.siam.org/doi/10.1137/0108018).
Legal open original full text: **not found** in this bounded search; no paywall
bypass or PDF copy. [Open academic RS introduction](https://www.cs.cmu.edu/~guyb/realworld/reedsolomon/reed_solomon_codes.html)
is a secondary explanatory source, not the original article.

Reed–Solomon codes underpin MDS erasure layouts: any k intact fragments out of
k+m reconstruct the data, with erasure locations known. Detection/checksums and
fragment identity remain separate responsibilities. For us: count failure domains
per stripe and verify repair with corrupted fragments, not just missing disks.

Alexandros G. Dimakis, P. Brighten Godfrey, Yunnan Wu, Martin J. Wainwright and
Kannan Ramchandran. **Network Coding for Distributed Storage Systems**.
IEEE Transactions on Information Theory 56(9), 2010, pp. 4539–4551.
[Author preprint](https://arxiv.org/abs/0803.0632).

Regenerating codes expose a storage-versus-repair-bandwidth trade-off by allowing
helpers to send functions of their fragments. Optimality depends on stated
repair assumptions; a theoretical frontier is not a turnkey engine feature.
For us: repair fan-in and network bytes belong beside capacity overhead; do not
credit a candidate without a supported plugin and recovery evidence.

Myna Vajha et al. **Clay Codes: Moulding MDS Codes to Yield an MSR Code**.
FAST 2018, pp. 139–154. [USENIX](https://www.usenix.org/conference/fast18/presentation/vajha).

Combines practical code construction with reduced repair transfer/access.
Subpacketization, helper count and implementation complexity accompany the
bandwidth gain. For us: Ceph plugin availability is a lead, not equivalence to
RS; compare degraded reads and total repair time at the intended stripe size.

## Versioning and table formats

Apache Iceberg community. **Iceberg Table Spec** and **Reliability**.
Living specifications, reviewed 2026-12-25; no conference venue.
[Spec](https://iceberg.apache.org/spec/), [commit model](https://iceberg.apache.org/docs/latest/reliability/).

Immutable data/manifests/metadata describe snapshots; catalog publication controls
which metadata version is current. Optimistic retry handles competing commits,
not arbitrary multi-object atomic updates. For us: test catalog compare-and-swap,
retention and concurrent cleanup; object versioning alone does not implement Iceberg.

Michael Armbrust et al. **Delta Lake: High-Performance ACID Table Storage over
Cloud Object Stores**. PVLDB 13(12), 2020, pp. 3411–3424.
[Author copy](https://people.eecs.berkeley.edu/~matei/papers/2020/vldb_delta_lake.pdf).

A transaction log references immutable columnar files and supports snapshots and
incremental processing. Publication/LogStore assumptions depend on the backend.
For us: separate historical consistency assumptions in the 2020 paper from modern
S3 guarantees; test each chosen engine's commit protocol and retention behavior.

Apache Hudi community. **Timeline** and **Table Types**. Living documentation,
reviewed 2026-12-25. [Timeline](https://hudi.apache.org/docs/timeline/),
[copy-on-write / merge-on-read](https://hudi.apache.org/docs/table_types/).

A timeline tracks table actions; copy-on-write rewrites base files while
merge-on-read defers reconciliation through logs and compaction. Freshness,
read cost and maintenance load differ. For us: reserve background capacity and
verify readers against the exact table type; this is documentation, not a claimed paper.

Michael Armbrust, Ali Ghodsi, Reynold Xin and Matei Zaharia.
**Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing
and Advanced Analytics**. CIDR 2021.
[Open proceedings](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf).

Argues for open formats with transactional metadata and warehouse optimization
above inexpensive storage. Caching and layout indexes can avoid tying compute
to a proprietary store. For us: storage conformance and table optimization are
separate categories; a new engine need not reimplement a query optimizer.

lakeFS maintainers. **Internals / versioning model**. Living design docs,
reviewed 2026-12-25. [Design](https://docs.lakefs.io/understand/model.html).

Branches and immutable commits provide coherent object namespace versions, with
unchanged payloads shared. Reference metadata and backing objects have different
persistence requirements. For us: protect reference and payload retention together;
a zero-copy branch shares the source's failure/deletion domain and is not backup.

Project Nessie community. **Nessie documentation**. Living design/API docs,
reviewed 2026-12-25. [Project documentation](https://projectnessie.org/nessie-latest/).

Versioned catalog references coordinate table content keys and branches without
copying every data object. Catalog history does not retain files that independent
GC deletes. For us: define cross-table commit/recovery scope and keep all catalog
referenced objects reachable through backup and snapshot expiry policies.

Michael Maddox, David Goehring, Aaron J. Elmore, Samuel Madden, Aditya
Parameswaran and Amol Deshpande. **Decibel: The Relational Dataset Branching
System**. PVLDB 9(9), **2016**, pp. 624–635.
[Open publication](https://www.vldb.org/pvldb/vol9/p624-maddox.pdf).

Compares tuple-first, version-first and hybrid physical organizations for branched
relational datasets. Cross-version scans and cheap branching prefer different
layouts. For us: choose version granularity from actual reproducibility/diff
queries; storage-level object history cannot deliver row-level merge semantics.

Silu Huang, Liqi Xu, Jialin Liu, Aaron J. Elmore and Aditya G. Parameswaran.
**OrpheusDB: Bolt-on Versioning for Relational Databases**. PVLDB 10(10),
2017, pp. 1130–1141. [Author preprint](https://arxiv.org/abs/1703.02475).

Adds relational dataset versions above an existing DBMS and partitions version
membership to improve retrieval. Reuses query processing at the cost of extra
version metadata and partition maintenance. For us: assess version lifecycle
and workload before introducing a second dataset-versioning layer beside Iceberg.

## Data handling and migration

Aaron J. Elmore, Sudipto Das, Divyakant Agrawal and Amr El Abbadi.
**Zephyr: Live Migration in Shared Nothing Databases for Elastic Cloud
Platforms**. SIGMOD 2011, pp. 301–312.
[Open academic copy](https://www.cs.albany.edu/~jhh/courses/readings/elmore.sigmod11.migration.pdf).

Coordinates migration while requests continue rather than treating a byte copy
as an atomic cutover. Catch-up state and ownership handoff matter as much as bulk
transfer. For us: copy immutable objects first, reconcile changes, fence writers,
validate references, then switch authority with a bounded rollback window.

Apache Iceberg community. **Spark procedures: snapshot, migrate, add_files**.
Living reference, reviewed 2026-12-25.
[Procedures](https://iceberg.apache.org/docs/latest/spark-procedures/).

`snapshot` imports files while retaining the source; `migrate` replaces a supported
source table registration; neither makes independently edited shared files safe.
Check unsupported types/partitions and name resolution in the exact release.
For us: rehearse rollback and file ownership; zero-copy import must prevent source
cleanup deleting target-referenced files.

### Operational synthesis (analysis from the cited designs)

- Rebalancing changes placement while maintaining the required durable set. Budget
  old and new fragments plus repair traffic; do not delete the last old copy
  before the new domain acknowledges durable bytes and metadata.
- Live format upgrades need a compatibility matrix for old readers/new writers,
  persistent feature flags and downgrade fences. Binary rollback is not proof
  an older binary understands newly written persistent state (see BlueStore).
- Dual-write requires durable retry/reconciliation and a single commit authority;
  shadow-read compares byte digests and table snapshot references without serving
  unvalidated shadow results. Do not use two independently successful PUTs as a
  cross-system transaction (Iceberg commit model / Zephyr).
- Object versus file versus block: objects expose named immutable payloads and
  API metadata, files add namespace/rename/POSIX semantics, blocks expose offsets.
  Layering changes failure units and write amplification (GFS, RADOS, BlueStore).
- Small-file packing reduces inodes/seeks but couples reclamation and corruption
  to larger volumes (Haystack). Keep table logical files independent of physical
  pack offsets; test range reads and index reconstruction after interrupted vacuum.

## Trade-offs (analysis of the cited sources)

| Redundancy | Raw/data ratio | Typical single-fragment repair | Failure coverage / operational cost |
| --- | --- | --- | --- |
| r replicas | r | One intact copy read | r-1 independent lost copies; expensive capacity, simple degraded reads |
| RS(k,m), MDS | (k+m)/k | Often k fragment reads | Any m erasures; CPU/network and stripe/domain constraints |
| LRC | Code-dependent | Local group for common loss; global path otherwise | Must enumerate patterns; extra local parity and placement rules |
| Regenerating / Clay | Code-dependent | Reduced helper transfer under specified conditions | More implementation/subpacketization complexity; qualify supported profile |

| Metadata location | Advantages | Costs / recovery implication |
| --- | --- | --- |
| Transactional DB | Atomic small reference changes, indexes, constraints | Separate HA/backup; database head must not reference missing objects |
| Immutable objects + small head | Cacheable, shareable snapshots; cheap payload sharing | Publication needs CAS/catalog authority; many small reads, GC/reachability |
| Embedded local index | Low local latency, compact packing | Replicate/rebuild index; fsync ordering and shared-domain risk |

| Version layer | Scope | Does not supply |
| --- | --- | --- |
| Storage object versions | Per-key bytes/history | Atomic table or multi-key snapshots; independent backup |
| Dataset gateway (lakeFS) | Object namespace commit/branch | Row-level SQL transaction semantics; separate physical copy |
| Catalog (Nessie/Lakekeeper roles differ) | Table pointers; optional versioned cross-table namespace | Protection from payload GC or site-wide loss |
| Table format (Iceberg/Delta/Hudi) | Coherent file sets and supported row/table changes | Host fsync, byte durability, KMS recovery or tenant IAM |

Not verified: publication-era performance transfer to our hardware, any engine
implementation of these papers, current proprietary internals, and legal open
full text of the original RS paper. No unpublished security findings are claimed.
