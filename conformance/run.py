#!/usr/bin/env python3
"""Run every suite, retain sanitized evidence, and fail closed on mismatch."""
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
                        "sha256": image["Id"].removeprefix("sha256:")}
    failures = 0
    summary = [f"# SeaweedFS baseline ({arch})", "", "Comparison: seaweedfs-ubi run 49482362604.", ""]
    for suite, (requirement, _, _) in SUITES.items():
        # A failed build/admission step must never launch a runtime test.
        if artifact is None or os.environ.get("BUILD_OUTCOME") != "success":
            results = [{"id": suite.upper() + "-BLOCKED", "requirement": requirement,
                        "outcome": "not-verified", "detail": "image admission did not complete"}]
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
        write_record(output / f"{suite}-{arch}.json", suite, arch,
                     artifact or {"source": "source commit " + SOURCE_COMMIT,
                                  "sha256": "0" * 64},
                     os.environ["GITHUB_RUN_ID"], results, counts)
        line = f"- {suite}: {'PASS' if matched else 'NOT VERIFIED / FAIL'}; counts: {json.dumps(counts, sort_keys=True)}"
        print(line, flush=True)
        summary.append(line)
    summary += ["", "STS expected: 75 helper + 6 shell = 81. Signature: 52 helper + 1 log check.",
                "S3: 28 helper + 1 log check. Iceberg has no published result in the comparison run."]
    (output / "SUMMARY.md").write_text("\n".join(summary) + "\n")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
