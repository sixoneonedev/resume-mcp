# 0003. The job tracker derives status from files and stores only what a person tells it

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

People using resume-mcp want one list of their applications and where each
stands. Today that list is kept by hand, and it goes stale whenever a step
happens without someone updating it.

Most of the statuses are already recorded by files that resume-mcp writes:

| Status | Shown by |
|---|---|
| Queued | a posting file in `postings_dir` |
| Drafted | the posting in `postings_dir/done/`, and a draft whose Posting comment has the same URL |
| Passes rules | `check` on that draft |
| Promoted | a corpus file whose line-1 provenance comment names that draft |
| Archived | a line in the archive index (see [0004](0004-retention-compresses-and-slims.md)) |

Some statuses have no file behind them, because they happen outside
resume-mcp: applied, interviewing, rejected, offer, withdrawn, with their dates
and the person's notes.

## Decision

The tracker uses both:

- **Derived:** every status that a file already shows is worked out from the
  files each time the tracker is read, never copied into tracker storage.
- **Stored:** only what the person tells it (status, the date of each change,
  notes) goes in one file, `tracker.json`, in the data dir. Data-dir files are
  personal and never committed.
- **Join key:** the posting URL. Postings and drafts carry it in their
  Posting comment. A promoted file's provenance names its draft, and the
  tracker follows that draft to its URL.
- **When the two disagree:** the files win. For example, if a draft is promoted
  but nobody marked the job applied, the tracker shows it as promoted and
  prompts the person to add the applied date. It never invents that date.

## Alternatives considered

- **Store every status:** fast to read, but every step (the drafter runner,
  `promote`, retention) must also update the tracker, and any step that doesn't
  leaves it wrong. The hand-kept table already fails this way, and so did the
  scheduled drafter when it filed a posting as done with no draft (#19).
- **Derive everything:** impossible. Applied, interviewing and the rest happen
  outside resume-mcp.
- **SQLite instead of JSON:** better for queries and concurrent writes, but
  overkill for dozens of rows written by one person. Revisit if the stored part
  grows.

## Consequences

- The tracker can't drift from what actually happened on disk, and other tools
  don't need to know it exists.
- Each read scans folders and may run `check`. At personal scale (tens of
  postings) this is fast. It needs measuring, and
  [#22](https://github.com/sixoneonedev/resume-mcp/issues/22) records when to
  revisit and the likely fixes (a cache keyed on file times, saving `check`
  results).
- Derived status depends on files staying where the tracker expects them.
  Retention therefore leaves an index line for every archived job instead of
  removing the job without a trace.
- Provenance stores the draft's absolute path, so moving `output_dir` breaks
  the Promoted link without any warning. The tracker matches on resolved paths
  and falls back to the draft's file name inside `output_dir`, and `review`
  reports provenance that points to a missing file instead of showing "not in
  corpus".
- A posting with no URL can't be joined. `queue_posting` takes `job_url` as
  optional, so the UI's posting form requires it, and a posting queued without
  one falls back to its file name as the key and shows as unlinked until a URL
  is added.

## History

| Date | Event | By | Notes |
|---|---|---|---|
| 2026-12-09 | Proposed | msmekka | First draft. |
| 2026-12-14 | Approved with changes | msmekka | Added a Consequences bullet: provenance stores absolute paths, so moving `output_dir` breaks the Promoted link; match on resolved paths, fall back to the file name, and have `review` report provenance that points to a missing file. |
| 2026-12-14 | Accepted | msmekka | Merged in #28. |
