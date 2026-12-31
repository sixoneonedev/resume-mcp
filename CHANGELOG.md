# Changelog

All notable changes to resume-mcp. Versions follow [semantic
versioning](https://semver.org/): while the version starts with 0, a minor
bump (0.2 → 0.3) can change behavior, and a patch bump only fixes bugs.

## Unreleased

### Fixed
- **Promoted resumes no longer say they aren't evidence** (#32). `promote` and
  `redo` drop the draft's "Derived output. Not corpus evidence." comment from
  the corpus copy, so agents don't skip a resume you approved. For one promoted
  earlier, `resume-mcp redo <name>` offers to remove the line.
- **`check` no longer reports a pass when it checked nothing** (#30). When the
  rules or the page length couldn't be checked, it says "Check: incomplete" and
  `resume-mcp check` exits 1. When the data folder has no `curator.json`, the
  message names the folder and says to pass `--data-dir` or set
  `RESUME_MCP_DATA_DIR`, instead of saying to set `style_dir` in a file that
  wasn't read.
- **Scheduled drafter** no longer files a posting as done when no draft was
  written. A headless session could read its own log line and in-progress
  report as another drafter, stop to ask, and still exit cleanly. The runner
  now tells the session it is the scheduled run, keeps the in-progress report
  in `logs/`, and requires a `DRAFT:` line naming the saved draft.

### Changed
- **resume-drafter balances roles and cuts repetition first.** A posting whose
  title names one technology no longer pulls most bullets into the most recent
  role. When a draft runs long, the drafter cuts repeated points before older
  work, keeps ownership, scale and cost evidence, and says at the top of its
  report if it couldn't edit the saved draft.
- **Brag file dates** are when the work happened, not when you added it. A
  backfilled accomplishment from a past job goes under its own month, and the
  agents place it under the role those dates fall in.

## 0.2.0 — 2026-12-02

### Added
- **Confirmed facts** (#6): `facts_file` in `curator.json` and a `get_facts`
  MCP tool. Settled facts outrank the corpus for the curator and any drafting
  agent.
- **Draft checker** (#10): rules in `check_file` (require, forbid, and
  counted patterns, optionally limited to a section) plus a page limit. Runs
  as `resume-mcp check`, as the `check_draft` MCP tool, and inside
  `draft_resume`.
- **`resume-drafter` agent** (#10): drafts one resume per posting and
  iterates until it passes the check and the page limit.
- **`queue_posting` MCP tool** (#11): a job-search task hands a posting to the
  drafter instead of drafting itself. A launchd example drafts each posting as
  it arrives.
- **Names** (#8): a `person_name` setting. `promote` suggests
  `<Name>_<Company>`, `render` names draft PDFs the same way, and
  `render --as` overrides it.
- **Tool annotations** (#7): every MCP tool declares whether it reads or
  writes.
- **`resume-mcp --version`**, this changelog, and tagged releases.
- **CI** (#14): ruff and the test suite on Python 3.10 and 3.14 for every PR.
- **CLAUDE.md** (#13) for working on the repo with Claude Code.

### Changed
- The curator caps the base resume at two rendered pages and keeps dates out
  of section headings (#9).
- The code is formatted with `ruff format` (#14).

### Fixed
- A scheduled curator run can read `output_dir` outside the corpus, and an
  unreadable base resume is no longer treated as missing (#9). Before, it
  rebuilt and overwrote the base resume without archiving it.

## 0.1.0 — 2026-11-29

First tagged version: the state of the project before the changes above.

- MCP server over a folder of PDF and DOCX resumes, with a live file watcher
  and a Markdown corpus. Tools: `list_available_resumes`, `retrieve_resume`,
  `find_resume` (whole-word search), `draft_resume` (writes outside the
  corpus).
- Human-reviewed promotion: `review`, `promote`, `redo`, `render`, and
  `normalize` commands.
- `resume-curator` agent that refreshes a base resume on a cadence, with an
  optional scheduled runner.
- DOCX preferred over PDF, PDF text via pypdfium2, and extraction-damage
  reporting.
