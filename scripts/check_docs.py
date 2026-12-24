"""Lightweight repository lint using only the Python standard library.

Checks every tracked text file for LF-only line endings and a final newline,
every Markdown file for trailing whitespace, hard tabs outside code fences,
a single leading H1 and resolvable relative links, and every YAML file for valid syntax (PyYAML from
the runner's system Python; the check fails if it is missing).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT_SUFFIXES = {".md", ".yml", ".yaml", ".py", ".txt", ".json", ".toml", ".cfg"}
TEXT_NAMES = {".gitattributes", ".gitignore", "LICENSE"}
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def tracked_files(root: Path) -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True
    ).stdout.decode("utf-8")
    return [root / name for name in out.split("\0") if name]


def is_text(path: Path) -> bool:
    return path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES


def check_text(path: Path, data: bytes) -> list[str]:
    errors = []
    if b"\r" in data:
        errors.append("contains CR (commit LF only)")
    if data and not data.endswith(b"\n"):
        errors.append("missing final newline")
    return errors


def check_markdown(path: Path, text: str, root: Path) -> list[str]:
    errors = []
    lines = text.split("\n")
    in_fence = False
    h1_count = 0
    first_content = next((line for line in lines if line.strip()), "")
    if not first_content.startswith("# "):
        errors.append("first content line must be a '# ' heading")
    for number, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if line != line.rstrip(" \t"):
            errors.append(f"line {number}: trailing whitespace")
        if in_fence:
            continue
        if "\t" in line:
            errors.append(f"line {number}: hard tab")
        if line.startswith("# "):
            h1_count += 1
        for target in LINK_RE.findall(line):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            file_part = target.split("#", 1)[0]
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists() or root not in resolved.parents and resolved != root:
                errors.append(f"line {number}: broken relative link {target}")
    if h1_count != 1:
        errors.append(f"expected exactly one H1, found {h1_count}")
    if in_fence:
        errors.append("unclosed code fence")
    return errors


def check_yaml(text: str) -> list[str]:
    import yaml  # system PyYAML on the runner; absence fails the check

    try:
        list(yaml.safe_load_all(text))
    except yaml.YAMLError as exc:
        return [f"invalid YAML: {exc}"]
    return []


def check_repo(root: Path) -> list[str]:
    problems = []
    root = root.resolve()
    for path in tracked_files(root):
        if not path.is_file() or not is_text(path):
            continue
        data = path.read_bytes()
        rel = path.relative_to(root).as_posix()
        errors = check_text(path, data)
        text = data.decode("utf-8")
        if path.suffix == ".md":
            errors += check_markdown(path, text, root)
        if path.suffix in {".yml", ".yaml"}:
            errors += check_yaml(text)
        problems += [f"{rel}: {error}" for error in errors]
    return problems


def main() -> int:
    problems = check_repo(ROOT)
    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
