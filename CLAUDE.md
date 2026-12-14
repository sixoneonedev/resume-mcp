# CLAUDE.md

Guidance for Claude Code working in this repo. The README is the user-facing
manual; this file is how to change the code without breaking what it promises.

## What this is

An MCP server (FastMCP) that turns a folder of resumes into a searchable
Markdown corpus, plus a CLI (`resume-mcp`) for the human steps: review,
promote, redo, render, check. Two Claude Code agents ship with it:
`resume-curator` (base resume on a cadence) and `resume-drafter` (one tailored
draft per posting).

## Layout

| Path | What |
|---|---|
| `resume_mcp/server.py` | Everything: conversion, watcher, MCP tools, CLI. Sections are marked `# --------NAME-------------`. |
| `tests/` | pytest. `test_tools.py` calls tools over the protocol (in-memory `fastmcp.Client`); `test_check.py` the checker; `test_workflow.py` promote/redo/render; `test_local_style.py` skips unless a local `styles/` exists. |
| `.claude/agents/` | The curator and drafter agents. Users symlink these into `~/.claude/agents/`, so edits here are live for them. |
| `examples/scheduling/` | launchd/cron runners for both agents. Keep them generic: no personal paths. |
| `examples/sample-data/` | A tiny fake corpus for trying it out and for docs. |
| `docs/` | Cowork integration notes and the social preview image. |
| `docs/adr/` | Architecture decision records. Read them before changing what they decide; a changed decision gets a new record. |

## Commands

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/python -m pytest -q          # the whole suite runs in seconds
.venv/bin/ruff check . && .venv/bin/ruff format .   # lint and format
.venv/bin/resume-mcp --data-dir examples/sample-data   # run the server
```

CI (`.github/workflows/ci.yml`) runs ruff and the tests on Python 3.10 and
3.14 for every PR; both must pass. `ruff` is pinned in the `dev` extra, so
upgrading it is a deliberate change.

Rendering (`render`, `check`'s page limit, `test_local_style.py`) needs pandoc
and weasyprint; tests that need them skip when they're missing.

## Invariants: don't break these

- **Personal data never enters the repo.** A corpus, `curator.json`,
  `facts.md`, `brag.md`, `styles/`, and every `.pdf`/`.docx` are gitignored.
  Don't commit absolute paths or real resume content; use
  `examples/sample-data` in docs and tests. That covers everything public:
  code, tests, examples, docs, decision records, commit messages, issues and
  PRs. Never describe a real person's job search or corpus: no employers,
  roles, locations, dates, metrics or history from a real resume, and no counts
  or sizes from a real install. Invent fictional details, and use general
  figures for measurements.
- **Generated drafts stay out of the corpus.** `draft_resume` writes to
  `output_dir` and refuses one inside the corpus. A model-written draft must
  never become evidence for the next draft.
- **Only a person adds to the corpus.** `promote` and `redo` require an
  interactive terminal (`_require_terminal`) and have no `--yes` bypass. Don't
  add one, and don't let an agent run them.
- **The provenance comment stays on line 1** of a promoted file
  (`PROVENANCE_RE` anchors at `\A`).
- **Reconcile reconverts only when the source file is newer**, so hand edits
  to corpus Markdown persist.
- **Every MCP tool declares annotations** (`READ_ONLY` or `WRITES_NEW_DRAFT`,
  snake_case fields). Adding a tool means updating
  `test_server_exposes_exactly_the_documented_tools`, the annotations test,
  the README's MCP tools table, and the `tools:` frontmatter of any agent that
  should use it.
- **Paths from `curator.json`** resolve through `_resolve_configured`: `~`
  expanded, relative paths against the data dir. Shell runners resolve them the
  same way; keep the two in step.

## Style

- Layout is `ruff format`'s; don't hand-format. Match the surrounding code:
  short docstrings that say what and why, comments as `# lowercase note`, and
  a comment only where the reason isn't obvious.
- Tests describe behavior in their names
  (`test_queue_posting_does_not_queue_the_same_posting_twice`) and use the
  `corpus` fixture with `tmp_path`, never a real data dir.
- Docs are plain and direct: what it does, then why. Mark optional features
  as optional.

## Workflow

- Branch from `main` and open a PR; don't commit to `main`. Commit subjects
  are imperative and describe the behavior change ("Queue postings for the
  resume-drafter and run it when one arrives"), with a body that says why.
- Run ruff and the full suite before committing; CI runs both.
- Add a line under a new top section of `CHANGELOG.md` for any change a user
  would notice.
- **Releasing:** bump `__version__` in `resume_mcp/__init__.py` (the only place
  the version lives), date its `CHANGELOG.md` section, merge, then tag `main`
  with `git tag vX.Y.Z && git push origin vX.Y.Z`. The release workflow checks
  the tag matches `__version__` and publishes the changelog section as the
  GitHub release. While the version starts with 0, bump the minor version for
  a behavior change and the patch version for a bug fix only. After a bump,
  rerun `.venv/bin/pip install -e '.[dev]'`: the editable install records the
  version, so `test_version.py` fails until you do.
- A checkout may be the live install: Claude Desktop, launchd jobs, and agent
  symlinks can all point into it. Switching branches changes what they run,
  and the MCP server picks up code changes only after the client restarts.
