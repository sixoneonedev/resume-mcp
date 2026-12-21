"""The draft checker: rules from check_file, page length, and where it runs."""

import argparse
import asyncio
import json

import pytest
from fastmcp import Client

from resume_mcp import server as s

GOOD = """<!-- Generated: 2026-11-02 | Tailored for: EM at Acme -->

**Pat Example**

**Engineering Leader | Platform**

Somewhere, OR | pat@example.com

**SUMMARY**

Built a platform before the term existed.

**EXPERIENCE**

**Acme** | Jan 2020 – Jul 2026

*Director, Platform* | Jan 2024 – Jul 2026

* Led the platform team.
"""

RULES = {
    "max_pages": 0,
    "rules": [
        {
            "id": "contact",
            "message": "contact line",
            "require": r"^Somewhere, OR \| pat@example\.com$",
        },
        {"id": "bullets", "message": "use * bullets", "forbid": r"^- "},
        {
            "id": "tagline",
            "message": "no colon tagline",
            "forbid": r"\A\s*\*\*[^*\n]+\*\*\s*\n\s*\*\*[^*\n|]*:",
        },
        {
            "id": "role",
            "message": "role line format",
            "forbid": r"^\*[^*|\n]+ (?:[A-Z][a-z]{2} )?\d{4} ?[–-] ?[^*\n]+\*$",
        },
        {
            "id": "term",
            "message": "once, summary only",
            "pattern": "before the term existed",
            "ignore_case": True,
            "max": 1,
            "only_in": "SUMMARY",
        },
    ],
}


@pytest.fixture
def corpus(tmp_path):
    data = tmp_path / "data"
    s.configure(data)
    output = tmp_path / "base-resumes"
    (data / "checks.json").write_text(json.dumps(RULES))
    (data / "curator.json").write_text(
        json.dumps({"output_dir": str(output), "check_file": "checks.json"})
    )
    (output / "jobs").mkdir(parents=True)
    return data, output / "jobs"


def problems(text: str, rules=RULES) -> list[tuple[int, str]]:
    return s.check_text(text, rules)


def test_a_draft_that_follows_the_rules_passes():
    assert problems(GOOD) == []


def test_forbid_reports_each_match_on_its_own_line():
    bad = GOOD.replace("* Led the platform team.", "- Led the platform team.\n- Hired.")
    assert [n for n, _ in problems(bad)] == [19, 20]


def test_require_fails_when_the_pattern_is_missing():
    bad = GOOD.replace(
        "Somewhere, OR | pat@example.com", "Somewhere | pat@example.com | x.com"
    )
    assert problems(bad) == [(0, "[contact] contact line")]


def test_a_rule_anchored_at_the_top_points_at_the_offending_line():
    bad = GOOD.replace(
        "**Engineering Leader | Platform**", "**Engineering Leader: Platform**"
    )
    assert problems(bad) == [(5, "[tagline] no colon tagline")]


def test_comments_are_ignored_but_line_numbers_survive():
    bad = GOOD.replace(
        "<!-- Generated", "<!-- - not a bullet\n- still a comment -->\n<!-- Generated"
    )
    assert problems(bad) == []
    assert [n for n, _ in problems(bad.replace("* Led", "- Led"))] == [21]


def test_only_in_and_max_flag_repeats_outside_the_section_once():
    bad = GOOD.replace(
        "* Led the platform team.", "* Led a platform before the term existed."
    )
    assert problems(bad) == [(19, "[term] once, summary only (only in SUMMARY)")]


def test_markdown_headings_count_as_sections():
    text = "# Pat\n\n## Summary\n\nBuilt it before the term existed.\n"
    rules = {"rules": [RULES["rules"][4]]}
    assert problems(text, rules) == []


def test_an_invalid_pattern_is_reported_not_raised():
    found = problems(GOOD, {"rules": [{"id": "bad", "forbid": "("}]})
    assert len(found) == 1 and found[0][1].startswith("[bad] invalid pattern")


def test_check_resume_explains_missing_or_broken_rules(corpus):
    data, jobs = corpus
    draft = jobs / "d.md"
    draft.write_text(GOOD)
    assert s.check_resume(draft) == ([], [])
    (data / "checks.json").write_text("{not json")
    found, notes = s.check_resume(draft)
    assert found == [] and "not valid JSON" in notes[0]
    (data / "curator.json").write_text(json.dumps({}))
    found, notes = s.check_resume(draft)
    assert "no check_file" in notes[0]


def test_page_limit_renders_without_touching_pdf_dir(corpus, monkeypatch):
    data, jobs = corpus
    draft = jobs / "d.md"
    draft.write_text(GOOD)
    rules = dict(RULES, max_pages=2)
    (data / "checks.json").write_text(json.dumps(rules))
    monkeypatch.setattr(s, "count_pages", lambda path: 3)
    assert s.check_resume(draft)[0] == ["[pages] renders to 3 pages; at most 2"]
    monkeypatch.setattr(s, "count_pages", lambda path: 2)
    assert s.check_resume(draft) == ([], [])


def test_page_limit_is_noted_when_rendering_is_unavailable(corpus, monkeypatch):
    data, jobs = corpus
    draft = jobs / "d.md"
    draft.write_text(GOOD)
    (data / "checks.json").write_text(json.dumps(dict(RULES, max_pages=2)))

    def broken(path):
        raise s.RenderError("pandoc is not installed")

    monkeypatch.setattr(s, "count_pages", broken)
    found, notes = s.check_resume(draft)
    assert found == [] and notes == ["page length not checked: pandoc is not installed"]


def test_cmd_check_finds_a_draft_by_words_and_sets_the_exit_code(corpus, capsys):
    data, jobs = corpus
    (jobs / "2026-11-02-acme-em.md").write_text(GOOD.replace("* Led", "- Led"))
    run = lambda name: s.cmd_check(argparse.Namespace(data_dir=str(data), name=name))
    assert run("acme em") == 1
    out = capsys.readouterr().out
    assert "1 problem(s)" in out and "line 19: [bullets] use * bullets" in out
    (jobs / "2026-11-02-acme-em.md").write_text(GOOD)
    assert run("acme em") == 0
    assert "no problems found" in capsys.readouterr().out


def test_a_check_that_could_not_measure_pages_is_not_a_pass(
    corpus, capsys, monkeypatch
):
    data, jobs = corpus
    (jobs / "2026-11-02-acme-em.md").write_text(GOOD)
    (data / "checks.json").write_text(json.dumps(dict(RULES, max_pages=2)))

    def broken(path):
        raise s.RenderError("pandoc is not installed")

    monkeypatch.setattr(s, "count_pages", broken)
    run = s.cmd_check(argparse.Namespace(data_dir=str(data), name="acme em"))
    out = capsys.readouterr().out
    assert run == 1
    assert "Check: incomplete" in out and "no problems found" not in out


def test_check_names_the_folder_when_it_has_no_curator_json(tmp_path, monkeypatch):
    data = tmp_path / "not-the-data-folder"
    s.configure(data)
    draft = tmp_path / "d.md"
    draft.write_text(GOOD)
    monkeypatch.setattr(s.shutil, "which", lambda name: f"/usr/bin/{name}")
    found, notes = s.check_resume(draft)
    # one note: the render error says no curator.json was read and how to point
    # at the right folder, not to set style_dir in a file that isn't there
    assert found == [] and len(notes) == 1
    assert notes[0].startswith("page length not checked: resume.css not found")
    assert f"no curator.json in {data}" in notes[0] and "--data-dir" in notes[0]
    assert "Set style_dir" not in notes[0]
    assert s.format_check(found, notes).startswith("Check: incomplete")


def call(tool: str, **arguments) -> str:
    async def go():
        async with Client(s.mcp) as client:
            return (await client.call_tool(tool, arguments)).content[0].text

    return asyncio.run(go())


def test_check_draft_tool_checks_text_that_was_never_saved(corpus):
    _, jobs = corpus
    assert call("check_draft", markdown=GOOD) == "Check: no problems found."
    text = call("check_draft", markdown=GOOD.replace("* Led", "- Led"))
    assert "1 problem(s)" in text and "line 19: [bullets]" in text
    assert not list(jobs.iterdir())  # checking writes nothing to the output folder


def test_draft_resume_reports_the_check_with_the_saved_draft(corpus):
    text = call(
        "draft_resume",
        company="Acme",
        role="EM",
        markdown=GOOD.replace("* Led", "- Led"),
    )
    assert text.startswith("Draft saved to") and "[bullets] use * bullets" in text
