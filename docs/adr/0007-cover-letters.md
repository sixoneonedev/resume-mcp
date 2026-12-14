# 0007. Cover letters are a third document type that may read their paired draft

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

Many applications ask for a cover letter. It's written for one posting, it's
short, and it has to agree with the resume or CV sent with it: same titles,
same dates, same numbers.

[0006](0006-resume-and-cv-are-separate-document-types.md) adds document types
with their own settings, so a cover letter fits as a third type. One rule
doesn't fit as it stands: **generated output is never input to another
draft.** Drafts live in `output_dir` so that model phrasing can't become
evidence and drift further with each generation. A cover letter written
without looking at its paired resume, though, can contradict it, for example
by leading with an achievement the resume cut, or by rounding a number
differently.

A corpus may already contain cover letters a person wrote and sent. Those are
human-written evidence like any promoted resume, and they show how the person
writes in prose.

## Decision

**Cover letter is a third document type.** The document picker offers resume,
CV and cover letter in any combination, for one role. There's no base cover
letter: a letter is only ever for one posting.

**Sources:**

- **Evidence**, the same as for any draft: the corpus, the facts file and the
  brag file. Every claim in the letter must trace to one of them.
- **Voice:** cover letters already in the corpus, used for tone and structure
  only, never copied as text.
- **Consistency:** the paired draft for the same posting, when one exists.
  This is a **narrow exception** to the derived-output rule, like the
  curator's permission to read its previous base resume only for its age. The
  letter may read the paired draft only to check that it agrees with it, and
  to avoid leading with something the draft cut. A claim that appears only in
  the draft and in no source doesn't go in the letter.
- **Not used:** web research about the company. The posting text is the only
  outside input, so nothing unverified reaches the letter.

**Settings** go under 0006's `documents`:

```json
"cover_letter": { "max_pages": 1, "max_words": 400 }
```

`check` enforces both. The rules in `check_file` apply to cover letters
unless a rule's `applies_to` leaves them out. Fact rules apply to all three
types.

**Files and workflow:**

- The file name ends in `-cover-letter.md`, alongside the posting's other
  drafts.
- There is a cover letter template (`cover_letter_template_file`).
- When the posting names no hiring manager, the letter uses a placeholder
  greeting that `check` flags, so the person fills it in or chooses a generic
  greeting before sending.
- A letter that was sent can be promoted like a resume, so it becomes
  evidence and a voice example for later letters.
- **The document type is stored in the corpus index** (`config.json`), not in
  the provenance comment. `promote` records it for new entries. Cover letters
  already in a corpus were usually converted from original files in
  `source-resumes/`. They have no provenance comment, and `redo` refuses
  converted files, so a type kept in provenance could never reach them. For
  existing entries, the corpus health check guesses the type once from the
  name (for example `Cover` or `CoverLetter`), and a person confirms each
  guess.

## Alternatives considered

- **Write the letter without reading the paired draft:** keeps the
  derived-output rule absolute, but risks a letter that contradicts the
  resume sent with it. Every claim must trace to sources anyway, so reading
  the draft only for agreement adds no unverified evidence.
- **Write the resume and the letter in one agent run:** consistent by
  construction, but it ties the letter to a resume run, and a letter on its
  own (for a resume already sent) is a real need.
- **Use web research for company context:** livelier letters, but unverified
  claims about the company or the person's interest in it, which is the kind
  of thing the checks exist to stop.

## Consequences

- The drafter gets a cover-letter mode with its own writing rules (one page,
  one story the posting cares about, no repeating the resume line by line).
- Tests cover the exception: a letter must fail review if a claim appears
  only in the paired draft.
- The tracker shows the letter on the posting's row. Retention (see
  [0004](0004-retention-compresses-and-slims.md)) applies its per-status rules
  to the letter like any other document type.
- Promoted letters make the corpus mixed. `list_available_resumes` and the
  agents need to tell letters from resumes so a letter's prose isn't mistaken
  for resume bullets. They read the type from the corpus index. Until a
  person confirms the guessed type of an existing entry, the health check
  lists it as unconfirmed.

## History

| Date | Event | By | Notes |
|---|---|---|---|
| 2026-12-09 | Proposed | msmekka | First draft. |
| 2026-12-14 | Approved with changes | msmekka | Retention follows 0004's per-status rules for letters. The document type is stored in the corpus index, not the provenance comment, because converted cover letters have no provenance and `redo` refuses them; existing entries get a one-time guess from the name that a person confirms. |
| 2026-12-14 | Accepted | msmekka | Merged in #28. |
