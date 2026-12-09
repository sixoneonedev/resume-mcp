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
**Alternatives considered**, and **Consequences** (what gets easier, what gets
harder, what to watch).

## Process

- A record starts as **Proposed** in a PR and becomes **Accepted** when it
  merges.
- Records aren't rewritten after they're accepted. A changed decision gets a
  new record that says which one it **supersedes**, and the old record's status
  becomes **Superseded by NNNN**.
- Write a record for a decision someone might later ask "why did we do it this
  way?" about. Routine choices don't need one.
- Records are public. Never describe a real person's job search or corpus:
  no counts, sizes, employers, roles, dates or history from a real install.
  Use general figures or `examples/sample-data`.
