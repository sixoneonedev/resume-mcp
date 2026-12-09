# 0004. Retention compresses old jobs and keeps only what can't be rebuilt

- **Status:** Proposed
- **Date:** 2026-12-09

## Context

Every job leaves several files behind: the posting and the agent's report in
`postings_dir/done/`, and one or more drafts and PDFs in `output_dir`. They
pile up, and old drafts clutter the folders people review. Moving them to an
archive folder tidies things up but saves no space.

Typical xz compression ratios for these file types:

| Files | xz ratio |
|---|---|
| Drafts (Markdown) | about 6–7× |
| Postings and reports | about 5× |
| PDFs | about 1.4× |

Text compresses well, and PDFs, which are already compressed inside, barely
compress. Most of the saving therefore comes from not keeping what can be
rebuilt, with compression second. Storage is small at first. The aim is to keep
it lean as the number of jobs grows.

## Decision

`resume-mcp archive` archives one **job** (a posting and everything made from
it) at a time.

- **When:** 90 days after the job's last activity: the later of its newest
  draft and its last status change in the tracker (see
  [0003](0003-tracker-derives-status-from-files.md)). Hiring is slow, so any
  status update restarts the clock. Jobs whose status is interviewing or offer
  are never archived, however old they are.
- **What's kept**, packed into one `<output_dir>/archive/jobs/<job>.tar.xz`:
  - the posting and the report;
  - the **newest draft only**; older drafts of the same posting are dropped;
  - the **PDF only if the person applied with it**, because it records what the
    employer saw, and re-rendering after a style change wouldn't match it. A
    PDF that was never sent is dropped, because `render` can rebuild it from
    the draft.
- **Index:** each archived job gets one line in
  `<output_dir>/archive/jobs/index.jsonl`: URL, company, role, dates, final
  status, check result, bundle name, and a SHA-256 hash of the bundle. The
  tracker reads the index and never opens bundles.
- **Final deletion (optional, off by default):** if `delete_after_days` is set,
  a bundle older than that is deleted and only its index line remains. The
  person turns this on deliberately; it is permanent.
- **Configuration** in `curator.json`:

  ```json
  "retention": { "archive_after_days": 90, "delete_after_days": null }
  ```

- **Safety:**
  - `resume-mcp archive --dry-run` lists what would be packed and dropped, and
    the space saved, before anything changes. The UI shows the same preview
    and asks for confirmation.
  - `resume-mcp restore <job>` unpacks a bundle back into place.
  - Nothing is removed until its bundle is written and its hash checks out.
- **Out of scope:**
  - The corpus is never compressed, because the MCP server searches it.
    Retention only *flags* corpus problems (near-duplicates, superseded
    variants, conflicts with the facts file), and a person decides what to do.
  - Original resume files (`source-resumes/`) are left alone. They are often
    the largest folder, and compressing them after conversion is an open
    question for a later record.

## Alternatives considered

- **Move to an archive folder:** easy to undo, but saves no space.
- **Compress everything, keep all versions and PDFs:** simplest rule, but
  PDFs hardly shrink, so it saves the least.
- **Delete old jobs:** the leanest, but it loses the record of what was sent
  and breaks the tracker's history. It's offered only as the opt-in final step,
  and even then the index line remains.
- **zip instead of tar.xz:** zip is more familiar, but tar.xz compresses text
  better. Python writes it with no extra packages, and macOS opens it with a
  double-click.

## Consequences

- A job that was never applied loses its PDF, usually its largest file, and
  its text compresses about fivefold, so it shrinks by roughly an order of
  magnitude. A job that was applied keeps its PDF, so it shrinks much less.
- Bundles live in `output_dir`, not the corpus, so archived drafts can never
  be mistaken for evidence.
- `<output_dir>/archive/` already holds the curator's previous base resumes,
  so job bundles go in their own `archive/jobs/` subfolder.
- Retention depends on the tracker for the date of the last status change. It
  ships after the tracker.
- Dropping older drafts loses the history of edits within a job. The newest
  draft and the sent PDF are what matter later. If that turns out to be wrong,
  the old drafts could be stored as diffs against the newest instead.
