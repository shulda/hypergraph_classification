# Local rectangle completion and a new four-colour family

Status: mathematical proofs. The example was discovered by bounded CEGAR, not by an exhaustive classification. Palette P and mask convention unchanged (lexicographically ordered multisets of four colours; bit 1 means allowed).

For an ordered pair p=(a,b) of link colours write R_p={(u,v): abuv is in T}. Let G_T be the simple graph on P^2, with distinct p,r adjacent iff for some s in P^2 and t in P both t p_0 r_0 s_0 and t p_1 r_1 s_1 are in T. Equivalently, if B_ab={t: there is some w with abtw in T}, adjacency means B_{p_0,r_0} intersects B_{p_1,r_1}.

**Local rectangle lemma.** Suppose for every p in P^2 there is a nonempty D_p contained in P, with D_p x D_p contained in R_p. Suppose the intersection of D_p over every clique of G_T is nonempty. Then K(T) has SAP. It suffices to check cliques of size at most |P|.

Proof. In a one-point amalgamation diagram, for each vertex i of the base let Q_i be the set of distinct ordered labels on its incident pairs (a_ij,b_ij). If two distinct labels occur then their other endpoints are distinct and the triangle of these three base vertices certifies adjacency. Thus Q_i is a clique. Choose z_i in the intersection of D_p over Q_i (arbitrary if Q_i empty). For each pair ij of label p, z_i,z_j belong to D_p, so the new tetrahedron xyij is legal. No points are identified. The one-point reduction proves SAP. If some clique has empty intersection, for each colour select a member excluding it, giving a subclique of size at most |P| with empty intersection. QED.

Useful test (sufficient, not necessary): choose a common subpalette D, set D_p=D intersect {d: abdd is allowed}, and verify the preceding conditions. For |D|=2, all D_p are singleton or D; require both loops plus the cross pair when both loops occur, and require no adjacency between oppositely forced singleton types. The symbolic solver excludes this entire sufficient family, not just individual examples.

## A genuinely nonconstant, nonparity four-colour family

Require all 16 tetrahedra
```
0000 0001 0002 0003 0011 0012 0013 0022 0033
0111 0112 0113 1111 1112 1113 1123
```
Allow or forbid independently 0222, 0333, 2222, 3333. Forbid all remaining 15. In particular mask 1098456831 (optional 0222,0333,2222 allowed) is one of these.

For the completion palette {0,1}, the pair types 22,33 permit just 00; the pair type 23 (or 32) permits just 11; all other types permit every pair from {0,1}. Types 22 or 33 cannot be incident with 23 or 32: the corresponding two factor tetrahedra would have, respectively, two occurrences of 2 (or two of 3) and an occurrence of each of 2 and 3. In the first the common base triple colour belongs to {0,2} (or {0,3}); in the second it is 1, because the only allowed type containing both 2 and 3 is 1123. Contradiction. Thus D_p={0} for 22,33, {1} for 23,32, {0,1} otherwise is a local rectangle certificate. A direct completion is to set z_i=1 iff i is incident to 23 or 32, otherwise 0. No constant works: R_23 admits only the loop 1, but R_22 has no loop 1. No nonconstant pi:P->F2 can have all allowed tetrahedra of even pi-sum: types 000a force pi(0)=pi(a) for every a.

There are exactly ten orbits within this displayed family. The unique unordered off-diagonal pair having just one loop is 23, and its sole loop is 1. All other off-diagonal pairs admit both 0 and 1 as loops. Hence any colour permutation between two members preserves {2,3}, fixes 1 and fixes 0. The optional bits give two 2-bit patterns, one for each of 2,3; modulo their exchange there are binomial(4+1,2)=10 orbits. This is a new mechanism relative to the completed q3 classification, not a claim about priority in published literature.

## Other proved positive families, excluded by the current symbolic pilot

Constant strategy as before. Rank-one parity: a nonconstant pi:P->F2, all allowed tetrahedra have even pi-sum, and choose one representative d,e of each parity. Require every even tetrahedron with at least two occurrences of representatives (counting multiplicity). Other even tetrahedra arbitrary. Then complete using the representative of each value of the coboundary labelling delta_ij=pi(a_ij)+pi(b_ij). Rank two: P=F2^2 and exactly the tetrahedra of sum zero are allowed. The same coboundary proof works in F2^2, and all 11 types (4 monochromatic, 6 two pairs, one rainbow) are required. These are sufficient families, not a necessity statement.

Small exact count: 5,593,616 constant orbits by Burnside inclusion-exclusion over constant colours. Rank-one family: 268 orbits of split 1+3 and 72 of split 2+2, found by enumerating the 9 or 7 optional bits for each representative choice and quotienting by S4. Rank two: one orbit. These two parity families are disjoint: a second parity map must be constant on each of the rank-one fibres since every same-fibre pair ab can occur in abdd, with d a representative. Hence the rank-one quotient is unique up to complement. The counts for rank one and constant are ancillary computational counts; no classification is inferred from them.
