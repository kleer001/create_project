#!/usr/bin/env python3
"""create_project: scaffold a new project repo with sensible defaults.

Usage: create_project NAME [--type {python-app|python-lib|static|rust|node}] [flags]
See README.md for the full flag surface.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

VERSION = "2.0.0"
SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = SCRIPT_DIR / "templates"
PLACEHOLDER_RE = re.compile(r"\{\{(\w+)\}\}")

MIT_LICENSE = """MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

CI_WORKFLOW = """name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-python@v5
      with:
        python-version: '3.x'
    - run: |
        python -m pip install --upgrade pip
        pip install -e ".[dev]"
        pytest
"""


def slugify_package(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_").lower()
    if not s or s[0].isdigit():
        s = "pkg_" + s
    return s


def get_git_author() -> str:
    try:
        r = subprocess.run(
            ["git", "config", "--global", "user.name"],
            capture_output=True, text=True, check=True,
        )
        return r.stdout.strip() or "Your Name"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "Your Name"


def check_gh_cli() -> tuple[bool, str]:
    try:
        subprocess.run(["gh", "--version"], capture_output=True, check=True)
        r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
        if r.returncode == 0:
            return True, "gh CLI ready"
        return False, "gh CLI not authenticated (run `gh auth login`)"
    except FileNotFoundError:
        return False, "gh CLI not installed (https://cli.github.com/)"


def render(text: str, vars_: dict) -> str:
    return PLACEHOLDER_RE.sub(lambda m: vars_.get(m.group(1), m.group(0)), text)


def render_path(path: Path, vars_: dict) -> Path:
    return Path(render(str(path), vars_))


def copy_template(template_dir: Path, dest_dir: Path, vars_: dict, *,
                  skip_claude: bool, dry_run: bool) -> None:
    if not template_dir.exists():
        sys.exit(f"Template directory not found: {template_dir}")
    for src in sorted(template_dir.rglob("*")):
        if src.is_dir():
            continue
        rel = src.relative_to(template_dir)
        if skip_claude and rel.name == "CLAUDE.md":
            continue
        dest = dest_dir / render_path(rel, vars_)
        if dry_run:
            print(f"  WOULD CREATE {dest.relative_to(dest_dir)}")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            content = src.read_text(encoding="utf-8")
            dest.write_text(render(content, vars_), encoding="utf-8")
        except UnicodeDecodeError:
            dest.write_bytes(src.read_bytes())
        print(f"  + {dest.relative_to(dest_dir)}")


def run(cmd, *, cwd=None, check=True, dry_run=False):
    label = " ".join(cmd) if isinstance(cmd, list) else cmd
    if dry_run:
        print(f"  WOULD RUN: {label}")
        return 0
    print(f"  $ {label}")
    return subprocess.run(cmd, cwd=cwd, check=check,
                          shell=isinstance(cmd, str)).returncode


def write_license(dest: Path, license_id: str, vars_: dict, dry_run: bool) -> None:
    if license_id.lower() == "none":
        return
    target = dest / "LICENSE"
    if license_id.upper() == "MIT":
        content = render(MIT_LICENSE, vars_)
    else:
        content = (
            f"TODO: add full text of the {license_id} license here.\n"
            f"See https://choosealicense.com/ for templates.\n"
        )
        print(f"  ! LICENSE stub written for '{license_id}' "
              "(only MIT is bundled; fill it in manually)")
    if dry_run:
        print(f"  WOULD CREATE LICENSE ({license_id})")
        return
    target.write_text(content, encoding="utf-8")
    print("  + LICENSE")


def stamp_scaffold(dest: Path, type_: str, license_id: str,
                   flags: dict, dry_run: bool) -> None:
    payload = {
        "version": VERSION,
        "type": type_,
        "license": license_id,
        "created": datetime.datetime.now().isoformat(timespec="seconds"),
        "flags": flags,
    }
    if dry_run:
        print("  WOULD CREATE .scaffold.json")
        return
    (dest / ".scaffold.json").write_text(json.dumps(payload, indent=2) + "\n")
    print("  + .scaffold.json")


def create_project(args) -> None:
    name = args.project_name
    type_ = args.type
    license_id = args.license
    dry_run = args.dry_run

    if dry_run:
        print("\n*** DRY RUN — no actions will be performed ***\n")

    vars_ = {
        "project_name": name,
        "package_name": slugify_package(name),
        "description": f"TODO: describe {name}",
        "license": license_id,
        "year": str(datetime.datetime.now().year),
        "author": get_git_author(),
    }

    use_github = not args.local
    if use_github:
        ready, msg = check_gh_cli()
        if not ready:
            print(f"GitHub CLI: {msg}")
            ans = input("Continue local-only? (y/N): ")
            if ans.lower() != "y":
                sys.exit(1)
            use_github = False

    dest = Path.cwd() / name

    print(f"\n→ Scaffolding {name} ({type_}) "
          f"{'[GitHub: ' + ('public' if args.public else 'private') + ']' if use_github else '[local-only]'}")

    # 1. Create or clone the project directory.
    if use_github:
        gh_cmd = ["gh", "repo", "create", name,
                  "--public" if args.public else "--private",
                  "--clone"]
        run(gh_cmd, dry_run=dry_run)
    else:
        if not dry_run:
            dest.mkdir(exist_ok=True)
        print(f"  + {name}/")

    if not dry_run:
        os.chdir(dest)

    # 2. Local-only: git init.
    if not use_github:
        run(["git", "init", "-q"], dry_run=dry_run, check=False)

    # 3. Type-specific passthrough scaffolders.
    if type_ == "rust":
        run(["cargo", "init", "--name", vars_["package_name"], "-q"],
            dry_run=dry_run, check=False)
    elif type_ == "node":
        run(["npm", "init", "-y"], dry_run=dry_run, check=False)

    # 4. Render templates.
    template_dir = TEMPLATES_DIR / type_
    copy_template(template_dir, Path("."), vars_,
                  skip_claude=args.no_claude, dry_run=dry_run)

    # 5. License.
    write_license(Path("."), license_id, vars_, dry_run)

    # 6. CI (opt-in).
    if args.ci:
        if dry_run:
            print("  WOULD CREATE .github/workflows/test.yml")
        else:
            wf_dir = Path(".github") / "workflows"
            wf_dir.mkdir(parents=True, exist_ok=True)
            (wf_dir / "test.yml").write_text(CI_WORKFLOW)
            print("  + .github/workflows/test.yml")

    # 7. Python venv.
    if type_.startswith("python") and not args.no_venv:
        run([sys.executable, "-m", "venv", ".venv"],
            dry_run=dry_run, check=False)

    # 8. Manifest.
    stamp_scaffold(Path("."), type_, license_id, {
        "public": args.public,
        "no_venv": args.no_venv,
        "no_claude": args.no_claude,
        "ci": args.ci,
        "local": args.local,
    }, dry_run)

    # 9. Initial commit + push.
    if use_github:
        run(["git", "add", "."], dry_run=dry_run, check=False)
        run(["git", "commit", "-m", "scaffold from create_project"],
            dry_run=dry_run, check=False)
        run(["git", "push"], dry_run=dry_run, check=False)
    else:
        run(["git", "add", "."], dry_run=dry_run, check=False)
        run(["git", "commit", "-m", "scaffold from create_project"],
            dry_run=dry_run, check=False)

    print(f"\n✓ {name} scaffolded ({type_})")
    print_next_steps(name, type_, args)


def print_next_steps(name: str, type_: str, args) -> None:
    print("\nNext:")
    print(f"  cd {name}")
    if type_.startswith("python") and not args.no_venv:
        activate = ".venv\\Scripts\\activate" if os.name == "nt" else "source .venv/bin/activate"
        print(f"  {activate}")
        print('  pip install -e ".[dev]"')
    elif type_ == "rust":
        print("  cargo build")
    elif type_ == "node":
        print("  npm install")
    print()


def main() -> None:
    p = argparse.ArgumentParser(
        prog="create_project",
        description="Scaffold a new project repo with sensible defaults.",
    )
    p.add_argument("project_name")
    p.add_argument("--type", choices=["python-app", "python-lib", "static", "rust", "node"],
                   default="python-app",
                   help="Project template (default: python-app)")
    p.add_argument("--public", "-p", action="store_true",
                   help="Public GitHub repo (default: private)")
    p.add_argument("--local", "-loc", action="store_true",
                   help="Skip GitHub; local directory only")
    p.add_argument("--license", "-l", default="MIT",
                   help="SPDX id or 'none' (default: MIT). Only MIT bundled; others get a stub.")
    p.add_argument("--no-venv", "-nv", action="store_true",
                   help="Skip virtualenv (Python types only)")
    p.add_argument("--no-claude", action="store_true",
                   help="Skip CLAUDE.md generation")
    p.add_argument("--ci", action="store_true",
                   help="Generate GitHub Actions test workflow")
    p.add_argument("--dry-run", "-d", action="store_true")
    p.add_argument("--version", action="version", version=f"create_project {VERSION}")

    args = p.parse_args()
    create_project(args)


if __name__ == "__main__":
    main()
