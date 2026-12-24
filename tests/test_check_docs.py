import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "check_docs", Path(__file__).resolve().parent.parent / "scripts" / "check_docs.py"
)
check_docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_docs)


class CheckDocsTests(unittest.TestCase):
    def make_repo(self, files: dict[str, bytes]) -> Path:
        root = Path(tempfile.mkdtemp())
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "config", "core.autocrlf", "false"], cwd=root, check=True)
        for name, data in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        subprocess.run(["git", "add", "-A"], cwd=root, check=True)
        return root

    def test_clean_repo_passes(self):
        root = self.make_repo(
            {
                "README.md": b"# Title\n\nSee [doc](docs/a.md) and [web](https://x.test).\n",
                "docs/a.md": b"# A\n\n```sh\n# not a heading\n\techo tab ok in fence\n```\n",
                "ci.yml": b"on: [push]\n",
            }
        )
        self.assertEqual(check_docs.check_repo(root), [])

    def test_crlf_and_missing_newline_fail(self):
        root = self.make_repo({"README.md": b"# T\r\n", "x.yml": b"a: 1"})
        problems = "\n".join(check_docs.check_repo(root))
        self.assertIn("README.md: contains CR", problems)
        self.assertIn("x.yml: missing final newline", problems)

    def test_markdown_rules_fail(self):
        root = self.make_repo(
            {"README.md": b"intro\n# A \n# B\n[x](missing.md)\n\tTab\n```\n"}
        )
        problems = "\n".join(check_docs.check_repo(root))
        for expected in (
            "first content line",
            "trailing whitespace",
            "broken relative link missing.md",
            "hard tab",
            "expected exactly one H1, found 2",
            "unclosed code fence",
        ):
            self.assertIn(expected, problems)

    def test_link_outside_repo_fails(self):
        root = self.make_repo({"README.md": b"# T\n\n[up](../outside.md)\n"})
        (root.parent / "outside.md").write_bytes(b"# O\n")
        self.assertIn("broken relative link", "\n".join(check_docs.check_repo(root)))

    def test_invalid_yaml_fails(self):
        root = self.make_repo({"bad.yml": b"key: value: other\n"})
        self.assertIn("invalid YAML", "\n".join(check_docs.check_repo(root)))


if __name__ == "__main__":
    unittest.main()
