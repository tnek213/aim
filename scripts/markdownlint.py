"""Lints every Markdown file of the repo with markdownlint-cli2.

    markdownlint [--fix]

The rules, and which files to lint, are in .markdownlint-cli2.jsonc. markdownlint-cli2 is
installed with npm ci from dev/markdownlint's lock file the first time, and again after the lock
file changed.
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "dev" / "markdownlint"
LOCK = TOOL / "package-lock.json"
INSTALLED = TOOL / "node_modules" / ".package-lock.json"
CLI = TOOL / "node_modules" / "markdownlint-cli2" / "markdownlint-cli2-bin.mjs"


def install() -> None:
    if INSTALLED.exists() and INSTALLED.stat().st_mtime >= LOCK.stat().st_mtime:
        return
    print("markdownlint: installing with npm ci", file=sys.stderr, flush=True)
    npm = shutil.which("npm") or "npm"
    _ = subprocess.run(
        [npm, "ci", "--no-fund", "--no-audit", "--loglevel=error"],
        cwd=TOOL,
        stdout=sys.stderr,
        check=True,
    )


def main() -> int:
    install()
    try:
        return subprocess.call(["node", str(CLI), *sys.argv[1:]], cwd=ROOT)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
