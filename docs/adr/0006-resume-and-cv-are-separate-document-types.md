# 0006. Resume and CV are separate document types, each with its own page limit

- **Status:** Accepted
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
  "cv":     { "base": false, "max_pages": 35 }
}
```

- `base_max_pages`: the base resume's limit. Onboarding **asks** for it once
  and offers 2 as the default, and the person can change it later in
  settings. The curator reads it instead of a fixed "two pages".
- `targeted_max_pages`: the limit for resumes tailored to a role. It defaults
  to 2 and is configurable, and the posting form can override it for one draft.
- **CV: a safety cap, not a length target.** `max_pages` for a CV defaults to
  35, which is above even a long academic CV, so it trips only when something
  has gone wrong (an agent repeating sections or padding). `check` fails a CV
  above it.
  - **The agent never trims a CV to fit.** Cutting a CV drops real history.
    When a CV is over the cap, the agent stops and reports, and the person
    decides.
  - **Going over takes a person's acknowledgment, for that one document.** The
    person confirms in the UI, or runs `check --allow-long`. That writes
    `<!-- Length acknowledged: <pages> pages, <date> -->` into the draft, so
    later checks pass and the decision stays on record next to the document.
    The acknowledgment covers only the length it names: if the document grows
    past it, `check` fails again.
  - **The guard is a person, not the flag.** The acknowledgment is a comment
    line in a plain file, so an agent that can write files could add it
    without any flag. Hiding or gating the flag can't prevent that. The cap is
    error detection. The protection is the two steps only a person takes:
    reading the PDF before sending it, and `promote`, which already requires
    an interactive terminal ([0002](0002-promote-stays-human-only.md)).
    Three things support it:
    - **`--allow-long` is hidden** from `--help` and usage errors, so it isn't
      offered as a routine way to make a failing check pass. It is documented
      in the README's section on the CV cap and in this record, which are
      public. Hiding it is for tidiness, not to keep it from agents.
    - **`--allow-long` requires an interactive terminal,** the same check
      `promote` uses, so a headless agent run can't use it as a shortcut. It
      doesn't stop a direct write to the file.
    - **`promote` shows the acknowledgment.** If a document carries a
      `Length acknowledged` line, or is over its cap, `promote` shows that
      above its confirmation prompt. An acknowledgment that slipped in, or was
      forgotten, is seen by a person before the document becomes evidence.
  - **An agent never writes the acknowledgment.** The agents' instructions
    say so, and say that the cap is a ceiling for catching errors, not a
    length to aim for.
- **Repetition check, both types:** `check` fails near-duplicate bullets. Page
  count is a blunt signal, and a runaway usually shows up first as the same
  bullet or role appearing twice.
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
- When the person applies, they say which document or documents they sent.
  `promote` copies each one they name into the corpus. A sent CV is the
  fullest corpus entry the person has, so it shouldn't be left out because a
  resume went with it.

## Alternatives considered

- **CV as a resume with the page limit turned off:** no new code, but the
  writing rules are opposites. A resume cuts toward the target; a CV keeps
  everything. One set of instructions can't do both well.
- **No limit for CVs:** a CV can't be cut down by mistake, but nothing stops
  a runaway draft. That was the first proposal; it was replaced in review with
  the cap and the acknowledged override.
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
  posting's resume and CV as one job and applies its per-status rules to each
  type. The sent-PDF record can name both if both were sent.
- The 35-page cap won't catch a CV that grows from 5 pages to 15 because of an
  error. The repetition check is the main guard there, and the cap is the
  backstop.

## History

| Date | Event | By | Notes |
|---|---|---|---|
| 2026-12-09 | Proposed | msmekka | First draft. |
| 2026-12-14 | Approved with changes | msmekka | CV gets a 35-page safety cap instead of no limit; going over needs a person's acknowledgment, recorded in the draft, and agents never trim a CV to fit or acknowledge it themselves. Added a near-duplicate-bullet check for both types. A person can promote both documents if both were sent. Retention follows 0004's per-status rules for each type. |
| 2026-12-14 | Approved with changes | msmekka | `--allow-long` is a hidden option: left out of `--help` and usage errors, documented only in the README's CV-cap section. The over-cap failure message points to the UI confirmation. |
| 2026-12-14 | Approved with changes | msmekka | Corrected the `--allow-long` bullet: the ADR and README are public, so hiding the flag doesn't keep it from agents, and an agent could write the acknowledgment line directly. The guard is human-in-the-loop: the flag stays hidden for tidiness, requires an interactive terminal, and `promote` shows any length acknowledgment before the person confirms. |
| 2026-12-14 | Accepted | msmekka | Merged in #28. |
