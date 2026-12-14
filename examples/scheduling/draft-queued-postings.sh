#!/usr/bin/env bash
# Drafts a resume for each queued posting with the resume-drafter agent.
#
# Postings arrive through the queue_posting MCP tool (from a job-search task such
# as a scheduled Claude Desktop run). Each one is drafted in its own headless
# session; on success the posting and the agent's report move to done/. A
# failed run leaves the posting queued, so the next trigger retries it.
set -euo pipefail

CORPUS="${RESUME_MCP_DATA_DIR:-$HOME/resume-corpus}"
LOG="$CORPUS/logs/drafter.log"

# Resolved the same way the server resolves them: curator.json, ~ expanded,
# relative paths against the corpus.
{ read -r OUTPUT_DIR; read -r POSTINGS_DIR; } < <(python3 - "$CORPUS" <<'PY'
import json, os, sys
corpus = sys.argv[1]
path = os.path.join(corpus, "curator.json")
config = json.load(open(path)) if os.path.exists(path) else {}
for key, default in (("output_dir", "base-resumes"), ("postings_dir", "postings")):
    p = os.path.expanduser(str(config.get(key, default)))
    print(p if os.path.isabs(p) else os.path.join(corpus, p))
PY
)
mkdir -p "$OUTPUT_DIR" "$POSTINGS_DIR/done" "$(dirname "$LOG")"

# The agent checks and renders with the resume-mcp CLI. Put it on PATH so the
# allowed Bash commands below match what the agent runs.
if [[ -n "${RESUME_MCP_BIN:-}" ]]; then
  PATH="$(dirname "$RESUME_MCP_BIN"):$PATH"
fi

notify() {
  command -v osascript >/dev/null || return 0
  osascript -e "display notification \"$1\" with title \"Resume drafter\"" || true
}

shopt -s nullglob
for posting in "$POSTINGS_DIR"/*.md; do
  name="$(basename "$posting" .md)"
  report="$POSTINGS_DIR/done/$name.report.md"
  # The in-progress report lives in logs/, not done/: a session that finds a
  # .tmp next to finished reports reads it as another drafter at work.
  tmp="$(dirname "$LOG")/$name.report.tmp"
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') drafting $name ===" >> "$LOG"
  if (cd "$CORPUS" && RESUME_MCP_DATA_DIR="$CORPUS" claude -p \
      "You are the scheduled drafter, started by draft-queued-postings.sh. No one will answer questions, and no other drafter is running: the newest 'drafting' line in logs/drafter.log is this run. Skip any CLAUDE.md steps meant for interactive sessions. Start the resume-drafter agent now to draft a resume for the job posting in $posting. The posting's full text is in that file; its URL is in the Posting comment at the top. Once the draft is saved, end your reply with one line: DRAFT: followed by the draft's absolute path." \
      --allowedTools Read Edit Glob Grep \
        "Bash(resume-mcp check:*)" "Bash(resume-mcp render:*)" \
        mcp__resume__list_available_resumes \
        mcp__resume__retrieve_resume \
        mcp__resume__find_resume \
        mcp__resume__get_facts \
        mcp__resume__check_draft \
        mcp__resume__draft_resume \
      --add-dir "$OUTPUT_DIR" \
      --permission-mode acceptEdits) > "$tmp" 2>> "$LOG" \
    && grep -qE "^DRAFT: $OUTPUT_DIR/.+\.md[[:space:]]*$" "$tmp"; then
    mv "$tmp" "$report"
    mv "$posting" "$POSTINGS_DIR/done/"
    cat "$report" >> "$LOG"
    notify "Draft ready: $name"
  else
    # Exit 0 with no DRAFT: line (the agent stopped to ask, say) is a failure
    # too. The line stands in for looking at OUTPUT_DIR, which launchd's shell
    # often can't read: macOS privacy controls cover ~/Documents.
    if [[ -s "$tmp" ]]; then cat "$tmp" >> "$LOG"; fi
    rm -f "$tmp"
    echo "failed: no DRAFT: line in the report; $name stays queued" >> "$LOG"
    notify "Draft failed: $name (see logs/drafter.log)"
  fi
done
