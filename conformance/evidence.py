"""PLAN section 5 records and conservative parsing of published suite verdicts."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path

SOURCE_COMMIT = "f14386e430e14f79cc5e89869d8d36b1ed82f31e"
SUITES = {
    "sts": ("R-VEND-001", 75, 81),
    "signature-coverage": ("R-SIG-001", 52, 53),
    "s3": ("R-S3-001", 28, 29),
    "iceberg": ("R-S3-009", None, None),
}


def validate(record):
    """Small stdlib schema gate; reject missing identity and malformed results."""
    for field in ("candidate", "version", "topology", "configuration"):
        if not isinstance(record.get(field), str) or not record[field]:
            raise ValueError(f"missing {field}")
    if record.get("arch") not in {"amd64", "arm64"}:
        raise ValueError("invalid architecture")
    artifact = record["artifact"]
    if not artifact.get("source") or not re.fullmatch(r"[0-9a-f]{64}", artifact["sha256"]):
        raise ValueError("invalid artifact identity")
    suite = record["suite"]
    if suite["name"] not in SUITES or not re.fullmatch(r"[0-9a-f]{40}", suite["source_commit"]):
        raise ValueError("invalid suite identity")
    run = record["run"]
    if not run.get("repository") or type(run.get("run_id")) is not int or run["run_id"] <= 0:
        raise ValueError("invalid run identity")
    if dt.datetime.fromisoformat(run["date"].replace("Z", "+00:00")).tzinfo is None:
        raise ValueError("run date must include timezone")
    if not record["results"]:
        raise ValueError("empty results")
    seen = set()
    for result in record["results"]:
        if not re.fullmatch(r"[A-Z0-9-]+", result["id"]) or result["id"] in seen:
            raise ValueError("invalid or duplicate assertion ID")
        seen.add(result["id"])
        if not re.fullmatch(r"R-[A-Z0-9]+-\d{3}", result["requirement"]):
            raise ValueError("invalid requirement ID")
        if result["outcome"] not in {"pass", "fail", "not-verified"} or not result["detail"]:
            raise ValueError("invalid assertion outcome")


def verdicts(suite, output, returncode):
    requirement, expected_helper, expected_total = SUITES[suite]
    # Descriptions/response bodies remain private on failure. Only verdicts and
    # stable IDs leave the runner; no raw runtime logs are uploaded or printed.
    results = []
    for index, match in enumerate(re.finditer(r"^(ok|FAIL)(?:\s+|:\s+)(.+)$", output, re.M), 1):
        outcome = "pass" if match[1] == "ok" else "fail"
        identity = hashlib.sha256(match[2].encode()).hexdigest()[:12].upper()
        results.append({"id": f"{suite.upper()}-{identity}-{index:03}",
                        "requirement": requirement, "outcome": outcome,
                        "detail": "published source assertion satisfied" if outcome == "pass"
                        else f"requirement {requirement} not met, see coordinator"})
    helper = re.findall(r"^(\d+) passed, (\d+) failed$", output, re.M)
    counts = {"helper_passed": sum(int(p) for p, _ in helper),
              "helper_failed": sum(int(f) for _, f in helper),
              "total_passed": sum(r["outcome"] == "pass" for r in results),
              "total_failed": sum(r["outcome"] == "fail" for r in results)}
    matches = returncode == 0 and not counts["total_failed"] and not counts["helper_failed"]
    if expected_helper is not None:
        matches = matches and counts["helper_passed"] == expected_helper and len(results) == expected_total
    else:
        matches = matches and "PASS  development Iceberg/S3 round trip" in output
    identity = "FIRST-RUN" if suite == "iceberg" else "BASELINE"
    detail = ("ported, first run: suite completed" if suite == "iceberg" else
              "published assertion counts and suite exit verified")
    results.append({"id": f"{suite.upper()}-{identity}", "requirement": requirement,
                    "outcome": "pass" if matches else "fail",
                    "detail": detail if matches
                    else f"requirement {requirement} not met, see coordinator"})
    return results, counts, matches


def write_record(path, suite, arch, artifact, run_id, results, counts, fixtures=None):
    record = {"candidate": "seaweedfs", "version": "4.57",
              "artifact": artifact, "arch": arch,
              "topology": "single-node standalone" if suite == "iceberg" else "single-node separated roles",
              "configuration": f"conformance/adapters/seaweedfs/{suite}.sh",
              "suite": {"name": suite, "source_commit": SOURCE_COMMIT},
              "run": {"repository": "datopsis/storage-evaluation", "run_id": int(run_id),
                      "date": dt.datetime.now(dt.timezone.utc).isoformat()},
              "results": results, "counts": counts,
              "comparison": {"repository": "datopsis/seaweedfs-ubi", "run_id": 49482362604,
                             "iceberg_in_comparison_run": False}}
    if suite == "iceberg":
        record["comparison"] = {"status": "ported, first run", "run_id": None}
        record["fixtures"] = fixtures or []
    validate(record)
    Path(path).write_text(json.dumps(record, indent=2) + "\n")
