#!/usr/bin/env bash
# The repo's definition of done. Run by hand, or by the Stop hook with --hook.
# Exit 2 on failure: Claude Code only blocks finishing on 2, not on 1.
cd "$(dirname "$0")/.." || exit 2

# Fill these in for each repo. Leave a step empty if the repo doesn't have it.
TEST_CMD="uv run --quiet pytest -q"
LINT_CMD="uv run --quiet ruff check src tests scripts"
TYPECHECK_CMD="uv run --quiet python -m src.scenario"

MAX_TRIES=3
hook=0
[ "$1" = "--hook" ] && hook=1

if [ -z "$TEST_CMD$LINT_CMD$TYPECHECK_CMD" ]; then
  msg="check.sh has no commands set, so nothing was verified."
  if [ "$hook" = 1 ]; then
    echo "{\"systemMessage\": \"$msg\"}"
    exit 0
  fi
  echo "$msg" >&2
  exit 2
fi

# Changes when the code changes, so an unchanged tree isn't tested again.
fingerprint() {
  git rev-parse --is-inside-work-tree >/dev/null 2>&1 || return 1
  {
    git rev-parse HEAD
    git status --porcelain
    git diff
    git diff --cached
    git ls-files -o --exclude-standard -z | xargs -0 cat
  } </dev/null 2>/dev/null | cksum
}

if [ "$hook" = 1 ]; then
  session=$(sed -n 's/.*"session_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  repo=$(pwd | cksum | cut -d' ' -f1)
  passed="${TMPDIR:-/tmp}/check-$repo.passed"
  tries="${TMPDIR:-/tmp}/check-$repo-${session:-none}.tries"
  now=$(fingerprint) && [ "$now" = "$(cat "$passed" 2>/dev/null)" ] && exit 0
fi

log=$(mktemp)
trap 'rm -f "$log"' EXIT
failed=0
for cmd in "$TEST_CMD" "$LINT_CMD" "$TYPECHECK_CMD"; do
  [ -n "$cmd" ] || continue
  echo "\$ $cmd" >>"$log"
  bash -c "$cmd" </dev/null >>"$log" 2>&1 || { failed=1; echo "FAILED: $cmd" >>"$log"; }
done

if [ "$failed" = 0 ]; then
  if [ "$hook" = 1 ]; then
    rm -f "$tries"
    fingerprint >"$passed"
  else
    cat "$log"
  fi
  exit 0
fi

if [ "$hook" = 1 ]; then
  n=$(( $(cat "$tries" 2>/dev/null || echo 0) + 1 ))
  if [ "$n" -ge "$MAX_TRIES" ]; then
    rm -f "$tries"
    echo "{\"systemMessage\": \"Checks still fail after $MAX_TRIES tries. Not done: run scripts/check.sh.\"}"
    exit 0
  fi
  echo "$n" >"$tries"
fi
tail -n 60 "$log" >&2
exit 2
