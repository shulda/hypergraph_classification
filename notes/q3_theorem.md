# The three-colour classification (complete certificate census)

Status: computer-assisted theorem; positive constructions and Ramsey/forest obstruction lemmas proved mathematically. Local independent coverage check passed. This is not a computer-free necessity proof.

## Statement
Let P have exactly three named colours. Let T be any subset of the 15 multisets of four colours. K(T) consists of all finite complete symmetric P-coloured 3-uniform hypergraphs in which the four triple colours of each tetrahedron form a multiset in T. In particular every colour is allowed on a 3-set; this theorem does not impose separate constraints of size three.

The following are equivalent:
1. K(T) has AP.
2. K(T) has SAP.
3. At least one of the following descriptions holds.
   - There exists a colour c such that all multisets abcc, a,b in P, belong to T. Other tetrahedron types are arbitrary.
   - Up to a permutation of the colours, write P={s,d,e}. T contains exactly those tetrahedra with an even number of occurrences of s, except that either or both of deee and eeee may be forbidden. All other even-s tetrahedra are required; all odd-s tetrahedra are forbidden.

The second case gives exactly four inequivalent masks: 5293, 5805, 21677, 21867. The first gives 268 inequivalent masks. The two cases are disjoint. Consequently there are 272 homogeneous limits up to colour renaming, all countably infinite. None of the 752 bounded candidate classes has AP. Here "up to colour renaming" refers to the given coloured language, not arbitrary interdefinability of reducts.

## Existence
For the first family, fill each missing mixed triple with c; every new tetrahedron has at least two such triples, so this is a strong amalgam.

For the second family let pi(s)=1 and pi(d)=pi(e)=0. Given a one-point amalgamation diagram, the difference delta_ij=pi(a_ij)+pi(b_ij) is a coboundary on the complete graph of the base: its sum on each triangle is zero by comparing the two legal factor tetrahedra. Choose a vertex labelling z_i of parity values with delta_ij=z_i+z_j. Use s as representative of 1 and d of 0. Every completed tetrahedron has even parity, and any completed tetrahedron with no s has at least two d's. Hence neither optional prohibition is created. This gives SAP for all four choices. Bases of size at most one are trivial. The one-point reduction gives full SAP.

Count for first family: for each c, six of the 15 bits are required, so there are 512 labelled masks. A pair of constant colours requires eleven bits (16 masks); all three require fifteen (one mask). Inclusion-exclusion gives 1489 labelled masks. Under a transposition, a fixed mask has either the fixed colour constant or both swapped colours constant. There are 32 masks of the first sort (five cycles on remaining bits) and 8 of the second sort (three cycles on remaining bits); overlap one. Under a 3-cycle only the all-allowed mask is fixed. Burnside gives (1489+3*39+2*1)/6=268. Parity masks cannot have a constant colour since a,b of opposite parity forbid abcc. For the parity family, s is the unique singleton parity colour, and the optional forbidden multisets give distinct patterns up to swapping d,e: empty, one with multiplicities 3+1, one monochromatic, or both.

## Necessity: exhaustive certificate coverage, not trusting search completeness
The proof relies on the one-point CSP criterion and the Ramsey rectangle, forest, and parity-block lemmas recorded in WORKLOG.md and notes/sparse_obstructions.md. The new checker independently enumerates every labelled mask, quotients by S3, and demands a valid certificate for each of the 5728 resulting orbits. It checks every AP witness with explicit factor tetrahedra, distinct links, and all 3^n completions, regardless of how the witness was discovered. It checks constant and parity positive certificates, invokes the independent forest certificate checker, and directly searches for a valid Ramsey rectangle certificate for every otherwise uncovered negative mask. It fails on uncovered masks or conflicting statuses.

Coverage: 4260 unbounded finite AP witnesses from q3.cpp; 742 bounded finite AP witnesses from q3_bounded.cpp; 395 Ramsey rectangle certificates; 41 sparse certificates; one explicit C5 lift for mask 3551; seven new unbounded and ten new bounded SAT witnesses. Positive: 268 constant, four parity. Total 5456 non-AP and 272 SAP. No global proof relies on UNSAT responses or on extrapolation from passing small tests.

The last seven unbounded cases failed on diagrams with base n=6 (six masks) or n=8 (mask 5804). The bounded branch gave 752 -> 718 -> 333 -> 32 -> 10 under AP4 through AP7; the remaining ten have explicit witnesses on base n=6 (nine masks) or n=8 (15358). Stored SAT witnesses use lexicographic combinations, whereas the C++ generators use colexicographic combinations; the checker distinguishes them. The k field is only discovery metadata.

## Reproduce
Run bash reproduce-complete.sh /path/to/output. Requires Linux timeout, C++17 and Python 3 (do not run with -O). No SAT solver required for the proof audit. The script regenerates the large deterministic finite witness tables and checks the committed 17 SAT witnesses, sparse and parity tables. It outputs q3_full_classification.tsv (all orbits with certificate references), q3_positive.tsv, q3_ramsey_certificates.jsonl, and logs. The OPEN line printed by the imported sparse checker and results/q3_status.tsv are historical intermediate states, not the current classification. The final coverage line is authoritative.

The local end-to-end run passed. Expected table SHA256:
- q3_full_classification.tsv: c447a080e386cedffe4f8c8573c20c53225e2a1252b95afea8eed5a051456410
- q3_positive.tsv: 3f600cc4bfcc369eae293e7871f5c52991b2a0142a1babe3c84e1544676a64a3
- q3_ramsey_certificates.jsonl: 4e5f250da66ca2eb3e6796444abce4d5daf6f7a16fbc0003b0b2216e9050d42e

Discovery only (optional libz3.so.4): timeout 20s python3 src/targeted_sat.py --nmin 6 --nmax 8 --ms 900 --out /tmp/q3-unbounded.jsonl; timeout 20s python3 src/targeted_sat.py --nmin 6 --nmax 9 --ms 1000 --masks 5118 6654 7038 7102 7134 7150 7166 11262 15102 15358 --out /tmp/q3-bounded.jsonl. Use fresh output files (append semantics). Each SAT call is timed, each found witness flushed. Base factor legalities are encoded by one-hot colour variables and clauses forbidding illegal tetrahedra. For a general candidate, each z in P^n gives one clause requiring a violated edge. In parity cases one may fix a nonempty two-block cut by vertex symmetry and require both orientations impossible using only the D-coloured side: 2^k+2^(n-k) clauses suffice for this sufficient obstruction search. Solver UNSAT is not used as a certificate.
