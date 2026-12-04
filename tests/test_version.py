"""The version: one source, reported by the CLI and the installed package."""

import subprocess
import sys
from importlib.metadata import version

import resume_mcp


def test_the_installed_package_reports_the_source_version():
    # a mismatch means pyproject.toml stopped reading resume_mcp.__version__,
    # or the install is stale: rerun pip install -e .
    assert version("resume-mcp") == resume_mcp.__version__


def test_cli_prints_the_version():
    out = subprocess.run(
        [sys.executable, "-m", "resume_mcp.server", "--version"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert out.strip() == f"resume-mcp {resume_mcp.__version__}"
