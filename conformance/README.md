# Candidate-neutral conformance

This is the phase 2 port of `datopsis/seaweedfs-ubi` at
`f14386e430e14f79cc5e89869d8d36b1ed82f31e` (SeaweedFS 4.57).
[PROVENANCE.md](PROVENANCE.md) records every copied source blob, its SHA-256,
and changes. Python assertion helpers are unchanged except for provenance
headers. Shell wrappers separate deployment from assertions.

## Running and evidence

Run the **Conformance** GitHub Actions workflow on the PR or by manual dispatch.
It uses native `ubuntu-24.04` and `ubuntu-24.04-arm`, no emulation, a read-only
token, SHA-pinned actions, and a 45-minute timeout per architecture. It is
separate from the required `lint` job. Only lightweight checks run locally:

```sh
/usr/bin/python3 -m unittest discover -s tests -v
/usr/bin/python3 scripts/check_docs.py
for file in conformance/*.sh conformance/adapters/seaweedfs/*.sh; do bash -n "$file"; done
```

CI checks out the exact image source and executes its own verified artifact
acquisition and offline build approach. Publisher signature, size, SHA-256,
artifact-lock validation, Go dependency audit, image filesystem, SPDX, Grype,
Trivy, and blocking UBI repository gates remain enabled. Architecture and
source-revision/artifact-lock provenance labels are checked before runtime.
No image is published. There is no new cache.

`run.py` runs all four suites after admission and writes one PLAN section 5
JSON record per suite/architecture plus `SUMMARY.md` into the run artifact
`conformance-<architecture>`. The image inspection is retained alongside them.
Nothing under the run evidence directory belongs in Git. JSON schema checks
are in [evidence.py](evidence.py), exercised by stdlib unittest.

Records retain individual assertion verdicts and helper/shell counts. The
`requirement` field currently names the suite's primary catalogue requirement;
it is not a claim that the suite completely satisfies every mapped requirement.
The catalogue remains the coverage/gap authority. IDs include a description
hash and occurrence number; they identify observed source assertions within
that run, not new catalogue IDs. No scores are assigned in phase 2.

Runtime response text and container log tails can include disclosure-sensitive
information. The runner captures them in temporary files, extracts only
verdicts/counts, and removes them. Failure detail is publicly limited to
`requirement <ID> not met, see coordinator`. Missing image admission produces
`not-verified` records and a failing job; an all-zero artifact hash in those
records explicitly means no admitted image was available. Tests are never
silently skipped or changed to match observed behavior.

## Shared assertions and adapter contract

The four top-level shell suites and `lib/` are shared. They never select
assertions by engine name. Each adapter lives at `adapters/<engine>/` and
provides a file for each suite. `ADAPTER` selects its directory explicitly.
The adapter must create isolated disposable fixtures, expose endpoints and
credentials, and install an EXIT teardown that removes its containers,
networks, volumes, keys, and temporary configuration.

- S3 and signature: `adapter_start`, `adapter_logs`, `PYTHON`, `S3_ENDPOINT`,
  and normalized `config` credentials (`identities`: named principals, each
  with `credentials[0].accessKey` and `secretKey`). Signature also sets `bucket`.
  Each fixture grants exactly the source permission scopes; native IAM syntax
  stays inside the adapter.
- STS: `adapter_start`, `adapter_start_probe`, `adapter_stop_probe`,
  `adapter_start_gateway`, `adapter_restart`, `adapter_rotate`, `adapter_logs`,
  `STS_ENDPOINT`, `PROBE_ENDPOINT`, and `WORK` containing `ca.crt`, normalized
  `s3.json`, `run.json` bucket names, `signing-keys`, and helper `state.json`.
  Mandatory inspection hooks `adapter_default_sts_disabled`,
  `adapter_listener_restriction`, and `adapter_iam_readonly` return success
  only after observing their named property. SeaweedFS checks the original
  process flags and exact listener set; another engine must implement equivalent
  observations. Restart retains the signing key; rotation replaces it.
- Iceberg: `adapter_start_storage` configures and starts isolated storage with
  supplied `ACCESS_KEY`/`SECRET_KEY`, sets host `S3_ENDPOINT`, and participates
  in the shared runtime/network/teardown contract. The shared catalogue and
  engine fixture retains the source semantics. Its internal endpoint uses
  `STORAGE:8333`; adapters must expose that fixture alias/port or provide a
  network translation without changing assertions.

To add an adapter in phase 3, implement these contracts and the same grants,
then extend the runner's candidate metadata and CI selection. Keep every shared
assertion and expected count. Engine-specific inability remains a failure;
any not-applicable designation needs a documented requirement reason and
coordinator approval. RustFS, Garage, Ceph RGW and Versity adapters are not
implemented in this phase.

## Published comparison and unresolved Iceberg fixture

The green source CI run is
[49482362604](https://github.com/datopsis/seaweedfs-ubi/actions/runs/49482362604).
On **both** native architectures its log reports:

- STS: 68 issue + 2 restart + 2 expiry + 3 rotation + 6 shell = **81/81**.
- Signature coverage: **52/52** helper checks, plus one secret-log shell check.
- S3: **28/28** helper checks, plus one secret-log shell check.
- Iceberg: **not executed by that source workflow**. No published Iceberg
  result at this commit was found in the source CI run.

The source Iceberg script requires a prebuilt
`localhost/lakekeeper-ubi9:development` image. It supplies no immutable input
contract for that image. The source documentation records only a historical
local amd64 development result, not a native two-architecture qualification.
This port preserves the script and dependencies, refuses a missing image, and
reports a failing/unverified baseline until the coordinator authorizes a pinned
Lakekeeper fixture. It does not fetch a substitute image or add a build source.

The source version-pins PyIceberg/PyArrow but does not hash-lock transitive
wheels. This limitation is preserved and must not be reported as hermetic
Iceberg qualification. The phase 2 exit criterion remains unmet until all four
suites pass on both architectures. Runtime counts from this port are evidence
only after the PR workflow runs; the source numbers above are comparison data.

## Dependency register

All dependencies below already occur in the pinned source. This port adds no
application dependencies. Build/admission tools run from the untouched pinned
source checkout, with the same pinning method. Existing runner system tools
(Podman, Python, OpenSSL, curl, tar, system package tooling) are reused.

- `actions/checkout` `3d3c42e5aac5ba805825da76410c181273ba90b1` and
  `actions/upload-artifact` `cf430e030ddbb5b0abf93d22962f4752f3646cd9`:
  source `.github/workflows/ci.yml` (checkout already used by this repo).
- `actions/setup-go` `b7ad1dad31e06c5925ef5d2fc7ad053ef454303e`:
  source CI, Go `1.27.1`, `govulncheck@v1.8.0` via Go module proxy/checksum DB.
- `anchore/sbom-action/download-syft`
  `66cbf4bc1f1c0d2edc94016e65bc221b6bb0ad6c`, Syft `v1.51.1`:
  source CI.
- `anchore/scan-action/download-grype`
  `27805bf3b4e84b4a5c980df22ed233c00390a439`, Grype `v0.118.0`:
  source CI.
- `aquasecurity/trivy-action` `ed142fd0673e97e23eac54620cfb913e5ce36c25`,
  Trivy `v0.74.0`: source CI.
- System `python3-dnf` and `python3-rpm`: source CI installs these from the
  runner distribution for the UBI fix-availability gate, without version pins.
- SeaweedFS `4.57`, upstream commit
  `7ccf7edddc94ae5a5a86ba8fa34acefbb8a706e1`: source
  `artifacts/seaweedfs.lock.json`; OCI index
  `sha256:55c9e216e7fec31fe7e9db704ef84e4d4b0ba7ea1f10bd78177b54b77ba605f0`.
  Native manifest/binary SHA-256 and size pins remain in that source lock.
- UBI Minimal
  `sha256:969c614c9128a36df6652a1b2a4e8cd20f3bb8ee0e95b4a2942389d374e82d74`
  and UBI Micro
  `sha256:9a20f9b755ac6d976f5259bc482b244d61afc340fd3b435f4465d5b4c7ba6d50`:
  source `Containerfile`.
- Cosign image
  `sha256:68839b7f13dac5a6744a5d8818e984dd39183374e37855c19e14d623d9bc9037`:
  source `scripts/fetch-artifacts.sh`.
- PostgreSQL `17-alpine`
  `sha256:18cfe3ef5e6815560c98237d6216d1e5119702fb0f3894c8785dd58b8bbe5d73`
  and Python `3.13.7-slim`
  `sha256:5f55cdf0c5d9dc1a415637a5ccc4a9e18663ad203673173b8cda8f8dcacef689`:
  source `tests/iceberg.sh`, used only once the Lakekeeper fixture is available.
- `pyiceberg[s3fs,pyarrow]==0.12.0`, `pyarrow==25.0.1` and their transitive
  dependencies: source `tests/iceberg.sh`; version-only top-level pins, no
  hash-locked wheel file in that source. No packages install locally.
- Lakekeeper local development image: source `tests/iceberg.sh`; **unresolved**
  immutable pin, so this port does not acquire it.

Source artifact downloads already implement three attempts with 1s/2s backoff,
retrying only connection errors/timeouts, 429, and 5xx. OCI pulls retain runtime
size/SHA-256 verification; binary admission independently checks locked size
and SHA-256. CI runs the source's mocked-network `tests/test_download.py`.
The Iceberg fixture pulls its two digest-pinned base images through that same
upstream helper. No new artifact download implementation is introduced.

`replication.sh` and `state-survival.sh` remain pending phase 4. TLS/PQ,
full lakehouse integration, multi-node durability, performance, backup, and
other coverage gaps remain as listed in the requirements catalogue.
