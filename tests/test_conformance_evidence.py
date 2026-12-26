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
            self.assertIn("# Source: datopsis/seaweedfs-ubi", text)
            self.assertIn("# Path: " + row["source"], text)
            self.assertIn("# Commit: " + evidence.SOURCE_COMMIT, text)
            if path.suffix != ".py":
                continue
            lines = text.splitlines(keepends=True)
            offset = 1 if lines[0].startswith("#!") else 0
            original = "".join(lines[:offset] + lines[offset + 4:]).encode()
            self.assertEqual(hashlib.sha256(original).hexdigest(), row["sha256"], row["file"])
