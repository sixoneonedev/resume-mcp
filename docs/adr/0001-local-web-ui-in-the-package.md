# 0001. A local web UI ships in the package

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

resume-mcp works well for someone comfortable in a terminal and in Claude
Code: an MCP server, a CLI for the human steps, two agents, and shell runners
for scheduling. Someone else adopting it has to do a lot by hand:

1. build the corpus from their resumes and fix what didn't convert;
2. keep their confirmed facts and brag file current, since both outrank the
   corpus when the agents write;
3. draft a resume, a CV, a cover letter, or any combination for one specific
   role, on demand (cover letters are in [0007](0007-cover-letters.md));
4. keep a base resume, a base CV, or both current on a schedule, with the
   curator (document types and page limits are in
   [0006](0006-resume-and-cv-are-separate-document-types.md));
5. write a job-search prompt and install a scheduled search with their own
   paths;
6. review drafts, render them, and promote the one they sent;
7. keep track of where each application stands;
8. keep old drafts and postings from piling up.

A front end should make each of these an explicit, named option, not
something the person has to know to set up, without becoming a second
product to maintain. Constraints:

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

- The jobs group into milestones that are each useful on their own. Building
  the parts an existing user needs first (tracker, review, facts and brag,
  retention) makes them real before onboarding is designed for new users.
- "Draft for one role" and the scheduled search share one path: both call
  `queue_posting`, and the same drafter runner drafts the posting. The UI
  never drafts by a second route, so a draft made on demand is checked,
  rendered and tracked exactly like a scheduled one. Without a scheduler
  installed, the UI starts the runner itself after queueing.
- Editing facts and the brag file is covered by
  [0005](0005-ui-edits-facts-and-brag.md).
- The module split is a prerequisite and touches most of the code, so it
  lands as its own PR with the full suite green before any UI work.
- The UI needs tests through Starlette's test client, using the `corpus`
  fixture like everything else.
- A localhost server can be reached by any program on the machine, including
  an agent with a shell. Anything the UI can do, an agent could ask it to do.
  [0002](0002-promote-stays-human-only.md) keeps promotion out of the UI for
  that reason.

## History

| Date | Event | By | Notes |
|---|---|---|---|
| 2026-12-09 | Proposed | msmekka | First draft. |
| 2026-12-14 | Approved | msmekka | No changes. |
| 2026-12-14 | Accepted | msmekka | Merged in #28. |
