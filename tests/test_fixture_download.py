"""Mock artifact transport; retries never bypass size/hash admission."""
import hashlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

spec = importlib.util.spec_from_file_location("fixture_download", Path(__file__).resolve().parents[1] / "conformance/fixture_download.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DownloadTests(unittest.TestCase):
    def attempt(self, errors, payload=b"locked", size=6, digest=None):
        with tempfile.TemporaryDirectory() as directory, patch.object(module.urllib.request, "build_opener") as build, patch.object(module.time, "sleep") as sleep:
            opener = build.return_value
            opener.open.side_effect = [*errors, io.BytesIO(payload)]
            output = Path(directory) / "artifact"
            error = None
            try:
                module.download("https://example.test/file", output, size,
                                digest or hashlib.sha256(b"locked").hexdigest())
            except (OSError, ValueError) as exc:
                error = exc
            if error:
                self.assertFalse(output.exists())
                self.assertFalse(list(Path(directory).iterdir()))
            else:
                self.assertEqual(output.read_bytes(), b"locked")
            return error, opener.open.call_count, [c.args[0] for c in sleep.call_args_list]

    def test_retry_policy_and_bound(self):
        for error in (TimeoutError(), ConnectionError(), HTTPError("u", 429, "", {}, None), HTTPError("u", 500, "", {}, None), HTTPError("u", 599, "", {}, None)):
            self.assertEqual(self.attempt([error, error]), (None, 3, [1, 2]))
            failure, attempts, delays = self.attempt([error] * 3)
            self.assertIsNotNone(failure)
            self.assertEqual((attempts, delays), (3, [1, 2]))
        for code in (400, 401, 403, 404, 408, 410):
            error, attempts, delays = self.attempt([HTTPError("u", code, "", {}, None)])
            self.assertIsNotNone(error)
            self.assertEqual((attempts, delays), (1, []))

    def test_integrity_after_retry_and_without_retry(self):
        for errors in ([], [TimeoutError()]):
            for kwargs in ({"payload": b"short"}, {"payload": b"toolong"}, {"digest": "0" * 64}):
                error, attempts, delays = self.attempt(errors, **kwargs)
                self.assertIsInstance(error, ValueError)
                self.assertEqual(attempts, len(errors) + 1)
                self.assertEqual(delays, [1] if errors else [])

    def test_https_only(self):
        with self.assertRaises(ValueError):
            module.download("http://example.test/file", "unused", 1, "0" * 64)
