"""Independent arithmetic, using final canonical orbit audit results."""
import csv,re,sys
from pathlib import Path
D=Path(sys.argv[1]);v=(D/'audit-orbits-final.log').read_text();p=re.search(r'PASS canonical orbits (\d+) labelled mass (\d+) bounded orbits (\d+) bounded labelled mass (\d+)',v);assert p;o,l,bo,bl=map(int,p.groups());positive=5594095;pl=133836198;rows=[('negative',2**35-l-pl,1432772864-o-positive),('positive',pl,positive),('open',l,o),('bounded_open',bl,bo),('unbounded_open',l-bl,o-bo)]
assert rows==[(r['category'],int(r['labelled']),int(r['orbits'])) for r in csv.DictReader((D/'results_final.tsv').open(),delimiter='\t')];print('PASS final census',rows)
