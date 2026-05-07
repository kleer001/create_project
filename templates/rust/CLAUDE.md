# {{project_name}}

{{description}}

## Quick commands

- Build: `cargo build`
- Run: `cargo run`
- Test: `cargo test`
- Lint: `cargo clippy -- -D warnings`
- Format: `cargo fmt`

## Project structure

- `src/main.rs` (or `src/lib.rs`) — Rust source
- `Cargo.toml` — crate metadata and deps
- `.scaffold.json` — record of how this repo was generated (do not edit by hand)

## Code style

- `rustfmt` defaults; let `cargo fmt` decide.
- `clippy` is the linter; treat warnings as errors in CI.
- Avoid `unwrap()` / `expect()` in library code; propagate `Result`.

## Git

Atomic commits. Conventional Commits: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`.

## Boundaries

- Don't touch `.scaffold.json` by hand.
- See `~/.claude/CLAUDE.md` for the general philosophy.
