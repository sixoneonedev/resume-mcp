"""The MCP tools, called the way a client calls them: through the protocol."""

import asyncio
import json

import pytest
from fastmcp import Client

from resume_mcp import server as s

PLATFORM = """**Pat Example**

* Built a CI/CD platform serving 2,500+ engineers.
* Led hybrid RAG retrieval work in C++ and Python.
* Moved storage workloads to the cloud.
"""

MANAGER = """**Pat Example**

* Managed a team of 6 across 3 countries.
"""


@pytest.fixture
def corpus(tmp_path):
    data = tmp_path / "data"
    s.configure(data)
    output = tmp_path / "base-resumes"
    (data / "curator.json").write_text(json.dumps({"output_dir": str(output)}))
    (s.CORPUS_DIR / "Pat_Platform.md").write_text(PLATFORM, encoding="utf-8")
    (s.CORPUS_DIR / "Pat_Manager.md").write_text(MANAGER, encoding="utf-8")
    s.save_index({"Pat_Platform": "Pat_Platform.md", "Pat_Manager": "Pat_Manager.md"})
    return data, output


def call(tool: str, **arguments) -> str:
    """Calls one tool over an in-memory MCP session and returns its text."""

    async def go():
        async with Client(s.mcp) as client:
            result = await client.call_tool(tool, arguments)
            return result.content[0].text

    return asyncio.run(go())


def list_tools():
    async def go():
        async with Client(s.mcp) as client:
            return await client.list_tools()

    return asyncio.run(go())


# --------DISCOVERY-------------
def test_server_exposes_exactly_the_documented_tools(corpus):
    names = {tool.name for tool in list_tools()}
    assert names == {
        "list_available_resumes",
        "retrieve_resume",
        "find_resume",
        "get_facts",
        "check_draft",
        "draft_resume",
        "queue_posting",
    }


def test_every_tool_declares_its_annotations(corpus):
    tools = {tool.name: tool.annotations for tool in list_tools()}
    for name in (
        "list_available_resumes",
        "retrieve_resume",
        "find_resume",
        "get_facts",
        "check_draft",
    ):
        ann = tools[name]
        assert ann.read_only_hint is True, name
        assert ann.destructive_hint is False, name
        assert ann.idempotent_hint is True, name
        assert ann.open_world_hint is False, name
    for name in ("draft_resume", "queue_posting"):
        ann = tools[name]
        assert ann.read_only_hint is False, name
        assert ann.destructive_hint is False, name  # never overwrites an earlier file
        assert ann.idempotent_hint is False, name  # each call writes a new file
        assert ann.open_world_hint is False, name


# --------READ TOOLS-------------
def test_list_available_resumes_names_every_indexed_variant(corpus):
    text = call("list_available_resumes")
    assert " - Pat_Platform" in text and " - Pat_Manager" in text


def test_list_available_resumes_on_an_empty_corpus(corpus):
    s.save_index({})
    assert "No resumes found" in call("list_available_resumes")


def test_list_ignores_files_that_are_not_indexed(corpus):
    # a stray file in markdown-resumes/ must not reach an agent as evidence
    (s.CORPUS_DIR / "Stray_Draft.md").write_text("* Invented claim.")
    assert "Stray_Draft" not in call("list_available_resumes")


def test_retrieve_resume_returns_the_full_markdown(corpus):
    assert call("retrieve_resume", resume_name="Pat_Platform") == PLATFORM


def test_retrieve_resume_names_the_choices_when_unknown(corpus):
    text = call("retrieve_resume", resume_name="Nobody")
    assert "not found" in text and "Pat_Platform" in text


def test_retrieve_resume_refuses_unindexed_files(corpus):
    (s.CORPUS_DIR / "Stray_Draft.md").write_text("* Invented claim.")
    assert "not found" in call("retrieve_resume", resume_name="Stray_Draft")


def test_retrieve_resume_reports_a_missing_markdown_file(corpus):
    (s.CORPUS_DIR / "Pat_Manager.md").unlink()
    assert "could not be localized" in call(
        "retrieve_resume", resume_name="Pat_Manager"
    )


# --------SEARCH-------------
def test_find_resume_matches_whole_words_with_excerpts(corpus):
    text = call("find_resume", query_string="RAG")
    assert " - Pat_Platform" in text
    assert "hybrid RAG retrieval" in text
    assert "storage" not in text  #'RAG' inside 'storage' is not a match
    assert "Pat_Manager" not in text


@pytest.mark.parametrize("term", ["C++", "CI/CD", "2,500+"])
def test_find_resume_handles_punctuated_terms(corpus, term):
    assert " - Pat_Platform" in call("find_resume", query_string=term)


def test_find_resume_is_case_insensitive_and_matches_names(corpus):
    assert " - Pat_Manager" in call("find_resume", query_string="countries")
    assert " - Pat_Manager" in call("find_resume", query_string="pat_manager")


def test_find_resume_explains_substring_only_matches(corpus):
    text = call("find_resume", query_string="stor")
    assert "no whole-word match" in text and "1 variant(s)" in text


def test_find_resume_with_no_match_or_no_query(corpus):
    assert "No resumes match" in call("find_resume", query_string="Kubernetes")
    assert "Please provide" in call("find_resume", query_string="   ")


# --------FACTS-------------
def test_get_facts_over_the_protocol(corpus):
    data, output = corpus
    assert "No facts file is configured" in call("get_facts")
    (data / "curator.json").write_text(
        json.dumps({"output_dir": str(output), "facts_file": "facts.md"})
    )
    (data / "facts.md").write_text("- **Team:** 6 across 3 countries.\n")
    assert call("get_facts") == "- **Team:** 6 across 3 countries.\n"


# --------DRAFTING-------------
def test_draft_resume_writes_outside_the_corpus_with_a_header(corpus):
    _, output = corpus
    text = call(
        "draft_resume",
        company="Acme Corp",
        role="Staff Engineer",
        markdown="**Pat Example**\n\n* Led things.",
        job_url="https://acme.example/jobs/1",
    )
    drafts = list((output / "jobs").glob("*.md"))
    assert len(drafts) == 1
    draft = drafts[0]
    assert draft.name.endswith("-acme-corp-staff-engineer.md")
    assert str(draft) in text and f"resume-mcp promote {draft.stem}" in text
    body = draft.read_text()
    assert "Tailored for: Staff Engineer at Acme Corp" in body
    assert "Posting: https://acme.example/jobs/1" in body
    assert "Not corpus evidence" in body
    assert body.rstrip().endswith("* Led things.")
    # drafts never enter the index
    assert set(s.load_index()) == {"Pat_Platform", "Pat_Manager"}


def test_draft_resume_never_overwrites_a_same_day_draft(corpus):
    _, output = corpus
    for _ in range(3):
        call("draft_resume", company="Acme", role="EM", markdown="* One.")
    endings = {p.name.split("-acme-em")[1] for p in (output / "jobs").glob("*.md")}
    assert endings == {".md", "-2.md", "-3.md"}


def test_draft_resume_refuses_empty_markdown(corpus):
    _, output = corpus
    assert "markdown is empty" in call(
        "draft_resume", company="Acme", role="EM", markdown="  \n"
    )
    assert not (output / "jobs").exists()


def test_draft_resume_refuses_an_output_dir_inside_the_corpus(corpus):
    data, _ = corpus
    inside = s.CORPUS_DIR / "generated"
    (data / "curator.json").write_text(json.dumps({"output_dir": str(inside)}))
    assert call(
        "draft_resume", company="Acme", role="EM", markdown="* One."
    ).startswith("Refused")
    assert not inside.exists()


# --------QUEUE-------------
def test_queue_posting_writes_the_posting_to_the_data_dir(corpus):
    data, output = corpus
    text = call(
        "queue_posting",
        company="Acme Co",
        role="EM, Platform",
        posting_text="We need a platform leader.",
        job_url="https://acme.example/1",
    )
    queued = list((data / "postings").glob("*.md"))
    assert len(queued) == 1 and queued[0].name.endswith("-acme-co-em-platform.md")
    body = queued[0].read_text()
    assert "<!-- Posting: https://acme.example/1 -->" in body
    assert body.rstrip().endswith("We need a platform leader.")
    assert str(queued[0]) in text and not output.exists()  # no draft yet


def test_queue_posting_does_not_queue_the_same_posting_twice(corpus):
    data, _ = corpus
    call("queue_posting", company="Acme", role="EM", posting_text="text")
    queued = next((data / "postings").glob("*.md"))
    (data / "postings" / "done").mkdir()
    queued.rename(data / "postings" / "done" / queued.name)  # already drafted
    assert call(
        "queue_posting", company="Acme", role="EM", posting_text="text"
    ).startswith("Already queued")
    assert not list((data / "postings").glob("*.md"))


def test_queue_posting_refuses_empty_text_and_honors_postings_dir(corpus, tmp_path):
    data, output = corpus
    assert call(
        "queue_posting", company="Acme", role="EM", posting_text=" "
    ).startswith("Error")
    (data / "curator.json").write_text(
        json.dumps({"output_dir": str(output), "postings_dir": str(tmp_path / "q")})
    )
    call("queue_posting", company="Acme", role="EM", posting_text="text")
    assert len(list((tmp_path / "q").glob("*.md"))) == 1
