# Amazon S3: public architecture and contracts

Review date: **2026-12-25 UTC**. Public documents only. No AWS account, requests
to S3 buckets, credentials, infrastructure or runtime experiments were used.
Every feature below is labelled **AWS states**; none is independently verified
by this evaluation. A peer-reviewed author report is stronger design evidence
than marketing, but is not an independent audit of the current service.
Mappings refer to [the requirement catalogue](../REQUIREMENTS.md).

## Public architecture sources

- **AWS states — James Bornholt, Rajeev Joshi, Vytautas Astrauskas, Brendan Cully,
  Bernhard Kragl, Seth Markle, Kyle Sauri, Drew Schleit, Grant Slatton, Serdar
  Tasiran, Jacob Van Geffen and Andrew Warfield.** *Using Lightweight Formal
  Methods to Validate a Key-Value Storage Node in Amazon S3*. SOSP 2021,
  pp. 836–850, DOI 10.1145/3477132.3483540.
  [Author publication/open download](https://www.amazon.science/publications/using-lightweight-formal-methods-to-validate-a-key-value-storage-node-in-amazon-s3).
  ShardStore stores shards on individual nodes; the surrounding system manages
  redundancy. Its LSM maps shard identities to extent chunks, keeping large
  values outside the tree. Executable reference models, property testing and
  concurrency/crash checking validate selected properties, not all of S3.
  Relevance: R-DUR-002/003/005, R-OPS-001; reference models complement crash tests.
- **AWS states — Andy Warfield.** *Building and operating a pretty big storage
  system called S3*, 2023-07, based on the FAST '23 keynote.
  [Author article](https://www.allthingsdistributed.com/2023/07/building-and-operating-a-pretty-big-storage-system.html).
  Describes API/front-end, namespace, storage and background-service fleets;
  fleet economics, load smoothing and continuous evolution shape the design.
  It is not a complete current quorum/encoding specification.
  Relevance: R-DUR-001/004, R-OPS-005, R-PERF-001/002.
- **AWS states — re:Invent 2023, STG314, Dive deep on Amazon S3.**
  [Official AWS Events session](https://www.youtube.com/watch?v=sYDJYqvNeXU).
  Scope: scale, elasticity, durability operations and performance architecture.
  Full session/timestamp-level technical claims are **not verified** here;
  the published abstract is evidence of scope, not a new quorum guarantee.
- **AWS states — Amazon S3 performance: Architecture, design, and optimization**,
  AWS Events, published 2026-12-13.
  [Official session](https://www.youtube.com/watch?v=5n3xTnWtFpY).
  Abstract covers request partitioning, multipart/range work and Express directory
  buckets. Full recording not reviewed; do not infer algorithms from the title.

## Feature and requirement map

All sources in this table reviewed **2026-12-25**. These are service contracts or
vendor design accounts, not permission to test the real service. No row is an
independently verified pass for S3 or any compatible engine.

| Feature / evidence status | Public statement and boundary | Requirement IDs / implication |
| --- | --- | --- |
| Strong consistency — **AWS states** | [2020-12-01 announcement](https://aws.amazon.com/blogs/aws/amazon-s3-update-strong-read-after-write-consistency/) and [current model](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html): object writes/deletes and reads/listing are strongly consistent; no general multi-key transaction or writer lock | R-S3-001/002/009; table commits still need a catalog protocol |
| ShardStore — **AWS states** | SOSP'21 source above describes selected single-node correctness checks, not total distributed-service verification | R-DUR-002/003/005; test persistent ordering and indexes |
| Regional placement — **AWS states** | [Data protection](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DataDurability.html): named regional classes store across at least three AZs; One Zone classes have a different disaster boundary | R-DUR-001/004; label class and domain explicitly |
| Erasure coding — **AWS states** | [2023 architecture account](https://www.allthingsdistributed.com/2023/07/building-and-operating-a-pretty-big-storage-system.html) discusses erasure-coded redundancy; exact current k,m, stripe placement and write quorum by class **not found** | R-DUR-001; do not reverse-engineer eleven nines into a supposed S3 code |
| Eleven nines — **AWS states** | [S3 FAQ](https://aws.amazon.com/s3/faqs/) states design durability 99.999999999%, using integrity checks, redundant acknowledgement and continuous detection/repair; underlying assumptions are not a published independently reproducible full model | R-DUR-001/003/005; annual design target, not availability or an observed sample rate |
| Express One Zone — **AWS states** | [Directory-bucket high performance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/directory-bucket-high-performance.html): single-AZ class with directory buckets and co-location for latency; permanent AZ loss remains outside multi-AZ protection | R-DUR-001/004, R-PERF-001/002; do not treat as Standard's domain model |
| S3 Tables — **AWS states** | [Tables/buckets](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html): managed Iceberg with automatic maintenance; separate APIs/authorization, not a synonym for storing Iceberg files in an ordinary bucket | R-S3-009, R-OPS-001/004; compare catalog plus maintenance boundary, not only engine |
| Conditional writes — **AWS states** | [Current reference](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html): If-None-Match and If-Match preconditions; current docs list PUT, CompleteMultipartUpload and CopyObject paths. Concurrent changes can require error-specific retries | R-S3-008/009; exact client/header/race closure remains R-S3-010 |
| Checksums — **AWS states** | [Integrity reference](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity.html): CRC64NVME default plus CRC32/C, SHA1/256/512, MD5 and XXHash variants in current documentation. SDK behavior and full-object versus composite multipart checksums differ | R-S3-008, R-DUR-005; pin SDK/header variant; CRC is error detection, not request authentication |
| Object Lock — **AWS states** | [Lock reference](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html): version retention via governance/compliance modes and legal hold; authorization and retention apply to versions. Governance bypass and retention administration need explicit policy | R-OPS-004, R-MSV-001; immutable backup requires a distinct recovery authority |
| CRR/SRR — **AWS states** | [Replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html): asynchronous cross-/same-region object replication; existing objects require the applicable backfill mechanism | R-DUR-001/004, R-OPS-004; replication lag and catalog consistency determine useful RPO |
| RTC — **AWS states** | [Feature page](https://aws.amazon.com/s3/features/replication/) says 99.99% within 15 minutes as design behavior, 99.9% monthly SLA; [user guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-time-control.html) currently says 99.9% within 15 minutes. Preserve this wording difference | R-OPS-003/004; no hard per-object 15-minute RPO promise; monitor late/failed objects |
| STS AssumeRole — **AWS states** | [STS reference](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html): role identity permissions intersect session policy; 900 seconds minimum, role maximum controls normal sessions, role chaining has its own cap | R-VEND-001/002/003/006/009; duration and restrictive scope require candidate tests |
| IAM evaluation — **AWS states** | [Evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) and [principal-specific boundary rules](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html): explicit deny wins; identity/resource policies, session policies, boundaries and organization controls interact | R-VEND-001/003/005/006; see caveat below |
| SigV4 / SigV4a — **AWS states** | [Signing reference](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv.html): V4 uses scoped symmetric signing, V4a asymmetric multi-region signing; payload/streaming/presigned variants have distinct coverage | R-SIG-001–004, R-S3-007; use established SDKs and qualify actual variants |

## Authorization and integrity caveats

**AWS states:** a blanket “all policies intersect” description is wrong. Same-account
resource grants to user ARNs, role ARNs and assumed-role session ARNs have different
implicit-deny/boundary/session-policy behavior. Explicit denies still constrain.
See the [principal-specific IAM rules](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)
(reviewed 2026-12-25). Our platform's restrictive table-vending contract is a
requirement to enforce and test, not a claim that every AWS resource-policy pattern
obeys an unconditional role/session intersection.

**AWS states:** an ETag is not universally a full-object MD5; multipart and encryption
paths change its meaning. Checksum validation, authenticated SigV4 payload coverage
and at-rest scrubbing are separate controls. See [upload checksums](https://docs.aws.amazon.com/AmazonS3/latest/userguide/checking-object-integrity-upload.html)
(reviewed 2026-12-25). Analysis: retain a digest/length inventory of actual table
files when migrating, instead of relying only on ETags.

## What this does and does not establish

**Independently verified:** source publication existence/content as linked, and
local repository documentation checks only. No service behavior, durability,
latency, current production implementation or security enforcement independently
verified. Public materials do not expose a full current S3 storage/metadata
protocol, code parameters per class, physical write-cache behavior, or a complete
failure-rate/correlation dataset. These are **not found**, not guessed.

Engineering implication: use public contracts to design candidate-neutral secure
behavior assertions. Do not assume “S3 compatible” includes Express, Tables,
Object Lock, all checksum algorithms, IAM policy variants or multi-region signing.
