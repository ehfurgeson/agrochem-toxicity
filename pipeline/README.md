# Agrotox pipeline

Agrotox is a Python project for auditable agrochemical toxicity analysis.

The project currently provides package tooling, synthetic test data, and offline
test infrastructure. Data retrieval, parsing, analysis, and a command-line
interface are planned.

## Setup and verification

Requires Python 3.12 or newer and `uv`. Run from this directory:

```bash
uv sync --locked
uv run pytest tests/test_setup.py -q
uv run pytest -q
uv run ruff check .
```

The lockfile pins runtime and development dependencies. Setup may download
dependencies; tests use local synthetic JSON and block Requests calls, including
explicit sessions. Generated test outputs should use pytest's `tmp_path`.
The test suite checks that `agrotox` imports from this project's `src/` directory
and that its version agrees with the installed distribution metadata.

Python code uses one space on each side of `=`, including keyword arguments
and parameter defaults (for example, `timeout = 1`). Ruff linting is enabled;
its formatter excludes Python files because it cannot preserve this spacing.

If the default uv cache is unavailable in a sandbox, prefix each uv command with
`UV_CACHE_DIR=.uv-cache`. This project-local cache is ignored by Git.

## Project layout

- `pyproject.toml`: package metadata, dependencies, and tool configuration.
- `uv.lock`: pinned dependencies.
- `src/agrotox/`: package source code.
- `tests/conftest.py`: shared fixtures and Requests network blocking.
- `tests/test_setup.py`: package installation and offline infrastructure checks.
- `tests/fixtures/`: synthetic JSON and [fixture documentation](tests/fixtures/README.md).

Synthetic data is for testing only and must never be submitted as live chemical
queries or cited as measured toxicity.
