#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
if [ "$#" -ne 2 ]; then echo "usage: $0 VERIFIED_INPUT_POOL[.gz] NEW_OUTPUT_DIRECTORY" >&2; exit 2; fi
input=$(realpath "$1"); mkdir -p "$2"; d=$(cd "$2" && pwd); cd "$d"
if [ -e pool.bin ]; then echo 'Use a fresh output directory' >&2; exit 2; fi
case "$input" in *.gz) gzip -dc "$input" > pool.bin;; *) cp "$input" pool.bin;; esac
# The input is the authoritative preceding checkpoint.
printf '%s  pool.bin\n' a8b72a286eb3653e72f63772f9f14dfe6ee5fea6bb87d48e652f60d621d28ca7 | sha256sum -c -
tar -xzf "$root/certificates.tar.gz"
for x in two_palettes three_palettes three_three compile_rules filter_rules; do
  timeout 30s g++ -O3 -std=c++17 -pthread "$root/$x.cpp" -o "$x"
done
# Rerun the bounded block-template discovery. Its completeness is not needed for
# negative certificates; check the literal witnesses independently.
timeout 10s ./two_palettes pool.bin two_recomputed.tsv 0 8
diff -u two_full.tsv two_recomputed.tsv
timeout 15s python "$root/audit_blocks2.py" pool.bin two_full.tsv after_two.bin
timeout 12s ./three_palettes after_two.bin three_recomputed.tsv 0 10
diff -u three_full.tsv three_recomputed.tsv
timeout 15s python "$root/audit_blocks3.py" after_two.bin three_full.tsv after_three.bin
timeout 12s ./three_three after_three.bin both3_recomputed.tsv 0 10
diff -u both3_full.tsv both3_recomputed.tsv
timeout 15s python "$root/audit_blocks33.py" after_three.bin both3_full.tsv after_both3.bin
# All finite witnesses are explicit. Verification does not use SAT, timeout
# responses, or any assumptions about greedy factor minimization.
prev=after_both3.bin
for i in 1 2 3; do
  rd=batch${i}_rules
  python "$root/make_sources.py" "$rd/sources.jsonl" "$rd/sources.txt"
  timeout 10s ./compile_rules "$rd/sources.txt" "$rd/rules.txt"
  timeout 15s ./filter_rules "$prev" "$rd/rules.txt" 0 "$(wc -l < "$rd/rules.txt")" 4 "$rd/reasons.bin"
  timeout 50s python "$root/audit_transfer.py" "$prev" "$rd" "after_batch${i}.bin"
  prev=after_batch${i}.bin
done
sha256sum -c "$root/derived.sha256"
echo 'PASS: endgame reproduction, all explicit block and finite witnesses, every credited elimination and checkpoint hash.'
