#!/usr/bin/env bash
# Triggers the resume-curator agent headlessly.
#
# Safe to run more often than your cadence: the agent reads cadence_days from
# curator.json and declines to rebuild if the current base resume is still
# fresh. Firing monthly against a 90-day cadence is the intended setup -- it
# means a laptop asleep on the due date doesn't skip a quarter.
set -euo pipefail

CORPUS="${RESUME_MCP_DATA_DIR:-$HOME/resume-corpus}"
LOG="$CORPUS/logs/curator.log"

# A headless run can only reach its working directory and what --add-dir grants.
# output_dir often lives outside the corpus, and an unreadable base resume looks
# like a missing one, so grant it explicitly. Resolved the same way the server
# resolves it: curator.json's output_dir, ~ expanded, relative to the corpus.
OUTPUT_DIR="$(python3 - "$CORPUS" <<'PY'
import json, os, sys
corpus = sys.argv[1]
path = os.path.join(corpus, "curator.json")
config = json.load(open(path)) if os.path.exists(path) else {}
out = os.path.expanduser(str(config.get("output_dir", "base-resumes")))
print(out if os.path.isabs(out) else os.path.join(corpus, out))
PY
)"
mkdir -p "$OUTPUT_DIR"
mkdir -p "$(dirname "$LOG")"

{
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') triggering resume-curator ==="
  cd "$CORPUS"
  RESUME_MCP_DATA_DIR="$CORPUS" claude -p \
    "Use the resume-curator agent to refresh my base resume. Respect the cadence gate in curator.json -- if the current base resume is still within cadence, report that and stop." \
    --allowedTools Read Write Edit Glob Grep \
      mcp__resume__list_available_resumes \
      mcp__resume__retrieve_resume \
      mcp__resume__find_resume \
    --add-dir "$OUTPUT_DIR" \
    --permission-mode acceptEdits
  echo
} >> "$LOG" 2>&1
