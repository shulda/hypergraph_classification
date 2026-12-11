#!/usr/bin/env bash
# Audit stored witnesses and regenerate the exact wave-4 residual from wave 3.
set -euo pipefail
[[ $# == 2 ]] || { echo "usage: $0 VERIFIED_WAVE3_POOL[.gz] NEW_OUTPUT_DIRECTORY" >&2; exit 2; }
root=$(cd "$(dirname "$0")" && pwd)
q4=$root/q4
src=$q4/coverage/wave4
old=$q4/coverage/wave3
input=$(realpath "$1")
mkdir -p "$2"; out=$(cd "$2" && pwd)
cd "$out"
[[ ! -e input.bin ]] || { echo 'use a fresh output directory' >&2; exit 2; }
if [[ $input == *.gz ]]; then gzip -dc "$input" > input.bin; else cp "$input" input.bin; fi
head -n1 "$src/remaining.sha256" | sha256sum -c -
timeout 15s g++ -O3 -std=c++17 "$old/audit_orbits.cpp" -o audit_orbits
timeout 10s ./audit_orbits input.bin
timeout 15s g++ -O3 -std=c++17 "$old/compile_rules.cpp" -o compile_rules
timeout 15s g++ -O3 -std=c++17 -pthread "$old/filter_rules.cpp" -o filter_rules
timeout 15s g++ -O3 -std=c++17 "$old/audit_reasons.cpp" -o audit_reasons
cp "$q4/audit_cubes.py" "$old/audit_rules.py" .
tar -xzf "$src/witnesses.tar.gz"
mkdir -p union3
cp batch3/w*.jsonl union3/
cp minbatch3/w0.jsonl union3/w4.jsonl
stage(){
  local w=$1 dir=$2 prev=$3
  python3 "$src/compile_sources.py" "$w" "$dir"
  timeout 12s ./compile_rules "$dir/sources.txt" "$dir/rules.txt"
  local n=$(wc -l < "$dir/sources.jsonl")
  timeout 30s python3 audit_rules.py "$dir" 0 "$n"
  timeout 15s ./filter_rules "$prev" "$dir/rules.txt" 0 "$(wc -l < "$dir/rules.txt")" 4 "$dir/reasons.bin" > "$dir/filter.log" 2>&1
  tail -1 "$dir/filter.log"
  timeout 10s ./audit_reasons "$prev" "$dir/rules.txt" "$dir/reasons.bin" "$dir/remaining.bin"
  timeout 10s ./audit_orbits "$dir/remaining.bin"
}
stage batch1 b1 input.bin
stage batch2 b2 b1/remaining.bin
stage minbatch bmin b2/remaining.bin
stage union3 b3all bmin/remaining.bin
sha256sum -c "$src/remaining.sha256"
echo 'PASS wave4 reproduction'
