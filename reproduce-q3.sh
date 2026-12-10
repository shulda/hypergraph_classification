#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
g++ -O3 -std=c++17 "$root/src/q3.cpp" -o "$build/q3"
cd "$build"
timeout 20s ./q3 | tee q3_output.txt
timeout 15s python3 "$root/src/audit_q3.py" | tee audit_q3_output.txt
for f in q3_survivors.tsv q3_output.txt audit_q3_output.txt; do
  diff -u "$root/results/$f" "$f"
done
# Certificates can be copied to a caller-specified directory, if desired.
if [ "$#" -gt 0 ]; then
  cp q3_witnesses.tsv "$1/"
fi
