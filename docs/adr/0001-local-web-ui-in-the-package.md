# 0001. A local web UI ships in the package

- **Status:** Proposed
- **Date:** 2026-12-09

## Context

resume-mcp works well for someone comfortable in a terminal and in Claude
Code: an MCP server, a CLI for the human steps, two agents, and shell runners
for scheduling. Someone else adopting it has to do a lot by hand:

1. build the corpus from their resumes and fix what didn't convert;
2. write a job-search prompt and install a scheduled job with their own paths;
3. review drafts, render them, and promote the one they sent;
4. keep track of where each application stands;
5. keep old drafts and postings from piling up.

A front end should make those five jobs straightforward without becoming a
second product to maintain. Constraints:

- Installing should stay one `pip install`. Users shouldn't need Node or a
  build step.
- The invariants in `CLAUDE.md` (drafts stay out of the corpus, only a person
  promotes, personal data never enters the repo) must hold for the UI exactly
  as they do for the CLI and the MCP tools.
- Everything runs on the person's own machine. Their resumes never go to a
  server we run.

## Decision

Ship a local web UI in the same Python package, started with `resume-mcp ui`.

- **Server:** Starlette, which FastMCP already installs.
- **Pages:** server-rendered Jinja2 templates with htmx for partial updates.
  htmx is vendored into the package so the UI works offline. No JavaScript
  build step.
- **Install:** an optional extra, `pip install 'resume-mcp[ui]'`, for the
  packages the MCP server doesn't need (Jinja2 today). People who use only the
  MCP server don't get them.
- **Network:** listens on `127.0.0.1` only. It is not a multi-user or hosted
  service.
- **One implementation:** the UI calls the same functions the CLI and MCP tools
  call. It never reimplements checking, rendering, queueing or promotion. To
  make that possible, `resume_mcp/server.py` (about 1,600 lines) is first split
  into modules (corpus, drafts, check, workflow, cli) with no change in
  behavior.

## Alternatives considered

- **Desktop app (Electron or Tauri):** native windows and file pickers, but a
  second toolchain, signed builds per platform, and a much larger download.
- **Terminal UI (Textual):** stays in Python, but it's a poor fit for reading a
  rendered resume next to a job posting, and for the people this is meant to
  reach, who may not live in a terminal.
- **Separate JavaScript single-page app:** richer interactions, but a second
  language, a build step and a separate release to keep in step with the
  server.
- **UI inside the AI client (an MCP app in Claude Desktop):** no new server,
  but it ties the workflow to one client and to an interface that is still
  changing.

## Consequences

- Each of the five jobs becomes a UI milestone that is useful on its own.
  Building on the maintainer's own data first (tracker, review, retention)
  makes it real before onboarding is designed for others.
- The module split is a prerequisite and touches most of the code, so it
  lands as its own PR with the full suite green before any UI work.
- The UI needs tests through Starlette's test client, using the `corpus`
  fixture like everything else.
- A localhost server can be reached by any program on the machine, including
  an agent with a shell. Anything the UI can do, an agent could ask it to do.
  [0002](0002-promote-stays-human-only.md) keeps promotion out of the UI for
  that reason.
