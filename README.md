# Classification of 4-constrained complete coloured 3-hypergraphs

We classify classes K(T) of finite complete 3-uniform hypergraphs with a colour on every unordered triple, whose tetrahedron colour multisets all lie in T. The palette has q named colours. Isomorphism of constraint sets is taken modulo colour permutations. AP and SAP are separate targets; bounded ages must be accounted for as well as infinite Fraïssé limits.

## Research plan

Main: finish q=3, with checkable negative witnesses and mathematical positive certificates, before large q=4 enumeration. Secondary: q=4 feasibility and symbolic q=5 classification. No finite obstruction bound is assumed. Passing finite tests does not establish AP.

The repository will hold source, reproducible small runs, certificates and the authoritative worklog. GitHub Actions are reserved for ordinary CI and occasional bounded build/test jobs; not a substitute for a research compute server. Larger jobs require a separately agreed compute budget. No recurring or large workflow is enabled.

See WORKLOG.md for the research state as it is developed.

## Current result (2026-12-10)
The three-colour classification is complete by an independently audited certificate census: 272 SAP and 5456 non-AP orbits. See [the theorem](notes/q3_theorem.md). Run `bash reproduce-complete.sh output` to reproduce every certificate and the full classification table. The main research branch is now q=4; q=5 remains symbolic. Historical intermediate tables are retained for audit.

## Current result (2026-12-11)
The four-colour classification is now complete: 5,594,095 AP/SAP orbits, all unbounded, and 1,427,178,769 non-AP orbits. The [unbounded theorem](notes/ternary_kernels/finish/Q4_THEOREM.md) is computer-assisted and depends on the historical audited certificate chain; the [uniform finite theorem](notes/finite_sector/FINITE_THEOREM.md) proves that no bounded mask for any q>=3 has AP, using classical finite permutation-group classification results. The only bounded AP cases for q>=1 are q=1 with no allowed tetrahedron, and q=2 with just type 0011. The next steps are a consolidated audit/write-up and symbolic q=5 classification.

## Consolidated four-colour theorem and verifier

The canonical statement and proof are now in [CLASSIFICATION.md](notes/q4_consolidated/CLASSIFICATION.md). The complete certificate chain was freshly replayed from the original tracked witnesses, with a second independent full-universe coverage checker and an independent count of all positive families. See [REPRODUCTION.md](notes/q4_consolidated/REPRODUCTION.md) and [actual audit logs](notes/q4_consolidated/AUDIT_LOG.txt). Run `bash reproduce-q4.sh NEW_OUTPUT_DIRECTORY` from the repository root. No cached Library checkpoints or SAT solver are required. The assembled wrapper was validated stage-wise, not as one uninterrupted run. Older notes are retained for provenance. The main research branch is now q=5, unbounded sector only.


## Complete (4,5) three-colour theorem (2026-12-12)

The higher-uniformity three-colour classification is closed: 16,308 AP=SAP orbits, 335,308 non-AP orbits, no open cases. Exactly constant and rank-one parity mechanisms. See [the theorem](notes/r4q3/CLASSIFICATION.md) and WORKLOG. A complete ten-wave replay from exact archived sources passed with exit 0; consolidated reproduction bundle in Library (linked by exact name/IDs in the theorem). Next step mathematical review/paper preparation, then higher-uniformity frontier. No further three-colour (4,5) discovery needed.


## Complete (5,6) two-colour classification (2026-12-12)

[The theorem](notes/r5q2/THEOREM.md): 72 orbits, 17 AP=SAP (16 constant, one full even parity), 55 non-AP, no remaining cases. New general geometric and probabilistic obstructions, bounded theorem for every r>=5. Reproduction archive in Library; independent checker passed. Internal mathematical review of previous (4,5) q3 found no substantive flaw. Next main: (5,6) q3.
