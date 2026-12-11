# Parity kernels: pair and bridge obstructions, and closure of the q=4 parity sector

2026-12-11. Main scope: complete symmetric triple colourings, tetrahedron constraints T, all colours permitted on three vertices. A parity quotient is a nonconstant map pi:P -> F2 for which every allowed tetrahedron has even pi-sum. This note gives human necessary conditions valid in arbitrary finite palettes, then a finite certificate census for q=4. It does not assert that every AP class has a parity quotient. Completion obstacles for arbitrary partial structures are not the subject of these arguments.

## 1. Common setup

Let P=C disjoint union D be the two nonempty fibres of a parity quotient. Complement pi if necessary so pi(C)=1 and pi(D)=0. Fix s in C, and assume

* ssss belongs to T;
* ssab belongs to T for every a,b in D.

These hypotheses are explicit kernel bits, not a consequence of parity alone. All old structures constructed below use only s and D, even if C has other colours. For an amalgamation over a base A, use links a_ij,b_ij and unknown z_i=colour(x,y,i). Every strong completion must satisfy pi(z_i)+pi(z_j)=pi(a_ij)+pi(b_ij). If the right side is the cut of a nontrivial two-block partition B0,B1, the z parities are constant on each block and opposite across blocks. Thus one entire block uses only D. The two links differ on every cross-block edge, so identification is impossible and any failure proves non-AP (not just non-SAP).

Two elementary Ramsey constructions will be used. For each fixed finite set L of edge labels and positive integer k:

(A) For sufficiently large N there is an L-labeling of K_{N,N} such that every rectangle X times Y with |X|,|Y| >= ceil(N/k) contains every label. Independent uniform labels suffice by the union bound |L| 2^(2N) (1-1/|L|)^(ceil(N/k)^2) -> 0; singleton L immediate.

(B) There is an arbitrarily large triangle-free graph with edges labeled by L such that every subset of >= ceil(N/k) vertices contains an edge of every label. For example sample edges independently with probability N^(-4/5), assigning independent uniform labels. In each such subset the expected number of edges of a fixed label is Omega(N^(6/5)); Chernoff and the union bound over |L|2^N events give more than N edges in every subset with probability tending to one. The expected number of triangles is O(N^(3/5)); Markov gives fewer than N triangles with probability tending to one. Delete at most one edge from each original triangle; every required label survives. (No need for higher girth here.)

Use L=D^2 (ordered labels) and k=|D|. These probability arguments prove existence of a finite witness, not a small uniform size bound.

## 2. Pair obstruction lemma (proved)

Under the common setup, AP implies that some u,v in D satisfy abuv in T for all a,b in D (a common pair). There is no requirement that u=v.

Proof: two blocks B0,B1, each divided into two parts of size N. Write b_i for the block bit, e_i for the part bit. Colour the entire base by s. In the first link use s exactly on pairs with e_i=e_j and otherwise any D-colour; in the second use s exactly when e_i+b_i=e_j+b_j (mod 2). Thus every link triangle has either zero or two D-edges, so each factor tetrahedron is ssss or ssab. In each block the edges between its two parts have both link colours in D; label them independently by the pairs from construction (A). All choices elsewhere are arbitrary subject to the given parities. The link parity difference is the cut b. One block in any completion must use only D. By pigeonhole, each part of that block has >=ceil(N/|D|) vertices of one common z-colour, say u on the left and v on the right. Every old pair a,b occurs between these two sets. The corresponding completed tetrahedra force every abuv. This proves necessity by contraposition. QED.

## 3. Monochromatic bridge obstruction lemma (proved)

Under the common setup, suppose there are u,v in D (possibly equal) such that vvvv and uuva for every a in D are allowed. Then AP implies that there is a *diagonal* common pair: some d in D with abdd allowed for every a,b in D. Notice that the bridge assumptions can be weaker than the existence of a common pair having a monochromatic endpoint.

Proof: in each of two blocks put an independent labeled triangle-free graph as in (B). On its edges put the ordered D^2 labels on the two links; on its nonedges put (s,s). Across blocks the first link is s, second link u. Set the base triple's parity equal to the sum of the three first-link parities, taking colour s for parity 1 and v for parity 0. For every base tetrahedron the parity sum is zero since every link edge occurs twice among its four triangles. As base colours are only s,v, its possible types ssss, ssvv, vvvv are legal.

Within a block, a link triangle has k<=2 D-edges. If k=0 the base triple is s and the factor tetrahedron is ssss; if k=1 the base triple is v and the type is ssav; if k=2 the base triple is s and the type is ssab. For mixed triangles there is exactly one within-block edge. If it is a nonedge, base colour s and old pair (s,s), the two factor types are ssss and ssuu. If it is a graph edge, base colour v, the first factor has ssav, the second uuva (for its corresponding old D-colour a). All legal. The link parity difference is again the block cut. A putative completion must use only D on one block. By (B), a large monochromatic set of vertices in this block contains every ordered D^2 label, forcing abdd for its colour d. QED.

## 4. Ordered bridge without a monochromatic D-colour (proved)

Under the common setup it suffices instead to have u,v,w in D with v!=w, and

* uuva and uuwa for every a in D;
* vvvw and vvww.

Then AP again implies a diagonal common pair in D. (No monochromatic tetrahedron in D is required.)

Proof: same link construction as section 3, with cross links (s,u). Choose a linear order within each block. The base parity is again given by the first link. A parity-1 triple has colour s. A parity-0 triple within one block has exactly one graph edge, since its graph is triangle-free. If that edge is ij and the third vertex k is larger than min(i,j), colour the triple v; otherwise colour it w. For a parity-0 mixed triple use v if it has two vertices in B0, and w if two in B1. This is a rule on unordered triples using an auxiliary order; no order is assumed to belong to the language. The factor-legality audit from section 3 works for either base D-colour. For a mixed graph-edge triangle the required type in the second factor is uuva or uuwa. All other factor types have two or four copies of s.

Every base tetrahedron has even parity. If it has an s-face, it has two or four s-faces, legal by the common setup. If all four faces are in D, distinguish:
- four vertices in one block: each triple contains exactly one graph edge. Double counting implies exactly two graph edges on the four vertices, which must be disjoint. The graph edge containing the least vertex contributes two v-faces; the other edge contributes at least one w-face (its triple with the least vertex). Thus the type is vvvw or vvww.
- three vertices in one block and one in the other: all three mixed faces in D would require a graph triangle in the first block, impossible.
- two vertices in each block: both within-block pairs must be graph edges, and the type is vvww.
This covers all tetrahedra. The same cut and monochromatic-set contradiction as in section 3 proves the lemma. QED.

In particular, when |D|>=3 and all nonmonochromatic types within D are allowed, choose distinct u,v,w in D. The ordered bridge hypotheses are automatic. If C={s} and the only restrictions besides parity are arbitrary prohibitions of monochromatic tetrahedra in D, AP is equivalent to allowing at least one such monochromatic type (under the common setup). Necessity follows from the lemma because abdd with a=b=d demands dddd. For sufficiency, any d with dddd allowed is a universal diagonal for D, and representatives s,d give the usual parity SAP construction: the link parity difference is a coboundary on the complete base; assign a fixed representative to each bit, then all new mixed types are legal, including ssss. Empty/one-point bases are trivial. This corollary works at arbitrary palette size >=4.

## 5. q=4 exact certificate census

Input: canonical sorted uint64 allowed masks, SHA256 d6715e5ed498d740aaae4087ccb912ea333d09401120a772166a2b9e50e261fc, from commit eedd62d. 1,092,252 residual orbits, of which 637,128 unbounded. Of these 4,469 unbounded masks have a nontrivial even quotient. The initial screening enumerates all seven cuts modulo complement, both fibre orientations and all s, common pairs and bridges. 4,127 pair certificates and 145 monochromatic bridge certificates (2.25s, 5s cap); 197 remain. The ordered bridge version was found later; it also directly handles five of those 197, including four masks already settled by finite witnesses. No double credit. The last unresolved mask 6086637274 is precisely s=2, D={0,1,3}, all nonmono D-types, ssss and all ssab, with all D-monochromes forbidden. Its non-AP follows from section 4.

Finite discovery: explicit SAT encodings of two links and base triple colours, local legalities, all completions ruled out. Require link difference to be a chosen nontrivial two-block cut. Consider two orientations of the cut's completion parity, so at n with sizes k,n-k the number of forbidden-completion clauses is |C|^k|D|^(n-k)+|D|^k|C|^(n-k); at n<=12 balanced singleton 2*3^6=1458. Symmetries: vertex labels fix cut sizes, complement quotient of parity, input masks already modulo S4. First 24-mask random pilot (seed 20261211, 4 workers, 200ms solver timeout, 8s soft/12s outer) found 23. Full 197-mask run balanced cuts (5,2),(6,3),(7,3),(8,4), 200ms solver,16s worker/20s outer, 9.57s elapsed: 184 SAT witnesses (n=5:28,6:96,8:60),13 unresolved. Deeper run (9,4),(10,5),(11,5),(12,6),800ms solver,15s worker/20s outer,6.89s elapsed: 12 SAT witnesses (n=10:9,12:3). These runs are targeted searches, not complete AP_n tests. In particular UNSAT for 6086637274 at those cuts is not a global positive claim. Full discovery logs and explicit witnesses archived. All outputs flushed as found. No use of UNSAT or unknown as a negative or positive certificate.

Independent `audit.py` checks all 4272 original combinatorial certificates, last nonmono certificate, all five extra ordered-bridge certificates, and all 196 literal finite witnesses. For finite witnesses, explicitly reconstruct both factors and enumerate all full-colour assignments via recursion, pruning only when a fully assigned edge constraint fails; no parity or SAT shortcuts. 8,121 nodes in aggregate, all fail; unequal links exclude identification. Independently recompute all even cuts on the input list, check coverage equals all 4,469 unbounded parity masks, and remove precisely them. Initial 10s and25s audit attempts timed out because a membership test recomputed a million-element set difference for every witness; replacing it by two membership tests (no mathematical change) gives PASS in 2.51s, 10s cap. Remaining 1,087,783 masks, 632,659 unbounded.

### Secondary transfer to the unrestricted palette

Compile exact obstruction rules from the 184 witnesses with base n<=8 using the prior wave3 compiler (full 4^n possible completions, no parity restriction). 4,404 distinct labelled rules, max540 minimal completion terms. 0.73s (10s cap). Use the prior bitset filter globally: 119,867 new removals, 44,129 bounded, 0.23s total (10s cap). Independent NumPy verifier reconstructs factor type sets from explicit factors, enumerates all 4^n assignments, minimizes and compares every rule and its colour images, checks every individual removal reason. 10-source pilot 1.35s/5s cap; full 5.22s/25s cap. Final 967,916 orbits (556,921 unbounded,410,995 bounded). Explicit check of all nontrivial parity cuts finds NONE among final residual, including bounded cases. No attempt to transfer the twelve larger witnesses to unrestricted masks; 4^12 enumeration unnecessary for their own parity certificates.

Combining with the previously audited coverage and positive families: the entire q4 parity sector is classified. Its only AP orbits are the already proved rank-one representative constructions (268 split1+3 and72 split2+2) and the full F2^2 cocycle (1), all infinite and SAP. This conclusion relies on the earlier certified census, not on independently rerunning all historical exclusions. Neither constant nor the two local fibre families have a nontrivial parity quotient. No assertion about AP of the remaining nonparity masks.

## 6. Three-colour palette pilot (separate)

On 500 evenly spaced masks from the sorted unbounded pool after the parity exclusions (prior to shared unrestricted transfer), use exact previous AP5 flags for s=3 and group by normalized K=T intersect hit_2(S). Select from old flag file, preserving source row order. Generalize the existing envelope search to 81-bit assignment tables and S={0,1,2}; test all 45,475 vertex-orbits of K4 unordered pair patterns incl. diagonal. Pilot limit 8s. 1,771 marked AP5 options, 1,768 kernels, 1,769 envelope calls, 1,520 failures, 249 passing leaves/marked options, 186 classes with any AP6-passing palette. 0.42s elapsed. Independent verifier rechecks all 500 AP4/AP5 flags, 1,520 explicit failures, all 249 leaves by 10^6 labeled patterns each, and coverage; 1.81s/12s cap. This is a finite palette result, not an unrestricted AP verdict or positive SAP proof. No palette exclusions credited to global status. Grouping barely helps here: 1,771 vs1,769 calls; not worth full q4 run solely for compression. For q5 size3 leaves17 outside bits and may be more useful. Strong 2-palettes already excluded on entire residual by previous audited run.

## 7. Reproduction and next step

Run `bash reproduce.sh VERIFIED_POOL[.gz] NEW_OUTPUT_DIRECTORY` from the directory containing this note; requires Python3/NumPy, C++17 and existing versioned wave3 compiler/filter and palette census source. Verification does not use Z3. `certificates.tar.gz` contains all literal discovery data, including pilot logs, timing, and s3 sample flags. Discovery-only commands in logs and README. Derived lists/rules/reasons are rebuilt, not committed. All exact coverage counts below are relative to the verified input checkpoint, not a new complete AP7 census.

MAIN next: continue unrestricted AP7+ exact rule search, minimal factor variants, prioritizing infinite residual. No need to search parity-quotient candidates or two-colour palettes again at q4. Larger palette positive mechanisms remain open; the three-colour envelope pilot has low compression. q5 symbolic branch: use the new parity necessary conditions as kernel exclusions, and keep positive fixed-palette envelopes separate from non-AP certificates. Bounded remains secondary; relative completion target still requires all irreducibles already legal. No server/Actions used.
