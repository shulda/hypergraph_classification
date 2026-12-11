#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
old=$(cd "$here/../endgame" && pwd)
input=$(realpath "$1"); mkdir -p "$2"; out=$(cd "$2" && pwd)
if [ -e "$out/input.bin" ]; then echo 'Use a fresh output directory' >&2; exit 2; fi
cd "$out"
if [[ "$input" == *.gz ]]; then gzip -dc "$input" >input.bin; else cp "$input" input.bin; fi
head -1 "$here/derived.sha256" | sha256sum -c -
tar -xzf "$here/certificates.tar.gz"
# Independent audit reconstructs the packet requirements; no discovery solver.
timeout 30s python3 "$here/audit_packets.py" input.bin after-packets.bin packet-reasons.tsv packet-all.jsonl
g++ -O3 -std=c++17 "$old/compile_rules.cpp" -o compile_rules
g++ -O3 -std=c++17 -pthread "$old/filter_rules.cpp" -o filter_rules
pool=after-packets.bin
for i in 1 2 3; do
  d=finite$i; dst=after-finite$i.bin; if [ "$i" = 3 ]; then dst=final.bin; fi
  python3 "$old/make_sources.py" "$d/sources.jsonl" "$d/input.txt"
  timeout 12s ./compile_rules "$d/input.txt" "$d/rules.txt"
  timeout 15s ./filter_rules "$pool" "$d/rules.txt" 0 "$(wc -l < "$d/rules.txt")" 4 "$d/reasons.bin" 2>"$d/reproduction-filter.log"
  timeout 30s python3 "$old/audit_transfer.py" "$pool" "$d" "$dst"
  pool="$dst"
done
sha256sum -c "$here/derived.sha256"
python3 - <<'PY'
import numpy as np
m=np.fromfile('final.bin',dtype='<u8');mono=sum(1<<i for i in [0,20,30,34]);assert len(m)==196380 and not np.any(m&mono);print('PASS: no unbounded residual mask; 196380 bounded open.')
PY
