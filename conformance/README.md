# Candidate-neutral conformance

This is the phase 2 port of `datopsis/seaweedfs-ubi` at
`f14386e430e14f79cc5e89869d8d36b1ed82f31e` (SeaweedFS 4.57).
[PROVENANCE.md](PROVENANCE.md) records every copied source blob, its SHA-256,
and changes. Python assertion helpers are unchanged except for provenance
headers. The coordinator-authorized Iceberg runtime lock and database fixture
come from the additional pinned sources listed below. Shell wrappers separate deployment from assertions.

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
Lakekeeper and its PostgreSQL database are built natively from the authorized
source pins using their existing offline build contracts, with provenance,
runtime dependency, scanner and blocking UBI gates retained. Their admitted
Docker images are imported into Podman with image configuration digest equality
checked across runtimes. No image is published and no build cache is added.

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
that run, not new catalogue IDs. No scores are assigned in phase 2. Iceberg records say `ported, first run`,
with no comparison run ID, and include both fixture source commits, resulting
OCI image configuration digests, native architecture, artifact-lock hashes,
and admission status. Configuration digests identify the built images; they
are not registry manifest digests, because these images are never published.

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

## Published comparison and Iceberg first run

The green source CI run is
[49482362604](https://github.com/datopsis/seaweedfs-ubi/actions/runs/49482362604).
On **both** native architectures its log reports:

- STS: 68 issue + 2 restart + 2 expiry + 3 rotation + 6 shell = **81/81**.
- Signature coverage: **52/52** helper checks, plus one secret-log shell check.
- S3: **28/28** helper checks, plus one secret-log shell check.
- Iceberg: **not executed by that source workflow**. No published Iceberg
  result at this commit was found in the source CI run.

The coordinator authorized the same fixture pins used by
`datopsis/lakehouse-integration` commit
`efe9042e359adfb53189a60b6c3cd7b9f0eca804` in `images.lock.json`:

- `datopsis/lakekeeper-ubi` at `9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8`
  (Lakekeeper 0.13.9).
- `datopsis/postgresql-lakekeeper-ubi` at
  `9c59a868f2a4c59dd8590dc21f753d06ce3a4b53` (PostgreSQL 18.7).
- The PyIceberg/PyArrow runtime closure copied from that integration commit's
  hash-locked `requirements.txt`, preserving every selected entry and hash.

The copied PostgreSQL helper and SQL preserve the existing UID 26, secret-file,
read-only root, dropped capabilities, restricted database owner and extension
provisioning checks. The five extension owners remain the database administrator;
Lakekeeper does not receive database superuser rights.

Iceberg is a **new port, first run**, with its own observed counts. It has no
published baseline at the SeaweedFS pin. A first-run failure stays red. The
phase 2 exit criterion requires STS 81/81, signature 52/52 and S3 28 reproduction
on both architectures, plus successful Iceberg first runs. Image admission
failure explicitly blocks runtime proof; a historically green source run does
not override current security gates.

## Dependency register

Dependencies come from the original pinned SeaweedFS source and the explicit
coordinator-authorized Lakekeeper, PostgreSQL and integration sources above.
No pip-tools or other dependency resolver is installed. Build/admission tools
run from untouched pinned source checkouts, with the same pinning method. Existing runner system tools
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
- Python `3.13.7-slim`
  `sha256:5f55cdf0c5d9dc1a415637a5ccc4a9e18663ad203673173b8cda8f8dcacef689`:
  source `tests/iceberg.sh`. The original third-party PostgreSQL 17 image is
  replaced by the authorized organization's PostgreSQL 18.7 source build.
- `docker/setup-buildx-action` `f87e5991a6d7451dcb8d9637bfbc97413f497069`
  and `docker/build-push-action` `c3c9e263c25d99ce0380d002d59b67737d91b0dc`:
  authorized Lakekeeper/PostgreSQL source CI native build approach.
- The parent Syft and Grype actions at the same already-listed commits:
  authorized Lakekeeper/PostgreSQL CI scanner and blocking gate approach.
- Lakekeeper 0.13.9 and PostgreSQL 18.7: authorized source commits above;
  all RPM, archive, source-inventory and base-image hash/signature pins are
  retained in their existing architecture locks. No source lock is edited.
- The 41 Python runtime packages are listed below with exact versions from
  integration `requirements.txt`; [requirements.txt](requirements.txt) retains
  **every** source SHA-256 for each selected package. The machine-readable
  [provenance register](provenance.json) records their versions, entry SHA-256 and hash counts.
  Install uses `pip --require-hashes --only-binary=:all:`. No packages install
  locally and no build-time dependencies are added.

Source artifact downloads already implement three attempts with 1s/2s backoff,
retrying only connection errors/timeouts, 429, and 5xx. OCI pulls retain runtime
size/SHA-256 verification; binary admission independently checks locked size
and SHA-256. CI runs the source's mocked-network `tests/test_download.py`.
The Iceberg fixture pulls its digest-pinned Python image through that same
upstream helper. The Lakekeeper acquisition script has no retries at this pin;
a narrow `curl` transport shim keeps its source and lock untouched, allows
only locked HTTPS artifacts, enforces locked size and SHA-256 atomically on
every completed attempt, and retries only transient errors up to three times
with 1s/2s backoff. Its mocked-network tests cover retry bounds, terminal 4xx,
and size/hash rejection after recovery. PostgreSQL retains its source download
verification and retry tests. Pip uses at most three attempts and hash-required
wheel admission.

`replication.sh` and `state-survival.sh` remain pending phase 4. TLS/PQ,
full lakehouse integration, multi-node durability, performance, backup, and
other coverage gaps remain as listed in the requirements catalogue.

## Python runtime versions

- `aiobotocore==3.10.0`
- `aiohappyeyeballs==2.7.1`
- `aiohttp==3.14.5`
- `aioitertools==0.13.0`
- `aiosignal==1.4.0`
- `annotated-types==0.8.0`
- `attrs==26.1.0`
- `botocore==1.43.117`
- `cachetools==8.0.0`
- `certifi==2026.10.23`
- `charset-normalizer==3.5.2`
- `click==8.5.1`
- `frozenlist==1.8.0`
- `fsspec==2026.9.0`
- `idna==3.20`
- `jmespath==1.1.0`
- `markdown-it-py==4.3.0`
- `mdurl==0.1.2`
- `mmh3==5.3.1`
- `multidict==7.2.1`
- `propcache==0.5.4`
- `pyarrow==25.0.1`
- `pydantic==2.14.3`
- `pydantic-core==2.50.4`
- `pygments==2.21.0`
- `pyiceberg==0.12.0`
- `pyparsing==3.3.3`
- `pyroaring==1.2.0`
- `python-dateutil==2.9.0.post0`
- `requests==2.34.2`
- `rich==15.0.0`
- `s3fs==2026.9.0`
- `six==1.17.0`
- `strictyaml==1.7.3`
- `tenacity==9.2.1`
- `typing-extensions==4.16.0`
- `typing-inspection==0.4.5`
- `urllib3==2.8.0`
- `wrapt==2.5.2`
- `yarl==1.25.1`
- `zstandard==0.25.0`

## Owner decision: scan evidence (2026-12-26)

Image scans and source gates now provide evidence rather than admission in this
repository. Every source gate executes unchanged; `capture_gate.py` explicitly
captures its exit code and blocking findings (scanner, ID, package, installed
version and reason). Each suite record contains R-PKG-004 results, and a failed
gate prominently marks the job summary `R-PKG-004 not met`. The disposable
runner continues to the shared conformance assertions, which decide the job
outcome. Source pins, image identity checks and assertions remain unchanged.
This dated owner decision supersedes the earlier admission-blocking descriptions
above; historical run reports retain their original meaning.
