"""Rebuild the union of verified labelled cubes in a deterministic order."""
from pathlib import Path
for out,inputs in [('cubes_mono.tsv',['cubes.tsv','mono_reduced.tsv']),('cubes_final.tsv',['cubes_mono.tsv','adaptive_cubes.tsv','target_cubes.tsv'])]:
 rows={tuple(l.split()) for f in inputs for l in open(Path('coverage')/f)}
 with open(Path('coverage')/out,'w') as f:
  for k,a,b in sorted(rows,key=lambda r:((int(r[1])|int(r[2])).bit_count(),r)):f.write(f'{k}\t{a}\t{b}\n')
 print(out,len(rows),'positive',sum(k=='P' for k,a,b in rows))
