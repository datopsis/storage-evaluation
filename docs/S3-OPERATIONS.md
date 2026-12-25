# S3 operations: evidence boundary and source inventory

Reviewed 2026-12-25. **The exact on-wire operation list is not measured by the
retained evidence.** A partial relay trace is **measured** below; the broader client inventory is
**from source, not measured**.
Neither is a complete workload trace. Do not claim that every source-listed
call occurred, that no other call occurred, or that an unobserved operation is
unnecessary. K5 remains provisional.
No runtime work or harness changes were performed.

## Runs and artifacts inspected

The workflow display name is `Lakehouse integration`; `Integration` is its
aggregate required job, not the workflow's name. The latest successful main
run returned by `gh run list --workflow 414164478 --branch main --status success`
was [50837847006](https://github.com/datopsis/lakehouse-integration/actions/runs/50837847006),
created 2026-12-21T15:46:25Z, attempt 1, commit
`ed2d640086cac918df65b289032132c161a189b7`. Its `Integration (amd64)`,
`Integration (arm64)` and aggregate `Integration` jobs succeeded.
See the [pinned workflow](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/.github/workflows/integration.yml).

Commands used (read-only; downloaded CI evidence, no candidate packages):

```sh
gh run view 50837847006 -R datopsis/lakehouse-integration --log
gh api repos/datopsis/lakehouse-integration/actions/runs/50837847006/artifacts
gh run download 50837847006 -R datopsis/lakehouse-integration -D /tmp/storage-phase1/run-50837847006
gh run view 51554759218 -R datopsis/lakehouse-integration --log
gh run download 51554759218 -R datopsis/lakehouse-integration -D /tmp/storage-phase1/run-51554759218
```

The [artifact API manifest](https://api.github.com/repos/datopsis/lakehouse-integration/actions/runs/50837847006/artifacts)
reported two non-expired evidence archives:

| Artifact / ID | Bytes | API-reported archive SHA-256 |
| --- | --- | --- |
| lakehouse-amd64-50837847006-1 / 17456103000 | 2307246 | 68a75c8cdcc4ddbe1b42fc1bf5d1e5ae582207cea133665021fac1005b389bdd |
| lakehouse-arm64-50837847006-1 / 17454434848 | 2327421 | 330d44469a0f447a110ca9f17a9b57f2b64b2ccf2ae6518fb31d4f517f24c783 |

`gh run download` extracted them; the archive digests above are metadata, not
independent rehashes of retained ZIP files. In both archives inspected:

- `sanitized/results.json` contains test outcomes and application evidence.
- `sanitized/services.log` contains service diagnostics plus HTTP records for
  catalog, Trino and Sail ingress. Those records describe catalog REST, SQL and
  Spark Connect calls. S3 requests are instead present in `tls-relay.log`.
- `t13/c1-c8/s3.log.json` contains SeaweedFS startup/diagnostic log text in a JSON
  wrapper. It is not an S3 access/audit record stream.
- `sanitized/sail-s3-identities.log` contains fixture identity configuration
  diagnostics, not an operation trace.
- `sanitized/tls-relay.log` records a **partial S3 request stream** from the
  certificate test relay: port, source IP, method, request target and status;
  no headers or bodies. It must not be confused with the complete workload.
- `sanitized/builds.json` and `sanitized/python-packages.txt` identify builds and
  installed client versions. They do not identify calls or request headers.

Additional latest successful main
[T13 run 51554759218](https://github.com/datopsis/lakehouse-integration/actions/runs/51554759218)
(2026-12-24T09:22:54Z; same source commit; both native architectures) was read,
including `t13/whole-stack/s3.log.json` and `results.json` in both artifacts.
These also lack a complete per-operation S3 audit stream. Phase-D source and
checked-in evidence are useful for credential paths, not an on-wire inventory.
These observations concern the downloaded files; they do not claim that
SeaweedFS cannot emit an audit stream.

## Measured subset: TLS relay requests

Source: `sanitized/tls-relay.log` in each Integration artifact above, together
with `sanitized/results.json` → `TLS_certificate_negatives.value.rows`.
The [relay log format and lifecycle](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/integration/tls_checks.py)
show this observer is used for certificate-control probes, then removed. It is
not installed for the full table lifecycle, maintenance, crash and T13 workload.

Extract only complete access records matching
`^8333 <peer> "<METHOD> <target> HTTP/<version>" <status>$`;
exclude nginx diagnostics that merely mention port 8333. There are **348 such
records per architecture**. Do not deduplicate: repeated valid controls are
real repeated requests, not unique workload actions. Every record has a
`/warehouse/<key>` or `/warehouse?...` request target (path-style form).
Host, headers, body and exact signing mode are not logged.

| Resolved operation from request target | amd64 | arm64 | Response statuses per architecture | Client attribution / header evidence |
| --- | --- | --- | --- | --- |
| GetObject | 284 | 284 | 68 × 200; 216 × 206 | Multiple probe clients; exact per-client operation join not retained. Partial content is measured; actual Range/conditional/checksum headers not found. |
| HeadObject | 44 | 44 | 44 × 200 | Exact client join not found; no request headers retained. |
| ListObjectsV2 | 12 | 12 | 12 × 200 | `list-type=2` measured; four targets each have query-name sets `encoding-type,list-type,max-keys`, `list-type,prefix`, `list-type,max-keys,prefix`. No continuation token or delimiter observed in this subset. |
| PutObject | 4 | 4 | 4 × 200 | Explicit query `x-id=PutObject`; checksum, Content-MD5, conditional and streaming-signing headers not found. |
| DeleteObject | 4 | 4 | 4 × 204 | Explicit query `x-id=DeleteObject`; request headers not found. |

For the four GET requests carrying `x-id=GetObject`, the status is 206;
they are included in the 284 GetObject count. The other 280 GET object targets
have no query. This parser resolves HTTP operations from target shape and
explicit operation selectors; it cannot infer a PUT copy operation from
`x-amz-copy-source` because headers were not retained. Here each PUT has an
explicit `x-id=PutObject` selector. No CopyObject, DeleteObjects, multipart,
HeadBucket or CreateBucket request is observed in this limited trace. That is
not evidence of their absence elsewhere in the integration run.

The same results JSON separately attributes **S3-edge valid-control request
counts** to clients, without retaining the corresponding per-request records:

| Named S3 probe edge | Valid controls | Requests per control | Total per architecture |
| --- | --- | --- | --- |
| pyarrow→s3 | 4 | 22 | 88 |
| botocore→s3 | 4 | 1 | 4 |
| trino-s3→s3 | 4 | 10 | 40 |
| sail-object-store→s3 | 4 | 24 | 96 |
| lakekeeper-s3→s3 | 4 | 6 | 24 |

These named S3 controls total **252**, while the relay stream totals **348**.
Other edge probes also traverse S3; the retained summary does not join each
HTTP record to an edge/phase. Do not assign the remaining 96 records to a
client by guessing Docker IP allocation or by subtraction. Per-operation
client attribution remains not found. The source-derived client table below
provides possible callers, not an invented measured join.

Extracted-file SHA-256 (independently hashed locally, unlike archive metadata):

- amd64 `sanitized/tls-relay.log`:
  `6c84dd372a7d2be4e8911f38c76e083ded310c9927e88d415714e5468fb3ac7d`.
- arm64 `sanitized/tls-relay.log`:
  `ee36c16eed9b8059aa043405fddfdd725b50d35b2635c57e1b81321bd99d9199`.

Reproduce the counts after the `gh run download` commands above (standard
library text processing only, no network/runtime evaluation):

```python
from collections import Counter
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

root = Path("/tmp/storage-phase1/run-50837847006")
pattern = re.compile(r'^8333 \S+ "([A-Z]+) (\S+) HTTP/[0-9.]+" (\d{3})$')
for path in sorted(root.rglob("tls-relay.log")):
    counts = Counter()
    for line in path.read_text().splitlines():
        match = pattern.fullmatch(line)
        if match is None:
            continue
        method, target, status = match.groups()
        url = urlsplit(target)
        query = parse_qs(url.query, keep_blank_values=True)
        if method == "GET" and query.get("list-type") == ["2"]:
            operation = "ListObjectsV2"
        elif query.get("x-id") in (["PutObject"], ["GetObject"], ["DeleteObject"]):
            operation = query["x-id"][0]
        elif method == "GET" and not query and url.path.startswith("/warehouse/"):
            operation = "GetObject"
        elif method == "HEAD" and not query and url.path.startswith("/warehouse/"):
            operation = "HeadObject"
        else:
            raise ValueError("Unclassified S3 request; review before reporting")
        counts[operation, status] += 1
    print(path.parent.parent.name, sum(counts.values()), sorted(counts.items()))
```

## Pinned clients and configuration

The source of package versions is the artifacts' build labels and package list,
corroborated by the [integration image lock](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/images.lock.json)
and [Python lock](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/requirements.txt).
The integration store is **SeaweedFS 4.57**, not the latest upstream 4.59 used
in [screening](SCREENING.md). Evidence is not transferred between versions.

| Client | Version / upstream commit inspected | Locked wrapper or dependency |
| --- | --- | --- |
| PyIceberg | 0.12.0 / 75396614a5f093cf24e93c7d916ee2cda0bdf44e | PyArrowFileIO uses pyarrow 25.0.1; T9 additionally uses FsspecFileIO |
| Arrow C++ S3 | 25.0.1 / beccec0d0c451b7aa3e4530416ac431b3c035c69 | Python wheel was installed in CI; source does not establish all wheel build flags |
| Trino | 484 / e2d50bb733e193607c44be84ad80ce2430ba1d01 | datopsis/trino-ubi c6911ea766a3d844c87113bd909d7bc3bec5387e |
| Sail | 0.7.3 / ac4690078021cf2a5402dc5c7b38a886f1916c73 | datopsis/sail-ubi e96e068f926b8fecb3939e953389685ee4780032 |
| Sail object_store | 0.13.2 / 7a65b75b0d26fd8a282999462cb7030fb85fdcc3 | Cargo.lock checksum 622acbc9100d3c10e2ee15804b0caa40e55c933d5aa53814cd520805b7958a49 |
| Lakekeeper | 0.13.9 / a8e013b30e99e5a184486fe166c3ffb3781a7c36 | datopsis/lakekeeper-ubi 9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8 |

Wrapper version pins: [trino-ubi lock](https://github.com/datopsis/trino-ubi/blob/c6911ea766a3d844c87113bd909d7bc3bec5387e/artifacts/trino.lock.json), [sail-ubi lock](https://github.com/datopsis/sail-ubi/blob/e96e068f926b8fecb3939e953389685ee4780032/artifacts/sail.lock.json), [lakekeeper-ubi lock](https://github.com/datopsis/lakekeeper-ubi/blob/9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8/artifacts/lakekeeper.lock.json).
Sail dependency: [pinned Cargo.lock](https://github.com/lakehq/sail/blob/ac4690078021cf2a5402dc5c7b38a886f1916c73/Cargo.lock).

## Source references

Each abbreviation in the operation inventory links to immutable source here.
“Available” means a code path exists, not that the run took it. H/HM are harness
clients and must not be attributed to an engine. P delegates to A; S delegates
to O. T9 F delegates to s3fs/aiobotocore (installed aiobotocore 3.10.0,
botocore 1.43.117). Their complete generated SDK request paths were not traced;
T9 operations/headers beyond the explicit harness calls are **not found**.

- [P: PyArrowFileIO](https://github.com/apache/iceberg-python/blob/75396614a5f093cf24e93c7d916ee2cda0bdf44e/pyiceberg/io/pyarrow.py).
- [F: FsspecFileIO](https://github.com/apache/iceberg-python/blob/75396614a5f093cf24e93c7d916ee2cda0bdf44e/pyiceberg/io/fsspec.py).
- [A: Arrow S3 implementation](https://github.com/apache/arrow/blob/beccec0d0c451b7aa3e4530416ac431b3c035c69/cpp/src/arrow/filesystem/s3fs.cc).
- [TI: Trino Range reads](https://github.com/trinodb/trino/blob/e2d50bb733e193607c44be84ad80ce2430ba1d01/lib/trino-filesystem-s3/src/main/java/io/trino/filesystem/s3/S3Input.java).
- [TH: Trino object metadata](https://github.com/trinodb/trino/blob/e2d50bb733e193607c44be84ad80ce2430ba1d01/lib/trino-filesystem-s3/src/main/java/io/trino/filesystem/s3/S3InputFile.java).
- [TF: Trino listing and deletion](https://github.com/trinodb/trino/blob/e2d50bb733e193607c44be84ad80ce2430ba1d01/lib/trino-filesystem-s3/src/main/java/io/trino/filesystem/s3/S3FileSystem.java).
- [TO: Trino writes](https://github.com/trinodb/trino/blob/e2d50bb733e193607c44be84ad80ce2430ba1d01/lib/trino-filesystem-s3/src/main/java/io/trino/filesystem/s3/S3OutputStream.java).
- [TC: Trino checksum defaults](https://github.com/trinodb/trino/blob/e2d50bb733e193607c44be84ad80ce2430ba1d01/lib/trino-filesystem-s3/src/main/java/io/trino/filesystem/s3/S3FileSystemConfig.java).
- [TL: Trino SDK/signing configuration](https://github.com/trinodb/trino/blob/e2d50bb733e193607c44be84ad80ce2430ba1d01/lib/trino-filesystem-s3/src/main/java/io/trino/filesystem/s3/S3FileSystemLoader.java).
- [S: Sail Iceberg scan object store](https://github.com/lakehq/sail/blob/ac4690078021cf2a5402dc5c7b38a886f1916c73/crates/sail-iceberg/src/datasource/scan/planning.rs).
- [O: object_store S3 requests](https://github.com/apache/arrow-rs-object-store/blob/7a65b75b0d26fd8a282999462cb7030fb85fdcc3/src/aws/client.rs).
- [OB: object_store addressing/configuration](https://github.com/apache/arrow-rs-object-store/blob/7a65b75b0d26fd8a282999462cb7030fb85fdcc3/src/aws/builder.rs).
- [K: Lakekeeper S3 storage](https://github.com/lakekeeper/lakekeeper/blob/a8e013b30e99e5a184486fe166c3ffb3781a7c36/crates/io/src/s3/s3_storage.rs).
- [KS: Lakekeeper profile and STS](https://github.com/lakekeeper/lakekeeper/blob/a8e013b30e99e5a184486fe166c3ffb3781a7c36/crates/lakekeeper/src/service/storage/s3.rs).
- [H: harness probe](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/integration/probe.py).
- [HM: maintenance fixture](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/integration/maintenance.py).
- [HS: Sail fixture](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/integration/sail_probe.py).

## Operation inventory — from source, not measured

Occurrence outside the partial relay subset is **not found**; this table
describes source availability, not measured workload demand. All rows use addressing
profile **PATH** below unless specifically marked unknown. Signature/header
profile **AUTH** applies to authenticated requests, plus the operation-specific
fields listed. Wire header values, SDK-added checksums and payload signing mode
are not found unless explicitly described as source behavior.

| Operation | Client source paths available | Headers/query fields that matter, from source | Addressing |
| --- | --- | --- | --- |
| GetObject | P→A; Trino TI/TH; Sail S→O; Lakekeeper K | AUTH; `Range: bytes=…` in A/TI/K and object_store read options; Lakekeeper chunked reads set `If-Match` when an ETag is available. Full reads are also available. | PATH |
| HeadObject | P→A; Trino TH; Sail O metadata path; Lakekeeper K; harness H `location` | AUTH; object length/ETag; SSE-C headers only when configured (not established for the run). | PATH |
| PutObject | P→A; Trino TO; Sail O; Lakekeeper K; harness HM orphan object | AUTH; content length/type; Trino `If-None-Match: *` for exclusive create; K supplies content type. Checksum choice depends on SDK/profile. | PATH |
| DeleteObject | P→A; Trino TF; Sail O; Lakekeeper K | AUTH; key and optional version context; ordinary delete has no XML body. | PATH |
| DeleteObjects | A directory-delete helper; Trino TF; Sail O batch-delete helper; Lakekeeper K batch-delete helper | AUTH; XML body with every key. O explicitly computes `Content-MD5`; Trino sets configured checksum algorithm. Exact SDK-selected checksum/MD5 in the run is not found. | PATH |
| ListObjectsV2 | A directory/list helper; Trino TF; Sail O; Lakekeeper K; harness H and HM | AUTH; `list-type=2`, prefix/delimiter and continuation token as applicable to each helper. H/HM paginate; no measured page count. | PATH |
| CopyObject | A copy helper; Sail O copy helper | AUTH; `x-amz-copy-source`; O has conditional-copy options. No direct call found in the inspected Trino filesystem or Lakekeeper storage file. Occurrence in Iceberg workload not found. | PATH |
| CreateMultipartUpload | P→A output stream; Trino TO; Sail O; Lakekeeper K | AUTH; `?uploads`; content type and selected checksum algorithm. Threshold-dependent source path. | PATH |
| UploadPart | P→A; Trino TO; Sail O; Lakekeeper K | AUTH; `uploadId`, `partNumber`; length; per-part checksum when configured. Multipart is distinct from HTTP aws-chunked streaming signing. | PATH |
| CompleteMultipartUpload | P→A; Trino TO; Sail O; Lakekeeper K | AUTH; `uploadId`; XML part numbers/ETags/checksums; Trino propagates selected part checksum values. | PATH |
| AbortMultipartUpload | P→A error cleanup; Trino TO cleanup; Sail O; Lakekeeper K | AUTH; `uploadId`. Source cleanup paths do not establish that an abort occurred. | PATH |
| ListParts | Not found in the inspected A, Trino filesystem, O and K request paths | AUTH plus `uploadId`/pagination would matter if used; actual client/header behavior not found. This remains a planned conformance operation, not measured demand. | Not found |
| UploadPartCopy | Sail O supports copy part payload | AUTH; `x-amz-copy-source`, upload ID/part number; source range if selected. No occurrence evidence. | PATH |
| HeadBucket | A bucket/region/existence helpers | AUTH. Automatic endpoint/region resolution can depend on Arrow SDK build/config; invocation in the run not found. | PATH |
| CreateBucket | A directory creation supports it when allowed | AUTH and optional location-constraint XML. Harness H provisions `warehouse` via `weed shell s3.bucket.create`, which is not proof of an S3 CreateBucket call. | PATH |
| DeleteBucket | A directory-delete helper | AUTH. No evidence Iceberg engines exercise this helper in the run. | PATH |
| AssumeRole (STS, not an S3 operation) | Lakekeeper KS | SigV4 service `sts`; form `Action`, `RoleArn`, `RoleSessionName`, `Policy`, `DurationSeconds`; response temporary token used in AUTH. 900 s configured by the vended profile. | Separate configured STS endpoint; no bucket addressing |

This is a conservative source inventory, not a complete call graph of every
transitive SDK. In particular ListParts, CopyObject and bucket-management calls
must not become “measured Iceberg requirements” merely because PLAN lists them.
They stay in the conformance scope until capture resolves actual usage.

### PATH: addressing evidence

H explicitly builds botocore with path-style access. The integration PyIceberg
catalog properties request `s3.path-style-access=true`; PyArrow's actual
configuration is controlled by P. Lakekeeper stores
`path-style-access: true`; Trino's generated catalog enables path-style.
Sail fixture properties point to the same `https://s3:8333` endpoint. These are
configuration/source observations, not captured HTTP Host/URI observations.
The partial relay subset has path-style request targets; its Host is not
retained. No virtual-host traffic was measured. O can select virtual-host style; OB and
TL show the selection mechanisms. Per-call Host/URI remains not found.
See H, P, KS, TL and
[phase-D engine properties](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/integration/phase_d2.py).

### AUTH: signatures, conditional and checksum evidence

- Session requests must carry `x-amz-security-token`; permanent-key fixture
  calls do not imply a token. Never retain its value. H selects SigV4 except
  deliberately anonymous negative probes; KS vends temporary credentials.
- P→A uses the C++ S3 SDK, not botocore. TL configures the Java SDK's SigV4,
  chunked-encoding and signer choices. TC defaults the checksum algorithm to
  `DEFAULT`; TL also sets `WHEN_REQUIRED` and installs `LegacyMd5Plugin`.
  No evidence fixes one checksum algorithm or one streaming-signature marker
  across all clients.
- TI and K explicitly construct Range requests. K's parallel reads can bind
  them to an ETag with `If-Match`. TO adds `If-None-Match: *` for exclusive
  creates. Whether those branches ran is not found.
- O supplies Content-MD5 on DeleteObjects, and optional SHA-256 checksums on
  uploads. A, Java SDK, Rust SDK and botocore may add their own headers; the
  actual `Content-MD5`, `x-amz-checksum-*`, `x-amz-sdk-checksum-algorithm`,
  `Content-Encoding`, `x-amz-decoded-content-length`, `x-amz-trailer` and
  `x-amz-content-sha256` values are not retained in the run's evidence.
- No inspected log establishes `STREAMING-AWS4-HMAC-SHA256-PAYLOAD`, signed
  trailers, or unsigned-payload prevalence. Supporting source options is not
  proof of the wire mode. The signature-coverage suite remains a separate Gate.

Sources: A, H, K, KS, O, TC, TI, TL and TO above. Checksums, payload signing and
conditional requests must be measured per client/operation; no global default
has been inferred from an SDK brand.

## Smallest proposed measurement change (not implemented)

Extend the **existing** lakehouse-integration harness, not this repo's CI:

1. Enable the pinned SeaweedFS S3 audit/access facility if it records a resolved
   operation and safe request metadata. First inspect its format and coverage;
   its suitability for this purpose is not verified here. Otherwise extend the
   existing TLS mutation relay: retain it for the ordinary workload and extend
   its current nginx access-log format with safe fields derived through maps.
   This reuses the existing image/configuration and adds no dependency or job.
   It must preserve Host, URI, body bytes and signing headers exactly and add
   no signed fields. Observe at the relay's decrypted boundary and forward
   over verified TLS; do not disable TLS verification or introduce an HTTP
   downgrade.
2. Whitelist only: run/architecture/test phase, client identity label, resolved
   operation, HTTP method, addressing style, status, Range presence/value,
   conditional-header presence, checksum header names, payload signing marker,
   Content-Encoding, decoded length and trailer **names**. Derive operation
   before discarding query/body; `POST ?delete` must be distinguishable from
   multipart completion. Do not store bodies, raw URLs, Authorization,
   credentials, tokens, presigned query values or session policy contents.
3. Attribute traffic using fixture phase and the existing separate client
   identities or observer-side connection labels. Catalog, engine and harness
   probes can overlap, so User-Agent alone is insufficient. If needed, assign
   distinct test credentials per client without changing their authority.
4. Add the sanitized JSONL plus a per-client/operation/header-count summary to
   the current artifact upload. Measure both native architectures in the
   existing Integration/T13 jobs, with the image lock and Python lock hashes.
   Assert that the observer sees a known harness request, and that no request
   records were dropped; retain explicit unknown attribution rather than guess.

The existing
[TLS mutation-relay fixture](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/integration/tls_checks.py) and [artifact upload](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/.github/workflows/integration.yml)
are the starting points. A format-only audit toggle may be smaller than a relay
change; this proposal does not promise the upstream logger already captures
all required headers. No new dependency, job, image, or runtime was added.

## Outstanding evidence

The full-workload operation set, per-operation client counts, header variants,
virtual-host behavior and signing modes remain **not verified**. The five
operations above are measured only for the TLS-relay subset. The owner can
confirm the desk shortlist now, but K5 and R-S3-010 cannot be closed until the
existing harness retains the proposed observation. Phase 2 should port the
approved S3 scope without deleting unmeasured operations.
