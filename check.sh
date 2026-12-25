#!/bin/sh
# Runs every check. The Python checks and the web checks run at the same time.
# The Python test files run in groups of two, six groups at the same time.
cd "$(dirname "$0")" || exit 1
log=$(mktemp -d)
( uv run ruff check . && uv run ruff format --check . &&
  ls tests/test_*.py | xargs -n 2 -P 6 uv run pytest -q -p no:cacheprovider ) >"$log/py" 2>&1 & py=$!
( cd web && pnpm exec tsc -b && pnpm exec vitest run && pnpm exec vite build && pnpm exec playwright test ) >"$log/web" 2>&1 & web=$!
wait $py; a=$?
wait $web; b=$?
cat "$log/py" "$log/web"; rm -r "$log"
[ $a -eq 0 ] && [ $b -eq 0 ] && echo "ALL CHECKS PASS" || { echo "CHECKS FAIL (python $a, web $b)"; exit 1; }
