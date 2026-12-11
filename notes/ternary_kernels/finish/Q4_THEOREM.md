# Four-colour unbounded classification — final certificate result

Scope: exactly four named symmetric colours P, every 3-vertex colour allowed, all constraints on tetrahedra. T is any subset of the 35 multisets of four colours. The result is modulo colour renaming, not reduct interdefinability. Unbounded means that some monochromatic tetrahedron is allowed, equivalent to arbitrary finite size by Ramsey's theorem. The bounded branch is not classified in this result.

## Theorem (computer-assisted, dependent on the full historical audited checkpoint)
For unbounded K(T), AP iff SAP iff T belongs (up to colour renaming) to one of the following positive families. All positive constructions were proved in previous stages; no new positive family is required.

1. Constant colour c: require abcc for all a,b in P; all other types optional. 5,593,616 orbits.
2. Rank-one parity: fix a nontrivial partition P=C_0 disjoint union C_1 and representatives d_i in C_i. Forbid all types with odd number of C_1 occurrences. Require every even type containing at least two occurrences from the representative palette {d_0,d_1}. Other even types optional. 268 orbits for split 1+3, 72 for split 2+2. The coboundary of the difference of the two links gives the parity assignment, use the fixed representatives.
3. Rank-two parity: biject P with F_2^2, allow exactly the 11 zero-sum types. One orbit. Use the group-valued coboundary completion.
4. Local rectangle/fibre-forcing A and B, as in q4/pilot/q4/local_census/RELATIVE_COMPLETION.md. A: 16 mandatory types, optional 0222,0333,2222,3333; rest forbidden. B: 18 mandatory types, optional 0222,0333,1233,1333,2222,2333,3333; rest forbidden. Exact mandatory lists and local selectors in that note; 10 and 128 orbits. The safe palette is {0,1}; the conflicting singleton demands cannot meet at a base vertex. 

The counts are disjoint for these descriptions. Total 5,594,095. In the exact stated language each AP age has a unique infinite homogeneous Fraisse limit. The earlier palette/kernel notes also compress the known positive region to six maximal interval templates, not necessarily each corresponding to a single strategy (this is separate from the disjoint counts).

## Negative certificate closure
Input `fa56b14`: 219347 open canonical masks, 1213 unbounded and 218134 bounded. The raw input SHA256 is recorded in derived.sha256. It was restored from the earlier verified checkpoint; this stage does not repeat the whole historical audit. All subsequent exclusions follow from the packet lemma or literal finite diagrams and exact full-palette predicates. In particular no SAT UNSAT or timeout is used for classification. Three new finite-rule batches independently audited, including all 4^8 completions for the last seven masks. The final list contains 196380 masks, all bounded. Therefore no unbounded mask remains unclassified under the prior certificate census. Total currently certified non-AP orbits 1,426,982,389 (includes many bounded); not a classification of all finite limits.

The final seven unbounded masks were 2077163514,2077229050,4224647162,4224712698,6288302010,6439297018,8244953018. All have explicit AP10 diagrams in the final archive. No minimality assertion: earlier smaller searches timed out for some. See README for reproduction.

## Next
Consolidate all proofs and historical certificate chain into one paper-ready human theorem and a clean independent end-to-end checker. The unbounded q4 theorem is closed as a computer-assisted result conditional on the earlier audited census; review the full chain before submission. The 196380 bounded masks can be parked or studied via finite 2-transitive groups / targeted bounded certificates; no result for them is implied by unbounded classification. For q5, prioritize symbolic positive kernel envelopes and negative block/packet templates. Do not start a raw 2^70 census. A separate relative-completion question still requires all irreducible substructures to be legal; no new positive mechanism in q4 resolves that question.

## Update (2026-12-11): bounded branch resolved separately
The [uniform finite theorem](../../finite_sector/FINITE_THEOREM.md) eliminates **every** bounded mask for q>=3 by a mathematical argument using finite permutation-group classification results. In particular all 196380 masks left by this unbounded certificate census are non-AP. The complete q4 classification therefore has 5,594,095 AP=SAP (all unbounded), 1,427,178,769 non-AP, and no open orbits. The historical unbounded certificate chain still needs consolidation and independent end-to-end audit before publication. No bounded computation is needed for q5 or larger q.
