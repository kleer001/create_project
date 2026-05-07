# create_project

A small, opinionated polyglot scaffolder. Creates a new local directory (or GitHub repo via `gh`) with a sensible default layout, a starter `CLAUDE.md`, a license, a `.gitignore`, and a `.scaffold.json` manifest so future you can tell what was generated and how.

Built for one author with a lot of repos. Stays a single-file Python script plus a `templates/` directory — no Cookiecutter, no Copier, no plugins.

## Install

Clone, then alias the script:

```bash
git clone https://github.com/<you>/create_project.git ~/code/create_project
echo "alias create_project='python ~/code/create_project/create_project.py'" >> ~/.bashrc
source ~/.bashrc
```

Or symlink into `~/.local/bin`:

```bash
ln -s ~/code/create_project/create_project.py ~/.local/bin/create_project
chmod +x ~/code/create_project/create_project.py
```

Requires Python 3.10+ and (for GitHub mode) the [`gh` CLI](https://cli.github.com/) authenticated.

## Use

```bash
create_project my-tool                      # Python app, private GitHub repo, MIT, venv, CLAUDE.md
create_project my-lib --type python-lib -p  # src-layout library, public
create_project notes --type static --local  # README + .gitignore, local-only
create_project rusty --type rust            # cargo init + extras
create_project sketch --type node -p        # npm init -y + extras
create_project anything --dry-run           # show what would happen, do nothing
```

## Flags

| Flag | Purpose |
| --- | --- |
| `--type` | `python-app` (default), `python-lib`, `static`, `rust`, `node` |
| `--public`, `-p` | Public GitHub repo (default: private) |
| `--local`, `-loc` | Skip GitHub; local directory + `git init` only |
| `--license`, `-l` | SPDX id (default: `MIT`). Only MIT bundled; others get a stub. |
| `--no-venv`, `-nv` | Skip `python -m venv .venv` (Python types only) |
| `--no-claude` | Skip `CLAUDE.md` |
| `--ci` | Generate a basic `.github/workflows/test.yml` |
| `--dry-run`, `-d` | Show actions; perform none |

## What you get

**Common to all types:**
- `README.md` — project skeleton
- `CLAUDE.md` — short, action-oriented assistant primer (~40 lines, see [why](#why-claudemd-by-default))
- `LICENSE` — MIT by default
- `.gitignore` — type-appropriate
- `.scaffold.json` — manifest of how this repo was generated

**Per type:**

| Type | Layout |
| --- | --- |
| `python-app` | flat `main.py`, `tests/`, `pyproject.toml` (hatchling, ruff, pytest), `.venv/` |
| `python-lib` | `src/<pkg>/`, `tests/`, `pyproject.toml` (src-layout), `.venv/` |
| `static` | README + .gitignore + CLAUDE.md only |
| `rust` | `cargo init` passthrough + scaffolder extras |
| `node` | `npm init -y` passthrough + scaffolder extras |

## Why CLAUDE.md by default

A survey of ~80 personal repos showed every polished project had a hand-written `CLAUDE.md` and every stub had none. Scaffolding a minimal one (commands, layout, testing, code style, git, boundaries — under 60 lines) means it's there from day one and gets enriched as the project matures, instead of being forgotten.

## Why no `requirements.txt`, no default CI

Empirical reasons. From the same survey:
- `requirements.txt` is being displaced by `pyproject.toml` in the newer mature projects (uv, hatch, poetry, ruff are converging on it).
- Default `.github/workflows/test.yml` had a ~95% miss rate — most repos never wired it up, and dead CI is worse than no CI. Behind a `--ci` flag now.

## .scaffold.json

Stamped into every generated repo:

```json
{
  "version": "2.0.0",
  "type": "python-app",
  "license": "MIT",
  "created": "2026-05-07T14:00:00",
  "flags": { "public": false, "no_venv": false, "no_claude": false, "ci": false, "local": false }
}
```

Future iterations of `create_project` can read this to selectively patch generated files.

## License

MIT. See `LICENSE`.
