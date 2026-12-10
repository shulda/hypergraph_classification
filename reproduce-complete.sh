#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
# Optional persistent output directory, otherwise use a temporary directory.
if [ "$#" -gt 0 ]; then
  mkdir -p "$1"; build=$(cd "$1" && pwd)
else
  build=$(mktemp -d); trap 'rm -rf "$build"' EXIT
fi
cd "$build"
g++ -O3 -std=c++17 "$root/src/q3.cpp" -o q3
g++ -O3 -std=c++17 "$root/src/q3_bounded.cpp" -o q3_bounded
timeout 30s ./q3 | tee q3_output.txt
timeout 20s ./q3_bounded | tee q3_bounded_output.txt
timeout 30s python3 "$root/src/audit_complete.py" "$build" | tee audit_complete_output.txt
# The audit verifies the coverage and all certificates, not just output counts.
for f in q3_output.txt q3_bounded_output.txt audit_complete_output.txt; do
  diff -u "$root/results/$f" "$f"
done
sha256sum q3_full_classification.tsv q3_positive.tsv q3_ramsey_certificates.jsonl
