#!/bin/sh
# Runs every check. The Python checks and the web checks run at the same time.
# The Python test files run in groups of two, six groups at the same time.
# The tests must run at least 90% of each file, counted in lines and in branches.
cd "$(dirname "$0")" || exit 1
log=$(mktemp -d)
rm -rf coverage web/coverage && mkdir coverage
( uv run ruff check . && uv run ruff format --check . &&
  ls tests/test_*.py | xargs -n 2 -P 6 uv run coverage run -m pytest -q -p no:cacheprovider &&
  uv run coverage combine -q && uv run coverage report >coverage/report.txt && cat coverage/report.txt &&
  awk '/%$/ && $NF+0 < 90 { print "Below 90%: " $1; low = 1 } END { exit low }' coverage/report.txt ) >"$log/py" 2>&1 & py=$!
( cd web && pnpm exec tsc -b && pnpm exec vitest run && pnpm exec vite build --sourcemap hidden &&
  pnpm exec playwright test && node coverage.mjs ) >"$log/web" 2>&1 & web=$!
wait $py; a=$?
wait $web; b=$?
cat "$log/py" "$log/web"; rm -r "$log"
[ $a -eq 0 ] && [ $b -eq 0 ] && echo "ALL CHECKS PASS" || { echo "CHECKS FAIL (python $a, web $b)"; exit 1; }
