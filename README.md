# Classification of 4-constrained complete coloured 3-hypergraphs

We classify classes K(T) of finite complete 3-uniform hypergraphs with a colour on every unordered triple, whose tetrahedron colour multisets all lie in T. The palette has q named colours. Isomorphism of constraint sets is taken modulo colour permutations. AP and SAP are separate targets; bounded ages must be accounted for as well as infinite Fraïssé limits.

## Research plan

Main: finish q=3, with checkable negative witnesses and mathematical positive certificates, before large q=4 enumeration. Secondary: q=4 feasibility and symbolic q=5 classification. No finite obstruction bound is assumed. Passing finite tests does not establish AP.

The repository will hold source, reproducible small runs, certificates and the authoritative worklog. GitHub Actions are reserved for ordinary CI and occasional bounded build/test jobs; not a substitute for a research compute server. Larger jobs require a separately agreed compute budget. No recurring or large workflow is enabled.

See WORKLOG.md for the research state as it is developed.

## Current result (2026-12-10)
The three-colour classification is complete by an independently audited certificate census: 272 SAP and 5456 non-AP orbits. See [the theorem](notes/q3_theorem.md). Run `bash reproduce-complete.sh output` to reproduce every certificate and the full classification table. The main research branch is now q=4; q=5 remains symbolic. Historical intermediate tables are retained for audit.
