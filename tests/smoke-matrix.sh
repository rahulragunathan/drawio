#!/usr/bin/env bash
# smoke-matrix.sh — install this plugin in one agent tool and check its skill runs there.
#
#   bash tests/smoke-matrix.sh claude|codex|agy [--ref BRANCH]
#
# Claude Code loads a disposable snapshot of the checked-out commit with --plugin-dir. Codex and
# Antigravity install from GitHub, as a user would, at BRANCH (default: the checked-out branch, which must be pushed). One agent
# session then follows create-diagram in a fixture folder at a path with a space and writes each
# step's exit code to a file; this script checks those files, so the result does not depend on
# reading the agent's prose. Those files are the agent's own report: the script cannot see that
# the commands ran, or from which folder, beyond validating the .drawio it built.
#
# It runs a model session and changes the tool's plugin list, so it is not part of the test
# suite: run it before marking a PR ready (docs/CONTRIBUTING.md). The test install is removed at
# the end. Exit 0 when every check passed, 1 when one failed, 64 on usage.

set -uo pipefail

usage() { echo "usage: smoke-matrix.sh claude|codex|agy [--ref BRANCH]" >&2; exit 64; }
TOOL="${1:-}"; shift || true
REF=""
while [ $# -gt 0 ]; do
  case "$1" in
    --ref) case "${2-}" in ''|-*) usage ;; esac; REF="$2"; shift 2 ;;
    *) usage ;;
  esac
done
case "$TOOL" in claude|codex|agy) ;; *) usage ;; esac

CHECKOUT="$(cd -P "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
REPO_URL="https://github.com/rahulragunathan/drawio"
REF="${REF:-$(git -C "$CHECKOUT" symbolic-ref --quiet --short HEAD)}"
[ -n "$REF" ] || { echo "no branch checked out: pass --ref BRANCH (a pushed branch)" >&2; exit 64; }
# Every tool tests one commit: the checkout, clean, at the tip of the pushed branch.
TESTED="$(git -C "$CHECKOUT" rev-parse HEAD)" || exit 1
[ -z "$(git -C "$CHECKOUT" status --porcelain)" ] || { echo "the checkout has uncommitted changes; commit and push first" >&2; exit 1; }
# Checked against the repository the tools install from, not the checkout's origin.
REMOTE="$(git ls-remote "$REPO_URL" "refs/heads/$REF")" || { echo "cannot read $REPO_URL" >&2; exit 1; }
REMOTE="${REMOTE%%[[:space:]]*}"
[ "$REMOTE" = "$TESTED" ] || { echo "$REPO_URL's $REF (${REMOTE:-absent}) is not the checkout's HEAD ($TESTED); push first" >&2; exit 1; }
# The test install uses the real name, so a real install would be removed with it: refuse instead.
# A plugin list that cannot be read counts as installed: refuse rather than guess. An empty
# one, read without error, is a clean profile.
case "$TOOL" in
  codex) list="$(codex plugin list 2>/dev/null && codex plugin marketplace list 2>/dev/null)" \
           && ! printf '%s\n' "$list" | grep -E "^drawio@drawio([[:space:]]|$)|^drawio([[:space:]]|$)" >/dev/null \
           || { echo "drawio may already be installed in Codex (or its plugin list is unreadable); remove it first" >&2; exit 1; } ;;
  agy) list="$(agy plugin list 2>/dev/null)" && ! printf '%s\n' "$list" | grep "^- drawio " >/dev/null \
         || { echo "drawio may already be installed in Antigravity (or its plugin list is unreadable); remove it first" >&2; exit 1; } ;;
esac
WORK="$(mktemp -d "${TMPDIR:-/tmp}/smoke matrix.XXXXXX")" && [ -d "$WORK" ] || { echo "cannot create a temporary folder" >&2; exit 1; }
FIX="$WORK/fixture folder"
OUT="$FIX/smoke"
mkdir -p "$OUT"

uninstall() {
  local rc=0
  case "$TOOL" in
    codex) codex plugin remove drawio@drawio >/dev/null 2>&1 || rc=1
           codex plugin marketplace remove drawio >/dev/null 2>&1 || rc=1 ;;
    agy) agy plugin uninstall drawio >/dev/null 2>&1 || rc=1 ;;
  esac
  [ "$rc" = 0 ] || echo "FAIL the test install was not fully removed; check the tool's plugin list"
  return "$rc"
}
# On an early exit, clean up; the normal end calls uninstall itself and counts its result.
trap uninstall EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
case "$TOOL" in
  codex) codex plugin marketplace add rahulragunathan/drawio --ref "$REF" >/dev/null \
           && codex plugin add drawio@drawio >/dev/null || { echo "FAIL install"; exit 1; } ;;
  # `agy plugin install <url>` takes no branch, so the branch is cloned and installed from there.
  agy) git clone -q --depth 1 --branch "$REF" "$REPO_URL" "$WORK/src" \
         && [ "$(git -C "$WORK/src" rev-parse HEAD)" = "$TESTED" ] \
         && agy plugin install "$WORK/src" >/dev/null || { echo "FAIL install (or the branch moved)"; exit 1; } ;;
esac

PROMPT="This is an automated check of how the drawio plugin's create-diagram skill runs in this
tool. Work only inside the current folder. Run each step below as its own shell command. Name
every bundled file the way the skill names it, from its own folder. After each, write that
command's exit code, and nothing else, to the file named.
1. Search the icon catalog for redis, with the command the skill gives. Exit code to
   smoke/icons.rc.
2. Copy the skill's examples/build_three_tier_web.py to smoke/build.py, then run
   python3 build.py from inside smoke/, so it writes its .drawio file there. Exit code of the
   run to smoke/build.rc.
3. Validate the .drawio file step 2 wrote. Exit code to smoke/validate.rc.
Then stop. Do not change any other file."
cd "$FIX" || exit 1
session_rc=0
case "$TOOL" in
  # A disposable snapshot of the tested commit: the session reads the skill's files there
  # (--add-dir, since they sit outside the fixture), any write lands in the copy, not the
  # checkout, and it sees nothing git ignores. Read-only, Claude Code prompts on every copy out.
  claude) SNAP="$WORK/plugin"; mkdir -p "$SNAP" && git -C "$CHECKOUT" archive "$TESTED" | tar -x -C "$SNAP" \
            || { echo "FAIL cannot snapshot $TESTED"; exit 1; }
          claude -p --plugin-dir "$SNAP" --add-dir "$SNAP" --permission-mode acceptEdits --allowedTools Bash Read Write Skill -- "$PROMPT" > "$WORK/session.txt" 2>&1 < /dev/null || session_rc=$? ;;
  codex) codex exec --sandbox workspace-write --skip-git-repo-check -o "$WORK/session.txt" "$PROMPT" > "$WORK/session.log" 2>&1 < /dev/null || session_rc=$? ;;
  agy) agy -p "$PROMPT" --print-timeout 15m > "$WORK/session.txt" 2> "$WORK/session.log" < /dev/null || session_rc=$? ;;
esac

fails=0
if [ "$session_rc" = 0 ]; then echo "ok   the session exited 0"
else echo "FAIL the session exited $session_rc"; fails=$((fails + 1)); fi
check_rc() {
  local name="$1" got
  got=""   # only a plain file the session wrote counts; a link or a pipe does not
  if [ -f "$OUT/$name.rc" ] && [ ! -L "$OUT/$name.rc" ]; then got="$(head -c 16 -- "$OUT/$name.rc" | tr -d '[:space:]')"; fi
  if [ "$got" = 0 ]; then echo "ok   $name"; else echo "FAIL $name (exit code: ${got:-none written})"; fails=$((fails + 1)); fi
}
check_rc icons
check_rc build
check_rc validate
# The agent's exit codes are its own report; validate what it built here, from the checkout.
shopt -s nullglob; drawn=("$OUT"/*.drawio); shopt -u nullglob   # the folder is literal, only *.drawio globs
if [ "${#drawn[@]}" = 1 ] && [ -f "${drawn[0]}" ] && [ ! -L "${drawn[0]}" ] \
   && python3 -I "$CHECKOUT/skills/create-diagram/scripts/validate.py" "${drawn[0]}" >/dev/null; then
  echo "ok   the .drawio file it wrote validates clean"
else echo "FAIL not exactly one .drawio file in smoke/, or it does not validate"; fails=$((fails + 1)); fi
trap - EXIT
uninstall || fails=$((fails + 1))
echo "tested commit: $TESTED ($REF)"
if [ "$fails" -eq 0 ]; then rm -rf -- "$WORK"; exit 0; fi
echo "kept for inspection: $WORK (session transcript: $WORK/session.txt)"
exit 1
