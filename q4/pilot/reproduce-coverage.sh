#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
if [ "$#" -lt 1 ]; then echo 'usage: reproduce-coverage.sh OUTPUT [--full]' >&2; exit 2; fi
mkdir -p "$1"; build=$(cd "$1" && pwd)
mode=${2:---quick}
if [ "$mode" != --quick ] && [ "$mode" != --full ]; then exit 2; fi
bash "$root/reproduce4.sh" "$build"
mkdir -p "$build/q4/local_census" "$build/q4/coverage"
cp "$root"/q4/local_census/{census.py,strategies.jsonl,resume.jsonl,audit.py,audit_relative.py,positive.jsonl,audit_resume.py} "$build/q4/local_census/"
cp "$root"/q4/coverage/*.{py,cpp,tar.gz,sha256} "$build/q4/coverage/"
cp "$root"/q4/coverage/results_summary.tsv "$build/q4/coverage/expected_summary.tsv"
cd "$build/q4"
tar -xzf coverage/pilot_data.tar.gz -C coverage
tar -xzf coverage/count_logs.tar.gz -C coverage
timeout 10s python3 local_census/audit_resume.py
(cd local_census && timeout 5s python3 audit.py && timeout 5s python3 audit_relative.py)
timeout 20s python3 coverage/export_cubes.py
timeout 10s python3 coverage/mono_cubes.py
timeout 12s python3 coverage/compress_mono.py
timeout 12s python3 coverage/audit_mono.py
timeout 12s python3 coverage/audit_adaptive.py
timeout 8s python3 coverage/audit_target.py
python3 coverage/assemble.py
sha256sum -c coverage/corpus.sha256
for t in cover fixed check_cover filter_adaptive audit_residual; do g++ -O3 -std=c++17 -I. -I.. "coverage/$t.cpp" -o "coverage/$t"; done
if [ "$mode" = --full ]; then
  # Each fixed-point projection has a bounded timeout. Identity counts split into four-worker blocks.
  for b in 0 1 2 3; do
    timeout 90s bash -c 'pids=();for i in 0 1 2 3; do CUBE_FILE=coverage/cubes_final.tsv coverage/cover "$((1024*$1+i))" 256 4 > "coverage/final-$1-$i.tsv" & pids+=("$!"); done;for p in "${pids[@]}"; do wait "$p" || exit 1; done' x "$b"
  done
  for b in 0 1 2 3 4 5 6 7; do
    timeout 90s bash -c 'pids=();for i in 0 1 2 3; do coverage/check_cover "$((512*$1+i))" 128 4 > "coverage/check-$1-$i.tsv" & pids+=("$!"); done;for p in "${pids[@]}"; do wait "$p" || exit 1; done' x "$b"
  done
  CUBE_FILE=coverage/cubes_final.tsv FIXED_PREFIX=coverage/final_fixed timeout 45s python3 coverage/fixed.py
  timeout 20s coverage/fixed coverage/final_fixed-*.tsv > coverage/final_fixed_output.txt
  CUBE_FILE=coverage/cubes_final.tsv FIXED_PREFIX=coverage/bounded_fixed BOUNDED_ONLY=1 timeout 45s python3 coverage/fixed.py
  timeout 20s coverage/fixed coverage/bounded_fixed-*.tsv > coverage/bounded_fixed_output.txt
fi
python3 coverage/summarize.py | tee coverage/results_summary.tsv
diff -u coverage/expected_summary.tsv coverage/results_summary.tsv
