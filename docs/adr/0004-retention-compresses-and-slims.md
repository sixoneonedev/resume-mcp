# 0004. Retention compresses old jobs and keeps only what can't be rebuilt

- **Status:** Accepted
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

- **When and what's kept** depend on the job's status in the tracker (see
  [0003](0003-tracker-derives-status-from-files.md)). Everything kept is packed
  into one `<output_dir>/archive/jobs/<job>.tar.xz`, always with the posting
  and the report:

  | Status | Archived | Drafts kept | PDFs kept |
  |---|---|---|---|
  | Interviewing, offer | never | — | — |
  | Rejected, withdrawn | at the next archive run | every draft | none |
  | Applied, no reply yet | 90 days after last activity | newest only | the sent PDF |
  | Never applied | 90 days after last activity | newest only | none |

  - **Last activity** is the later of the job's newest draft and its last
    status change. Hiring is slow, so any status update restarts the clock.
  - **Rejected and withdrawn jobs** don't wait 90 days: rejections almost never
    reverse, and `restore` covers the rare case. They keep every draft, because
    the job is now text only, which compresses well, and earlier drafts can hold
    cut bullets worth reusing. Their PDFs record nothing the Markdown doesn't,
    so all of them are dropped.
  - **The sent PDF** is kept while a reply is still possible, because it
    records what the employer saw, and re-rendering after a style change
    wouldn't match it. Any PDF that wasn't sent is dropped, because `render` can
    rebuild it from the draft.
- **Which PDF was sent:** PDF names come from `render --as` and don't name the
  draft, and a job can have several (a preview, the sent copy, a re-render).
  So when the person marks a job applied, the tracker records which PDF was
  sent, and the UI offers that job's PDFs to pick from. The sent PDF's hash goes
  in the index line even when the PDF itself is dropped. If a job has no sent
  PDF recorded, retention keeps every PDF whose name matches its draft or corpus
  name, and `--dry-run` flags the job.
- **Index:** each archived job gets one line in
  `<output_dir>/archive/jobs/index.jsonl`: URL, company, role, dates, final
  status, check result, bundle name, a SHA-256 hash of the bundle, and the
  sent PDF's hash if one was recorded. The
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
- Retention depends on the tracker for the date of the last status change,
  the final status, and the sent PDF. It ships after the tracker.
- Archiving rejected and withdrawn jobs on the next run works only if those
  statuses are recorded. How the person records them (UI, CLI, or an agent
  reading rejection emails) is not yet defined; see
  [#27](https://github.com/sixoneonedev/resume-mcp/issues/27).
- Retention never touches the corpus. A promoted job's corpus copy stays
  searchable after its bundle is made. An unpromoted draft in a bundle is not
  corpus evidence until a person restores and promotes it.
- For jobs that aren't rejected or withdrawn, dropping older drafts loses the
  history of edits within a job. The newest
  draft and the sent PDF are what matter later. If that turns out to be wrong,
  the old drafts could be stored as diffs against the newest instead.

## History

| Date | Event | By | Notes |
|---|---|---|---|
| 2026-12-09 | Proposed | msmekka | First draft. |
| 2026-12-14 | Approved with changes | msmekka | Archiving now depends on status: rejected and withdrawn jobs are archived at the next run, keep every draft and drop all PDFs. The tracker records which PDF was sent, and the index keeps its hash. Recording rejected and withdrawn statuses is new work: #27. |
| 2026-12-14 | Accepted | msmekka | Merged in #28. |
