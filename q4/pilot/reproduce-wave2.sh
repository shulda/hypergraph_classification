#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
if [[ $# -lt 1 ]]; then echo 'usage: reproduce-wave2.sh OUTPUT [--quick|--full|--staged]' >&2; exit 2; fi
mkdir -p "$1"; build=$(cd "$1" && pwd); mode=${2:---quick}
[[ "$mode" == --quick || "$mode" == --full || "$mode" == --staged ]]
if [[ "$mode" != --staged ]]; then timeout 240s bash "$root/reproduce-wave.sh" "$build" --quick; fi
cd "$build/q4"
echo 'aaa1388095f3f8ea782d636519959e2adaaa8fc62916818cba912e3f2dd2ffd0  coverage/next/cubes_wave_sat.tsv' | sha256sum -c -
D=coverage/wave2; src="$root/q4/coverage/wave2"; mkdir -p "$D"
for f in "$src"/*.{py,tar.gz,sha256}; do [[ -e "$f" ]] && cp "$f" "$D/"; done
cp "$src/results_final.tsv" "$D/expected_results.tsv"
for t in ap6 sat count; do tar xzf "$D/wave2-$t.tar.gz" -C "$D"; done
PYTHONPATH=coverage timeout 35s python3 coverage/next/audit_wave.py --wave "$D/all" --corpus coverage/next/cubes_wave_sat.tsv --out "$D/cubes_ap6.tsv" --witnesses "$D/ap6_witnesses.jsonl"
timeout 35s python3 "$D/audit_new.py" "$D/cubes_ap6.tsv" "$D/cubes_final.tsv" "$D/reuse.jsonl" "$D"/sat[0-3].jsonl "$D/hard.jsonl" "$D"/par_*.jsonl
(cd "$D" && sha256sum -c corpus.sha256)
for t in filter_pool fixed_direct; do g++ -O3 -march=native -std=c++17 -I. -I.. "coverage/next/$t.cpp" -o "$D/$t"; done
g++ -O3 -march=native -std=c++17 -pthread -I. -I.. coverage/next/cover_index.cpp -o "$D/cover_index"
g++ -O3 -march=native -std=c++17 coverage/audit_residual.cpp -o "$D/audit_residual"
python3 - <<'PY'
from pathlib import Path
import concurrent.futures,subprocess,csv,json
D=Path('coverage/wave2');xs=list(map(int,(D/'complete_prefixes.txt').read_text().split())); assert len(xs)==25
expected={int(r['prefix']) for pat in ['pilot?.tsv','batch?.tsv'] for p in D.glob(pat) for r in csv.DictReader(p.open(),delimiter='\t') if r['complete']=='1'};assert set(xs)==expected

def run(i):
 c=subprocess.run(['timeout','8s',str(D/'audit_residual'),str(D/'cubes_ap6.tsv'),str(i),str(D/'all'/f'{i}.open.txt')],capture_output=True,text=True,check=True);return c.stdout
with concurrent.futures.ThreadPoolExecutor(4) as ex:out=list(ex.map(run,xs))
assert ''.join(out)==(D/'audit_complete.tsv').read_text();print('PASS complete shards',len(xs))
PY
timeout 20s "$D/filter_pool" "$D/cubes_ap6.tsv" coverage/wave-new/*.open.txt "$D/all/"*.open.txt > "$D/check_pool.txt"
timeout 20s "$D/filter_pool" "$D/cubes_final.tsv" "$D/pool_unbounded.txt" > "$D/check_pool_final.txt"
python3 - <<'PY'
from pathlib import Path
import json
D=Path('coverage/wave2');read=lambda p:set(map(int,(D/p).read_text().split()));mono=(1<<0)|(1<<20)|(1<<30)|(1<<34);pool=read('check_pool.txt');assert len(pool)==77397 and pool==read('pool.txt');xs={x for x in pool if x&mono};assert len(xs)==48427 and xs==read('pool_unbounded.txt');remaining=read('check_pool_final.txt');assert len(remaining)==30586 and remaining==read('pool_final.txt');claim=set().union(*(read(p.name) for p in D.glob('sat[0-3].remaining.txt')));assert remaining<=claim<=xs
hard={r['mask'] for r in map(json.loads,(D/'hard_input.jsonl').open())};assert not (hard&remaining);print('PASS independent pool comparison')
PY
if [[ "$mode" == --full ]]; then
 for b in 0 1 2 3; do timeout 90s "$D/cover_index" "$D/cubes_final.tsv" "$((1024*b))" "$((1024*(b+1)))" 4 > "$D/count-$b.tsv"; done
 timeout 20s "$D/fixed_direct" "$D/cubes_final.tsv" > "$D/fixed_final.tsv"
fi
cp "$D/expected_results.tsv" "$D/results_final.tsv"
python3 "$D/summarize.py"
diff -u "$D/expected_results.tsv" "$D/results_final.tsv"
