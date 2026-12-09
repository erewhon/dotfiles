#!/usr/bin/env bash
# Reads the account's per-model weekly limits (the Fable allowance) from Anthropic's usage
# endpoint, the one Claude Code's /usage reads, and writes them to .scoped-cache.json beside the
# status line's cache. Claude Code's status line input carries only the overall 5-hour and 7-day
# limits. The status line script starts this in the background when the file is older than five
# minutes. The token is Claude Code's own and is sent only to api.anthropic.com.
#
# Cache: {"fable": 77, "fableResets": <ms>} (absent when the account has no Fable limit).
set -u

dir="$HOME/.claude/statusline"
out="$dir/.scoped-cache.json"
lock="$dir/.usage-poll.lock"

mkdir -p "$dir" || exit 1
# One poll at a time; a lock left by a killed poll is cleared after two minutes.
if ! mkdir "$lock" 2>/dev/null; then
  [ -n "$(find "$lock" -maxdepth 0 -mmin +2 2>/dev/null)" ] || exit 0
  rm -rf "$lock" && mkdir "$lock" 2>/dev/null || exit 0
fi
trap 'rm -rf "$lock"' EXIT

if [ "$(uname)" = Darwin ]; then
  creds=$(security find-generic-password -s "Claude Code-credentials" -w 2>/dev/null)
else
  creds=$(cat "$HOME/.claude/.credentials.json" 2>/dev/null)
fi
tok=$(printf '%s' "$creds" | jq -r '.claudeAiOauth.accessToken // empty' 2>/dev/null)
[ -n "$tok" ] || exit 0

body=$(curl -sf -m 15 https://api.anthropic.com/api/oauth/usage \
  -H "Authorization: Bearer $tok" -H "anthropic-beta: oauth-2025-04-20") || exit 0

# resets_at is ISO 8601 with fractions and an offset, which fromdateiso8601 refuses as is.
json=$(printf '%s' "$body" | jq -c '
  def ms: sub("\\.[0-9]+"; "") | sub("\\+00:00$"; "Z") | fromdateiso8601 * 1000;
  [.limits[]? | select(.kind == "weekly_scoped" and .scope.model.display_name == "Fable")][0] as $f
  | if $f then {fable: $f.percent, fableResets: ($f.resets_at | ms)} else {} end
' 2>/dev/null) || exit 0
[ -n "$json" ] || exit 0
printf '%s' "$json" > "$out.$$" && mv "$out.$$" "$out"
