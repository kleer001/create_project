# create_project

Polyglot personal repo scaffolder. Single-file Python script + `templates/` directory of plain files with `{{var}}` placeholders.

## Quick commands

- Run: `python create_project.py NAME [flags]`
- Dry-run any change: `python create_project.py NAME --dry-run`
- Lint: `ruff check create_project.py`

## Project structure

- `create_project.py` — the script. ~250 lines. Stdlib only.
- `templates/<type>/` — per-type template trees. Filenames and file contents both go through `{{var}}` substitution.
- `README.md` — user-facing docs.
- `.scaffold.json` is generated *into* user repos, not present here.

## Adding a template type

1. Create `templates/<new-type>/` with the files you want generated.
2. Use `{{project_name}}`, `{{package_name}}`, `{{description}}`, `{{license}}`, `{{year}}`, `{{author}}` as placeholders. Path components are also substituted (e.g. `src/{{package_name}}/__init__.py`).
3. Add `<new-type>` to the `--type` `choices=` list in `create_project.py`.
4. If the type needs a passthrough scaffolder (`cargo init`, `npm init -y`, etc.), add a branch in `create_project()` before the template-copy step.
5. Update `README.md`'s flag table and "What you get" section.

## Boundaries

- Don't add a template engine. `{{var}}` substitution by regex is enough; if it stops being enough, switch to Copier rather than reinvent.
- Don't add interactive prompts beyond the existing GitHub-CLI fallback. The tool is meant to be one-shot.
- Don't catch errors you can't handle. Fail loudly.
- See `~/.claude/CLAUDE.md` for the full philosophy.

## Git

Atomic commits. Conventional Commits: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`.
