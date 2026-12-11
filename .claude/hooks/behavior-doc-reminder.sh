#!/usr/bin/env bash
# Keeps docs/BEHAVIOR.md in step with the change log (rule in docs/BEHAVIOR.md section 14).
# PostToolUse (Write|Edit): an edit to docs/change-log/ gets a reminder.
# PreToolUse (Bash): a git commit with the change log staged but not BEHAVIOR.md gets a reminder.
# Never blocks: an episode batch entry needs no BEHAVIOR.md change.
input=$(cat)
event=$(jq -r '.hook_event_name // empty' <<<"$input")
msg="docs/BEHAVIOR.md must describe the code as it is. If this change-log entry changes anything it describes (a contract, slot, playlist, file, limit or trap), update docs/BEHAVIOR.md and its Last reviewed date in the same change; if not, say so in your reply."

remind() {
  jq -n --arg e "$1" --arg c "$msg" '{hookSpecificOutput: {hookEventName: $e, additionalContext: $c}}'
}

case "$event" in
  PostToolUse)
    path=$(jq -r '.tool_input.file_path // empty' <<<"$input")
    [[ "$path" == */docs/change-log/20*.md ]] && remind PostToolUse
    ;;
  PreToolUse)
    cmd=$(jq -r '.tool_input.command // empty' <<<"$input")
    [[ "$cmd" == *"git commit"* ]] || exit 0
    dir=$(jq -r '.cwd // empty' <<<"$input")
    staged=$(git -C "${dir:-.}" diff --cached --name-only 2>/dev/null)
    # The hook runs before the command, so files a "git add ... && git commit" or "commit -a"
    # would stage are not staged yet: count every changed file then (a reminder may be spare).
    if [[ "$cmd" == *"git add"* || "$cmd" =~ commit.*\ (-[a-zA-Z]*a[a-zA-Z]*|--all)(\ |$) ]]; then
      staged+=$'\n'$(git -C "${dir:-.}" status --porcelain 2>/dev/null | cut -c4-)
    fi
    grep -q '^docs/change-log/20' <<<"$staged" && ! grep -qx 'docs/BEHAVIOR.md' <<<"$staged" && remind PreToolUse
    ;;
esac
exit 0
