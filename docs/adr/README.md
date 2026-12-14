# Architecture decision records

Short records of decisions that shape resume-mcp, so the reasons survive after
the conversation that produced them. One decision per file, about a page each.

| # | Decision | Status |
|---|---|---|
| [0001](0001-local-web-ui-in-the-package.md) | A local web UI ships in the package | Proposed |
| [0002](0002-promote-stays-human-only.md) | Promote stays human-only; the UI hands off the command | Proposed |
| [0003](0003-tracker-derives-status-from-files.md) | The job tracker derives status from files and stores only what a person tells it | Proposed |
| [0004](0004-retention-compresses-and-slims.md) | Retention compresses old jobs and keeps only what can't be rebuilt | Proposed |
| [0005](0005-ui-edits-facts-and-brag.md) | The UI edits facts and the brag file directly | Proposed |
| [0006](0006-resume-and-cv-are-separate-document-types.md) | Resume and CV are separate document types, each with its own page limit | Proposed |
| [0007](0007-cover-letters.md) | Cover letters are a third document type that may read their paired draft | Proposed |

## Format

Each record has **Context** (the problem and constraints), **Decision**,
**Alternatives considered**, **Consequences** (what gets easier, what gets
harder, what to watch), and **History** (a table of review decisions and
status changes).

## Process

- A record starts as **Proposed** in a PR and becomes **Accepted** when it
  merges.
- Every review decision and status change gets a row in the record's
  **History** table: date, event (Proposed, Approved, Approved with changes,
  Changes requested, Accepted, Superseded by NNNN), who, and notes saying what
  changed and why. Rows are only added, never edited or removed, so the table
  keeps the record's full history. Approval in review isn't acceptance: the
  status becomes **Accepted** when the PR merges, and that gets a row too.
- The History table is the one part of a record that changes after it's
  accepted.
- Records aren't rewritten after they're accepted. A changed decision gets a
  new record that says which one it **supersedes**, and the old record's status
  becomes **Superseded by NNNN**.
- Write a record for a decision someone might later ask "why did we do it this
  way?" about. Routine choices don't need one.
- Records are public. Never describe a real person's job search or corpus:
  no counts, sizes, employers, roles, dates or history from a real install.
  Use general figures or `examples/sample-data`.
