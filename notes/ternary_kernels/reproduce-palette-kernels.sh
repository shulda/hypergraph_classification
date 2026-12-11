#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 2 ]; then echo "Usage: $0 verified-wave4-pool[.gz] new-output-directory" >&2; exit 2; fi
root=$(cd "$(dirname "$0")" && pwd)
input=$(realpath "$1"); mkdir -p "$2"; cd "$2"
case "$input" in *.gz) gzip -dc "$input" > pool.bin;; *) cp "$input" pool.bin;; esac
printf '%s  pool.bin\n' 8e33adcded87940efe57ddd28a9295f4338d16e0236d35caebb64fb21b6067fd | sha256sum -c -
g++ -O3 -std=c++17 "$root/palette_kernel_census.cpp" -o palette_kernel_census
g++ -O3 -std=c++17 "$root/palette_envelope6.cpp" -o palette_envelope6
g++ -O3 -std=c++17 "$root/audit_palette_census.cpp" -o audit_palette_census
timeout 15s ./palette_kernel_census pool.bin 2 0 full2 | tee full2.log
timeout 15s ./palette_kernel_census pool.bin 3 0 full3 | tee full3.log
timeout 15s ./palette_envelope6 full2.flags.tsv 0 env_full | tee env_full.log
timeout 25s ./audit_palette_census '' pool.bin | tee audit_palette_census.log
cp "$root/palette_sat_witnesses.jsonl" .
timeout 8s python3 "$root/audit_palette_sat.py" pool.bin | tee audit_palette_sat.log
timeout 8s python3 "$root/update_pool.py" pool.bin remaining.bin | tee update_pool.log
# gzip bytes can depend on Python/zlib versions; the uncompressed SHA is authoritative.
grep -v '  remaining.bin.gz$' "$root/kernel_census.sha256" | sha256sum -c -
echo 'PASS palette-kernel census, audited witness coverage and unrestricted exclusions'
