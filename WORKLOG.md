# Research state — 2026-12-10

## Problem and scope
P={0,...,q-1}. K(T) is the class of finite complete symmetric coloured triple systems with all tetrahedron multisets in T. Every colour occurs on a 3-element structure. Classify AP and SAP separately, modulo S_q; distinguish bounded ages from infinite Fraisse limits. HP automatic; AP implies JEP by using the empty base. No uniform bound on obstruction size is established.

## Rigorously proved reductions
- Tetrahedron types: binomial(q+3,4), because the action of S4 on its four triples is full symmetric. Masks use lexicographic nondecreasing 4-tuples. Burnside orbit counts q=2,3,4,5: 20; 5728; 1432772864; 9838269404445229056.
- Unbounded iff some tttt is allowed, by finite Ramsey theorem in one direction, monochromatic structures in the other.
- One-point amalgamation: for base A and two links a_ij,b_ij, solve binary CSP in z_i=colour(xyi), with relations R_ab={(u,v): sorted(a,b,u,v) in T}. Identification is permitted iff a=b on every pair. One-point amalgamation for arbitrary bases implies full AP (respectively SAP), by induction on extension sizes.
- A constant c works iff abcc is allowed for every a,b. This gives SAP, and permits arbitrary further constraints on the other tetrahedra. q=5 already has >=2^55/120 inequivalent examples.
- Ramsey rectangle necessary test: if tttt allowed and t+all triples from U (resp. V) allowed, require a common loop d for all R_ab (a in U,b in V). For AP require this only if U x V has an off-diagonal pair. Proof: choose an arbitrarily large monochromatic base t; independently label each pair by U x V so that every subset of ceil(n/q) vertices contains every label. Existence by union bound |U x V| 2^n (1-1/|U x V|)^binom(ceil(n/q),2) -> 0 (singleton trivial). The links are legal. A solution z would have a large monochromatic subset, forcing a common loop. Off-diagonal label prevents identification.
- Enumeration reduction: on the base, use unordered pair labels {a_ij,b_ij}. CSP depends only on these. Quotient by vertex permutations. For unsatisfiable CSPs only, orient the pairs into the two links modulo global swap. For each base triple, compute the intersection of its possible colours in the two factors, then solve the base tetrahedron conditions. This is necessary and sufficient for an actual obstruction. All-diagonal obstructions disprove SAP only.
- Canonical prefix generation: colex order on pairs, prefixes induced on first k vertices. Lex-min representative of a full diagram has lex-min prefix (extend any permutation of prefix vertices by fixing the rest). The first edge must have minimal label. Final full S_n comparison ensures exactly one representative per orbit.

## Audited computational results
The initial C++ pilot tested all q=2,3 masks modulo colours, and uniform labelled samples of 20000 masks each for q=4,5 (not uniform orbit samples). It recorded 16174 finite negative witnesses, all independently verified. Counts below omit bounded and constant-strategy cases.
| q | examined | unbounded nonconstant | AP5 | SAP5 | AP5+Ramsey | SAP5+Ramsey | AP6+previous | SAP6+previous |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|2|20|10|6|5|6|5|2|1|
|3|5728|4708|2378|2087|1983|1683|172|160|
|4|20000|18722|10748|9939|6820|5999|303|292|
|5|20000|19367|14618|14081|6423|5879|160|152|

New: q=3 AP7 reduces 172 to 53; SAP7 reduces 160 to 52. 533358 K5 pair-label orbits (Burnside independently checked). First 12-case pilot ~0.6s; full 172-case run ~2.7s. The separate src/q3.cpp program repeats the entire q3 enumeration from all 32768 labelled masks, independently of the original program's input and with different enumeration and CSP code. It reproduces all filter counts and exact final survivor masks. Python audit checks all 5313 finite certificates emitted by this program, including 119 AP and 8 SAP certificates on seven vertices. Ramsey exclusions are justified by the lemma and program's loop test, not by stored finite witnesses. Finite-positive local tests are not global positive certificates. q3 bounded 752 orbits not classified; constant-colour SAP family 268 proved by construction. One survivor, mask 3551, is AP7 but not SAP7.

## Representation, complexity, reproducibility
Mask bits = allowed tetrahedra, not forbidden. Link/base coordinates in new q3 certificates are colex (sort subsets by reversed tuple). A witness row has mask, base_size, failure, link_x_colex, link_y_colex, base_colex. Missing colours over a 2-point base are handled including possible identification. Code uses 3-bit relation rows, depth-first assignments with intersections, common-loop shortcut, vertex canonicalization, and link-swap symmetry. Worst-case K5 labellings 6^10 before symmetry, 533358 after. Per unsat pattern at most 2^9 link orientations, base CSP up to 3^10 assignments, with early tetrahedron checks. All pilot jobs used explicit 15–20s execution limits and flushed completed witness rows. Run bash reproduce-q3.sh; optional absolute directory argument stores generated witnesses. Expected output and complete current survivor list committed. Local original q4/q5 source and witness data are in the initial chat archive, not yet mirrored here; no claim that q4/q5 were independently re-enumerated.

## Tried approaches
AP5 alone leaves too many q4/q5 candidates. Ramsey filter helps but is not sufficient. A single fixed anchor completion function f(a,b) with a fixed anchor colour c gives a finite sufficient CSP certificate: for every pair p, require (c,f(p)) in R_p; for each triangle p,r,s of link pair labels with compatible base-triple colour on both sides, require (f(p),f(r)) in R_s. Original pilot found only 4 nonconstant q3 successes; not necessary, and more complex root-dependent constructions are open. AP6 and AP7 strong eliminators; no extrapolation to a global bound warranted.

## Branches and next step
MAIN: classify the 53 remaining unbounded nonconstant q3 candidates using structural proofs and targeted AP8+ obstruction search, not blindly enumerating all K6 diagrams. Also handle 752 bounded q3 orbits. Audit positives separately; investigate mask 3551 for algebraicity vs AP failure. SECONDARY: optimise q4 complete sweep once q3 mechanisms understood. PARKED: q5 symbolic families / CEGAR (raw enumeration impracticable). No compute server allocated, no large Actions jobs; CI only with bounded ordinary checks. Local container has no direct GitHub network; repository via connector. Initial pilot archive stays local until source mirroring is complete.
