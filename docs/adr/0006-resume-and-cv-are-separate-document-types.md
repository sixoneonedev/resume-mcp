# 0006. Resume and CV are separate document types, each with its own page limit

- **Status:** Proposed
- **Date:** 2026-12-09

## Context

resume-mcp produces one kind of document: a resume. Two page limits apply to
it, and they're set in different places:

- **Tailored drafts** use `max_pages` in `check_file`. It defaults to `2`, and
  `0` turns it off. `check` and `check_draft` enforce it by rendering.
- **The base resume** has "two pages at most" written into the curator
  agent's instructions, and the person can't change it.

Some roles ask for a **CV** instead: complete history with no page limit,
including publications, patents, talks and education in full. This is common
in academic and research roles and in many countries outside the US. People
want to keep a CV current alongside their resume, and to produce either one, or
both, for a specific role.

## Decision

**Two document types, chosen per job.** Wherever the UI produces a document,
the person picks **resume**, **CV** or **both**:

- *Draft for one role:* the posting form has this choice, and the default comes
  from configuration.
- *Keep base documents current:* the curator keeps a base resume, a base CV,
  or both, each on the same cadence.

**Page limits by type**, configured in `curator.json`:

```json
"documents": {
  "resume": { "base": true, "base_max_pages": 2, "targeted_max_pages": 2 },
  "cv":     { "base": false }
}
```

- `base_max_pages`: the base resume's limit. Onboarding **asks** for it once
  and offers 2 as the default, and the person can change it later in
  settings. The curator reads it instead of a fixed "two pages".
- `targeted_max_pages`: the limit for resumes tailored to a role. It defaults
  to 2 and is configurable, and the posting form can override it for one draft.
- **CV: no page limit.** The setting doesn't exist for CVs, so it can't be
  turned on by mistake.
- `base`: which base documents the curator keeps.
- **Compatibility:** if `documents` is absent, `max_pages` in `check_file`
  still sets the tailored resume limit, so existing setups keep working. New
  setups write `documents` instead.

**What a CV changes for the agents:**

- The curator and drafter get a CV mode. Its writing rules include the whole
  history, keep older roles instead of cutting them, and list publications,
  patents, talks and education in full. Every line must still trace to the
  corpus, the facts file or the brag file.
- A CV has its own template (`cv_template_file`), next to the resume's
  `template_file`.
- Rules in `check_file` apply to both types unless a rule says
  `"applies_to": ["resume"]` or `["cv"]`. Fact rules apply to both, and some
  format rules may be resume-only.
- File names carry the type: `<date>-<company>-<role>-cv.md` and
  `<base name>_CV.md`. Two documents for one posting therefore never overwrite
  each other, and the tracker shows both on one row (see
  [0003](0003-tracker-derives-status-from-files.md)).
- When the person applies, they say which document they sent. `promote`
  copies only that one into the corpus.

## Alternatives considered

- **CV as a resume with the page limit turned off:** no new code, but the
  writing rules are opposites. A resume cuts toward the target; a CV keeps
  everything. One set of instructions can't do both well.
- **One page limit for everything:** simpler configuration, but a two-page
  tailored resume next to a one-page base resume (or the reverse) is a
  reasonable thing to want.
- **Ask for the page limit on every draft:** flexible, but tedious. A
  configured default with a per-draft override gives the same flexibility.

## Consequences

- The agents change, not only the UI. This needs its own milestone, with tests
  for the page settings and for rules that apply to only one type.
- "Both" doubles the drafting work for a posting: two agent runs and two
  checks.
- `max_pages` in `check_file` becomes a fallback. The README documents
  `documents` as the place to set page limits.
- Retention (see [0004](0004-retention-compresses-and-slims.md)) treats a
  posting's resume and CV as one job. It keeps the newest of each, and the PDF
  of whichever was sent.
