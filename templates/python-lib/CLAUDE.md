# {{project_name}}

{{description}}

## Quick commands

- Activate env: `source .venv/bin/activate`
- Install deps: `pip install -e ".[dev]"`
- Test: `pytest`
- Lint/format: `ruff check . && ruff format .`

## Project structure

- `src/{{package_name}}/` — library code
- `tests/` — pytest test suite
- `pyproject.toml` — metadata, deps, tool config
- `.scaffold.json` — record of how this repo was generated (do not edit by hand)

## Testing

Run `pytest` from repo root. Tests live in `tests/`, package code in `src/{{package_name}}/`. New features need at least one test that fails before the change and passes after.

## Code style

- `ruff` is the linter and formatter — config in `pyproject.toml`.
- Naming: `snake_case` functions/vars, `PascalCase` classes.
- Imports: stdlib → third-party → local.
- Public API lives in `src/{{package_name}}/__init__.py`. Internal modules start with `_`.

## Git

Atomic commits. Conventional Commits: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`.

## Boundaries

- Don't touch `.scaffold.json` by hand.
- Validate at the public API boundary; trust internal functions.
- One path, no fallbacks. Fail loudly. (See `~/.claude/CLAUDE.md` for the full philosophy.)
