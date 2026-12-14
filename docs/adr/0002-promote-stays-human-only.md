# 0002. Promote stays human-only; the UI hands off the command

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

`promote` copies a draft into the corpus after the person applies with it.
From then on, the agents treat it as evidence for future drafts. The corpus is
only trustworthy if a person decides what goes in, so `promote` and `redo`
require an interactive terminal (`_require_terminal`) and have no `--yes`
bypass.

Reviewing and promoting is one of the main things the UI is for (see
[0001](0001-local-web-ui-in-the-package.md)), and a Promote button is the
obvious design. But the UI is a server on `127.0.0.1`, and any process on the
machine can send it requests. That includes an agent with shell access running
`curl`. A plain button endpoint would let an agent promote its own draft, which
is the thing the terminal rule exists to prevent.

## Decision

The UI does not promote. On a draft's page it shows the exact command, with a
copy button:

```
resume-mcp promote <draft> --no-pdf --data-dir <data dir>
```

The person runs it in their own terminal. `--no-pdf` keeps the PDF they
actually sent instead of re-rendering it. The UI then shows the draft as
promoted, because the tracker reads the provenance comment in the corpus (see
[0003](0003-tracker-derives-status-from-files.md)).

A one-click promote that only a person can trigger is tracked in
[#21](https://github.com/sixoneonedev/resume-mcp/issues/21) for a later
release. It needs its own record when it's designed.

## Alternatives considered

- **Promote button guarded by a per-session secret** kept in browser memory,
  plus a typed confirmation: one click for the person, and an agent can't
  produce the secret. It's deferred, not rejected. It needs security design
  and tests that the project shouldn't take on in the first UI release.
- **Native OS confirmation dialog raised by the server:** harder for an agent
  to get past, but platform-specific, and an awkward fit with a browser UI.
- **Drop the terminal rule:** simplest, but it gives up the guarantee that
  keeps the corpus trustworthy.

## Consequences

- The invariant in `CLAUDE.md` is unchanged, and the UI adds no new way into
  the corpus.
- Promotion costs a copy, a paste and a terminal window. That's acceptable
  because it happens once per application, not once per draft.
- The UI has to show clearly that a draft is *ready* to promote but not yet
  promoted, so the step isn't forgotten.
- When #21 is picked up, its record will supersede this one.
- If [#26](https://github.com/sixoneonedev/resume-mcp/issues/26) lands,
  promote keeps an existing PDF by default, and the handed-off command may
  drop `--no-pdf`.

## History

| Date | Event | By | Notes |
|---|---|---|---|
| 2026-12-09 | Proposed | msmekka | First draft. |
| 2026-12-14 | Approved with changes | msmekka | Added a Consequences bullet: if #26 lands, promote keeps an existing PDF by default and the handed-off command may drop `--no-pdf`. |
| 2026-12-14 | Accepted | msmekka | Merged in #28. |
