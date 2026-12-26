"""Bounded, hash-verified transport for the pinned Lakekeeper acquisition script.

The upstream script and lock remain untouched. A narrow curl-compatible shim
handles only its locked HTTPS artifact downloads, then upstream re-verifies.
"""
import hashlib
import http.client
import json
import os
from pathlib import Path
import ssl
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request


class HTTPSRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).scheme != "https":
            raise ValueError("artifact redirect must use HTTPS")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url, output, size, digest):
    if urllib.parse.urlsplit(url).scheme != "https":
        raise ValueError("artifact URL must use HTTPS")
    output = Path(output)
    opener = urllib.request.build_opener(
        HTTPSRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    for attempt in range(3):
        try:
            with opener.open(url, timeout=60) as response, tempfile.NamedTemporaryFile(
                    dir=output.parent, delete=False) as partial:
                temporary = Path(partial.name)
                try:
                    measured, sha = 0, hashlib.sha256()
                    while chunk := response.read(1024 * 1024):
                        measured += len(chunk)
                        if measured > size:
                            raise ValueError("artifact exceeds locked size")
                        sha.update(chunk)
                        partial.write(chunk)
                    if measured != size or sha.hexdigest() != digest:
                        raise ValueError("artifact size or SHA-256 mismatch")
                    partial.close()
                    temporary.replace(output)
                finally:
                    temporary.unlink(missing_ok=True)
            return
        except urllib.error.HTTPError as error:
            if (error.code != 429 and not 500 <= error.code <= 599) or attempt == 2:
                raise
        except (urllib.error.URLError, ConnectionError, TimeoutError, http.client.IncompleteRead):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def main(argv):
    # Deliberately refuse unrelated curl modes or unreviewed URLs.
    args = list(argv[1:])
    for flag in ("--fail", "--location", "--silent", "--show-error", "--tlsv1.2"):
        args.remove(flag)
    if len(args) != 5 or args[:3] != ["--proto", "=https", "--output"]:
        raise ValueError("unsupported acquisition curl invocation")
    output, url = args[3:]
    lock = json.loads(Path(os.environ["LAKEKEEPER_LOCK"]).read_text())
    entries = [lock["crateInventory"]]
    for arch in lock["architectures"].values():
        entries.extend([arch["archive"], *arch["rpms"]])
    matches = [entry for entry in entries if entry["url"] == url]
    if not matches or len({(entry["sizeBytes"], entry["sha256"]) for entry in matches}) != 1:
        raise ValueError("download must match one consistent locked artifact")
    download(url, output, matches[0]["sizeBytes"], matches[0]["sha256"])


if __name__ == "__main__":
    main(sys.argv)
