"""Exercise the evidence schema and guard against false baseline passes."""
import copy
import importlib.util
from pathlib import Path
import unittest

MODULE = Path(__file__).resolve().parents[1] / "conformance" / "evidence.py"
spec = importlib.util.spec_from_file_location("evidence", MODULE)
evidence = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evidence)


class EvidenceTests(unittest.TestCase):
    def record(self):
        return {"candidate": "seaweedfs", "version": "4.57",
                "artifact": {"source": "source", "sha256": "a" * 64},
                "arch": "amd64", "topology": "single-node", "configuration": "adapter.sh",
                "suite": {"name": "sts", "source_commit": "f" * 40},
                "run": {"repository": "datopsis/storage-evaluation", "run_id": 123,
                        "date": "2026-12-26T00:00:00+00:00"},
                "results": [{"id": "STS-001", "requirement": "R-VEND-001",
                             "outcome": "pass", "detail": "assertion satisfied"}]}

    def test_valid_record(self):
        evidence.validate(self.record())

    def test_s3_requirement_ids_are_valid(self):
        record = self.record()
        record["suite"]["name"] = "s3"
        record["results"][0]["requirement"] = "R-S3-001"
        evidence.validate(record)

    def test_reject_malformed_records(self):
        for field, value in (("arch", "x86"), ("version", ""), ("artifact", {"source": "x", "sha256": "tag"}),
                             ("results", []), ("run", {"run_id": "123"})):
            with self.subTest(field=field), self.assertRaises((ValueError, KeyError)):
                record = self.record()
                record[field] = value
                evidence.validate(record)
        record = self.record()
        record["results"].append(copy.deepcopy(record["results"][0]))
        with self.assertRaises(ValueError):
            evidence.validate(record)

    def test_signature_helper_and_shell_counts_are_distinct(self):
        log = "\n".join(f"ok    assertion {i}" for i in range(53)) + "\n52 passed, 0 failed\n"
        results, counts, matched = evidence.verdicts("signature-coverage", log, 0)
        self.assertTrue(matched)
        self.assertEqual(counts["helper_passed"], 52)
        self.assertEqual(counts["total_passed"], 53)
        self.assertEqual(len(results), 54)
        self.assertFalse(evidence.verdicts("signature-coverage", log, 1)[2])
        self.assertFalse(evidence.verdicts("signature-coverage", log.replace("assertion 0", "assertion 0", 1).replace("ok", "FAIL", 1), 0)[2])

    def test_missing_or_extra_assertion_cannot_pass(self):
        for count in (0, 52, 54):
            log = "\n".join(f"ok    assertion {i}" for i in range(count)) + "\n52 passed, 0 failed\n"
            self.assertFalse(evidence.verdicts("signature-coverage", log, 0)[2])

    def test_failure_details_are_redacted(self):
        results, _, matched = evidence.verdicts("sts", "FAIL  private response secret\n", 1)
        self.assertFalse(matched)
        self.assertNotIn("secret", str(results))
        self.assertNotIn("private response", str(results))


class ProvenanceTests(unittest.TestCase):
    def test_python_assertion_payloads_match_original_blob_hashes(self):
        import hashlib
        import json
        root = MODULE.parent
        rows = json.loads((root / "provenance.json").read_text())
        for row in rows:
            path = root.parent / row["file"]
            text = path.read_text()
            comment = "--" if path.suffix == ".sql" else "#"
            self.assertIn(comment + " Source: " + row.get("repository", "datopsis/seaweedfs-ubi"), text)
            self.assertIn(comment + " Path: " + row["source"], text)
            self.assertIn(comment + " Commit: " + row["commit"], text)
            if path.suffix != ".py":
                continue
            lines = text.splitlines(keepends=True)
            offset = 1 if lines[0].startswith("#!") else 0
            original = "".join(lines[:offset] + lines[offset + 4:]).encode()
            self.assertEqual(hashlib.sha256(original).hexdigest(), row["sha256"], row["file"])


class RuntimeLockTests(unittest.TestCase):
    def test_trimmed_runtime_entries_keep_authorized_hashes(self):
        import hashlib
        import json
        import re
        root = MODULE.parent
        rows = json.loads((root / "provenance.json").read_text())
        entry = next(row for row in rows if row["file"] == "conformance/requirements.txt")
        text = (root / "requirements.txt").read_text()
        matches = list(re.finditer(r"^([a-z0-9-]+)==([^ \\\n]+)", text, re.M))
        actual = {}
        for i, match in enumerate(matches):
            block = text[match.start():matches[i+1].start() if i+1 < len(matches) else len(text)]
            hashes = re.findall(r"--hash=sha256:([a-f0-9]{64})", block)
            self.assertTrue(hashes, match[1])
            actual[match[1]] = {"version": match[2], "entry_sha256": hashlib.sha256(block.encode()).hexdigest(), "hash_count": len(hashes)}
        self.assertEqual(actual, entry["entries"])
        self.assertEqual(len(actual), 41)
        self.assertEqual(actual["pyiceberg"]["version"], "0.12.0")
        self.assertEqual(actual["pyarrow"]["version"], "25.0.1")
        self.assertTrue({"pip-tools", "build", "pip", "setuptools", "ruff", "zizmor"}.isdisjoint(actual))


class RecordWritingTests(unittest.TestCase):
    def test_blocked_admission_writes_every_suite_record(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            for suite, (requirement, _, _) in evidence.SUITES.items():
                path = Path(directory) / (suite + ".json")
                evidence.write_record(path, suite, "arm64", {"source": "unadmitted source", "sha256": "0" * 64}, 123,
                                      [{"id": suite.upper() + "-BLOCKED", "requirement": requirement,
                                        "outcome": "not-verified", "detail": "image admission blocked"}], {})
                record = json.loads(path.read_text())
                evidence.validate(record)
                self.assertEqual(record["results"][0]["outcome"], "not-verified")
                if suite == "iceberg":
                    self.assertEqual(record["comparison"], {"status": "ported, first run", "run_id": None})
