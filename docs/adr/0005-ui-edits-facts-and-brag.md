# 0005. The UI edits facts and the brag file directly

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

Two files shape every draft as much as the corpus does:

- **Facts** (`facts_file`): settled answers where resume variants disagree.
  They outrank the corpus, and many come with a rule in `check_file` that
  enforces them (for example, a forbidden wrong date).
- **Brag file** (`brag_file`): recent work that no resume mentions yet, dated
  by when it happened, in a strict format the agents depend on.

Today both are edited by hand in a text editor. Mistakes are easy: a fact
changes but its check rule doesn't, or a brag entry goes under the wrong month
heading. The agents' reports regularly end with "add this to the brag file if
true" or "settle this conflict in facts", and acting on that means leaving the
report to find and edit the right file.

Both files are evidence. [0002](0002-promote-stays-human-only.md) keeps
promotion out of the UI because a localhost endpoint could let an agent add
its own draft to the corpus, so the same question applies here.

## Decision

The UI edits facts and the brag file directly, with forms that know their
formats:

- **Facts:** a list of facts, each with its text and, optionally, its check
  rule. Adding or changing a fact offers to add or update the matching rule in
  `check_file`, and shows which existing drafts the change would make fail.
  It also lists corpus files that contradict the changed fact. That list is a
  report only: the corpus isn't edited from this form, and the person decides
  how to correct each file.
- **Brag:** a form with month, text and tag (`[led]`, `[built]`, `[advised]`
  and so on). It writes under the right `## YYYY-MM` heading in date order and
  refuses entries that break the file's format.
- **From reports:** where an agent's report names a gap or conflict, the UI
  offers "add to brag" or "settle as a fact", pre-filled, for the person to
  edit and save.
- **Plain text stays the format.** The forms read and write the same Markdown
  and JSON files, so hand edits and UI edits mix freely. Before each write the
  UI keeps the previous version as a backup in the data dir.
- **No lost hand edits.** The UI refuses to save if the file changed on disk
  after the form loaded it, and asks the person to reload. A backup only
  helps if someone notices the loss.

This is different from promote. Facts and the brag file are ordinary files
that any local process, an agent included, can already edit. A UI endpoint
adds no new way in. The corpus is different: it is guarded by
`_require_terminal`, so a promote endpoint would be a new way in.

## Alternatives considered

- **Keep editing by hand:** no new code, but the errors above stay, and acting
  on a report still means leaving it.
- **Handle these like promote (show the change, person applies it in a
  terminal):** consistent with 0002, but it adds friction without adding
  protection, since the files aren't guarded today.
- **Move facts and brag into a database:** easier to query, but it breaks hand
  editing and the agents' plain-text reads.

## Consequences

- Facts and their check rules stay in step, because they're edited together.
- A changed fact shows its full reach at once: drafts that would fail check,
  and corpus files that contradict it. Corpus corrections are still made by a
  person, file by file.
- The forms must parse and rewrite the files without losing the person's own
  formatting. Tests cover reading and writing a file the person edited by hand.
- If facts or brag are ever guarded (for example, agents may only *propose*
  facts), that's a new record superseding this one, and the UI changes to
  match.

## History

| Date | Event | By | Notes |
|---|---|---|---|
| 2026-12-09 | Proposed | msmekka | First draft. |
| 2026-12-14 | Approved with changes | msmekka | Added: the UI refuses to save over a file that changed on disk after the form loaded it; changing a fact also lists corpus files that contradict it, as a report only. |
| 2026-12-14 | Accepted | msmekka | Merged in #28. |
