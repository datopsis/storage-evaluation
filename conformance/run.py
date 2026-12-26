#!/usr/bin/env python3
"""Run every suite, retain sanitized evidence, and fail closed on mismatch."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from evidence import SOURCE_COMMIT, SUITES, write_record, verdicts


def main():
    root = Path(__file__).resolve().parent
    output = Path(os.environ["EVIDENCE_DIR"])
    output.mkdir(parents=True, exist_ok=True)
    arch = os.environ["ARCHITECTURE"]
    inspected = output / "image.inspect.json"
    runtime = os.environ.get("CONTAINER_RUNTIME", "podman")
    probe = subprocess.run([runtime, "image", "inspect", os.environ["IMAGE"]], capture_output=True)
    artifact = None
    if probe.returncode == 0:
        inspection = json.loads(probe.stdout)
        image = inspection[0]
        if (image["Architecture"] == arch and
                image["Config"]["Labels"]["org.opencontainers.image.revision"] == SOURCE_COMMIT):
            inspected.write_bytes(probe.stdout)
            artifact = {"source": "https://github.com/datopsis/seaweedfs-ubi/tree/" + SOURCE_COMMIT,
                        "sha256": image["Id"].removeprefix("sha256:"),
                        "digest_kind": "OCI image configuration"}
    fixtures = []
    fixture_specs = [
        ("lakekeeper", "LAKEKEEPER_IMAGE", "LAKEKEEPER_SOURCE_ROOT",
         "9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8", "artifacts/lakekeeper.lock.json"),
        ("postgresql-lakekeeper", "POSTGRES_IMAGE", "POSTGRES_SOURCE_ROOT",
         "9c59a868f2a4c59dd8590dc21f753d06ce3a4b53", f"artifacts/locks/{arch}.json"),
    ]
    fixture_ready = os.environ.get("FIXTURE_OUTCOME") == "success"
    for name, image_env, source_env, revision, lock_name in fixture_specs:
        probe = subprocess.run([runtime, "image", "inspect", os.environ.get(image_env, "missing")],
                               capture_output=True)
        if probe.returncode:
            # Keep built-image identity evidence even if a security gate
            # refused import/admission. It cannot authorize a runtime test.
            probe = subprocess.run(["docker", "image", "inspect", os.environ.get(image_env, "missing")],
                                   capture_output=True)
        if probe.returncode:
            fixture_ready = False
            continue
        image = json.loads(probe.stdout)[0]
        labels = image["Config"]["Labels"]
        lock_sha = hashlib.sha256((Path(os.environ[source_env]) / lock_name).read_bytes()).hexdigest()
        valid = (image["Architecture"] == arch and
                 labels.get("org.opencontainers.image.revision") == revision and
                 labels.get("io.datopsis.artifact-lock.sha256") == lock_sha)
        fixture_ready = fixture_ready and valid
        fixtures.append({"name": name, "source_commit": revision,
                         "source_repository": "datopsis/" + name + "-ubi",
                         "image_digest": "sha256:" + image["Id"].removeprefix("sha256:"), "digest_kind": "OCI image configuration",
                         "artifact_lock_sha256": lock_sha, "arch": arch,
                         "identity_verified": valid,
                         "admission": os.environ.get("FIXTURE_OUTCOME", "not-verified")})
        (output / (name + ".inspect.json")).write_text(json.dumps(image, indent=2) + "\n")
    security = []
    for name in ('seaweedfs', 'lakekeeper', 'postgres'):
        path = Path(os.environ['RUNNER_TEMP']) / 'gate-evidence' / (name + '.json')
        security.append(json.loads(path.read_text()) if path.exists() else
                        {'image': name, 'outcome': 'fail', 'exit_code': None,
                         'blocking_findings': [], 'error': 'gate evidence missing'})
    (output / 'security-gates.json').write_text(json.dumps(security, indent=2) + '\n')
    failures = 0
    summary = [f"# SeaweedFS baseline ({arch})", "", "Comparison: seaweedfs-ubi run 49482362604.", ""]
    for suite, (requirement, _, _) in SUITES.items():
        # A failed build/admission step must never launch a runtime test.
        if (artifact is None or os.environ.get("BUILD_OUTCOME") != "success"
                or (suite == "iceberg" and not fixture_ready)):
            results = [{"id": suite.upper() + "-BLOCKED", "requirement": requirement,
                        "outcome": "not-verified", "detail": "required image admission failed or did not complete"}]
            counts, matched = {}, False
        else:
            env = dict(os.environ, ADAPTER=str(root / "adapters" / "seaweedfs"), PYTHONUNBUFFERED="1")
            # The temporary file is never a workflow artifact. Failure text may
            # contain disclosure-sensitive response details or generated secrets.
            with tempfile.TemporaryFile(mode="w+") as log:
                try:
                    proc = subprocess.run(["bash", str(root / (suite + ".sh"))],
                                          stdout=log, stderr=log, env=env, timeout=1200)
                    code = proc.returncode
                except subprocess.TimeoutExpired:
                    code = 124
                log.seek(0)
                results, counts, matched = verdicts(suite, log.read(), code)
        failures += not matched
        for gate in security:
            results.append({'id': 'PKG-' + gate['image'].upper(), 'requirement': 'R-PKG-004',
                            'outcome': gate['outcome'], 'detail': json.dumps(gate, sort_keys=True)})
        write_record(output / f"{suite}-{arch}.json", suite, arch,
                     artifact or {"source": "source commit " + SOURCE_COMMIT,
                                  "sha256": "0" * 64},
                     os.environ["GITHUB_RUN_ID"], results, counts, fixtures=fixtures)
        label = suite + (" (ported, first run)" if suite == "iceberg" else "")
        line = f"- {label}: {'PASS' if matched else 'NOT VERIFIED / FAIL'}; counts: {json.dumps(counts, sort_keys=True)}"
        print(line, flush=True)
        summary.append(line)
    if any(g['outcome'] == 'fail' for g in security):
        summary.insert(2, '**R-PKG-004 not met. Image scans are evidence; conformance decides job outcome.**')
    summary += ["", "STS expected: 75 helper + 6 shell = 81. Signature: 52 helper + 1 log check.",
                "S3: 28 helper + 1 log check. Iceberg has no published result in the comparison run."]
    (output / "SUMMARY.md").write_text("\n".join(summary) + "\n")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
