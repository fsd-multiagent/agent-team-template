#!/usr/bin/env python3
"""Fill in the template's placeholders for a new project.

Usage, from the repo root:

    python3 scripts/init_project.py --name my-shop --owner my-github-login

It sets the project name (BMAD config, sdlc/pipeline.yaml) and the owner login (sdlc/pipeline.yaml
`owners`, .github/CODEOWNERS). Run it once, before the first commit of your new project. Use
--check to list what is still a placeholder.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{1,62}$")
LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")

NAME_FILES = {
    "_bmad/config.toml": ('project_name = "my-app"', 'project_name = "{v}"'),
    "_bmad/core/config.yaml": ("project_name: my-app", "project_name: {v}"),
    "_bmad/bmm/config.yaml": ("project_name: my-app", "project_name: {v}"),
    "_bmad/bmb/config.yaml": ("project_name: my-app", "project_name: {v}"),
    "_bmad/cis/config.yaml": ("project_name: my-app", "project_name: {v}"),
    "_bmad/tea/config.yaml": ("project_name: my-app", "project_name: {v}"),
    "_bmad/bmad-loop/config.yaml": ("project_name: my-app", "project_name: {v}"),
    "sdlc/pipeline.yaml": ("  project: my-app\n", "  project: {v}\n"),
}
OWNER_FILES = {
    "sdlc/pipeline.yaml": (
        "owners: [your-github-login]  # TEMPLATE: replace with your GitHub login(s)",
        "owners: [{v}]",
    ),
    ".github/CODEOWNERS": ("@your-github-login", "@{v}"),
}
# Text that marks something the owner still has to write by hand.
MANUAL = ["AGENTS.md", "docs/initial-spec.md", "docs/source-register.md", "docs/automation-plan.md"]


def owner_fixtures() -> dict[str, tuple[str, str]]:
    """Dry-run issue fixtures are written by the owner, so the dry run passes the owner check."""
    found = sorted((ROOT / "orchestrator/tests/fixtures/dryrun/issues").glob("*.yaml"))
    return {str(p.relative_to(ROOT)): ("your-github-login", "{v}") for p in found}


def apply(files: dict[str, tuple[str, str]], value: str) -> None:
    for rel, (old, new) in files.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        if old not in text:
            print(f"  skip {rel}: placeholder already replaced")
            continue
        path.write_text(text.replace(old, new.format(v=value)), encoding="utf-8")
        print(f"  set  {rel}")


def check() -> int:
    left = 0
    for rel, (old, _) in {**NAME_FILES, **OWNER_FILES}.items():
        if old in (ROOT / rel).read_text(encoding="utf-8"):
            print(f"placeholder: {rel}")
            left += 1
    for rel in MANUAL:
        n = (ROOT / rel).read_text(encoding="utf-8").count("TEMPLATE")
        if n:
            print(f"to write by hand: {rel} ({n} TEMPLATE marks)")
            left += 1
    return 1 if left else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", help="project name: lowercase letters, digits and hyphens")
    ap.add_argument("--owner", help="your GitHub login (the only one who may start issue runs)")
    ap.add_argument("--check", action="store_true", help="list placeholders that are left")
    args = ap.parse_args()
    if args.check:
        return check()
    if not args.name or not args.owner:
        ap.error("--name and --owner are required (or use --check)")
    if not NAME_RE.match(args.name):
        ap.error(f"--name {args.name!r}: use lowercase letters, digits and hyphens, starting with a letter")
    if not LOGIN_RE.match(args.owner):
        ap.error(f"--owner {args.owner!r} is not a GitHub login")
    print(f"Project name: {args.name}")
    apply(NAME_FILES, args.name)
    print(f"Owner: {args.owner}")
    apply({**OWNER_FILES, **owner_fixtures()}, args.owner)
    print("\nStill to do by hand:")
    check()
    return 0


if __name__ == "__main__":
    sys.exit(main())
