# Complete four-colour classification of 4-constrained symmetric triple systems

**Status (2026-12-11): complete, computer-assisted theorem.** Positive directions are mathematical constructions. The finite (bounded) sector is proved using classical finite permutation-group classification theorems. The remaining necessity direction has a finite certificate proof, freshly replayed from the original tracked certificates, with an additional independent full-universe coverage audit. No solver UNSAT response, failure to find an obstruction, or archived residual alone is used as evidence for AP or non-AP. This is the canonical mathematical statement; older notes document discovery and are retained for provenance. A journal manuscript and independent external referee review remain future work.

## 1. Statement

Let P be a set of four named colours. Write V = Sym^4(P) for the 35 multisets of four colours. For T ⊆ V let K(T) consist of all finite sets with a colour on each unordered triple of distinct vertices, such that the four faces of each four-set have a colour multiset in T. Every colour is allowed on a three-element structure; there are no other constraints. Embeddings preserve colours. The permutation action considered throughout is S_4 on colour names, not interdefinability of reducts.

**Theorem.** K(T) has AP if and only if it has SAP, if and only if, up to colour renaming, T has one of the following forms. The six families below are disjoint as sets of colour orbits. Each T described is unbounded, hence is the age of a unique countably infinite homogeneous structure in the specified language.

| Family | Required allowed types | Optional types | Orbits |
|---|---|---|---:|
| Constant | All abcc for one fixed c ∈ P and all a,b ∈ P | Everything else | 5,593,616 |
| Parity 1+3 | All even types with at least two occurrences in {d0,d1}, one representative per fibre of a partition of sizes 1,3 | Other even types | 268 |
| Parity 2+2 | Same, for partition of sizes 2,2 | Other even types | 72 |
| Rank-two parity | Exactly the zero-sum types for a bijection P → F_2² | None | 1 |
| Rectangle A | List below | 0222,0333,2222,3333 | 10 |
| Rectangle B | List below | 0222,0333,1233,1333,2222,2333,3333 | 128 |

For both rectangle families use P={0,1,2,3}. The required list for A is

```
0000 0001 0002 0003 0011 0012 0013 0022 0033
0111 0112 0113 1111 1112 1113 1123
```

For B add `0133 1133` to that list. Every type not required or optional is forbidden. In a rank-one parity family a type is even when the number of occurrences in either one of the two fibres is even; every odd type is forbidden. The number of rank-two zero-sum types is eleven: four monochromatic types, six two-pair types and 0123.

The full census is

| Status | Orbits |
|---|---:|
| AP = SAP | 5,594,095 |
| Unbounded non-AP | 1,337,552,017 |
| Bounded non-AP | 89,626,752 |
| Total | 1,432,772,864 |

No finite homogeneous limit arises for q=4 in this scope. The 5,594,095 positive count is a count of colour orbits; it is not a count of isomorphism types of reducts up to arbitrary changes of language.

## 2. Reductions and positive proof

### 2.1 One-point diagrams

Consider A+x and A+y, with a_ij=col(xij), b_ij=col(yij), and let z_i=col(xyi). A strong amalgam on the union is equivalent to the binary CSP

    a_ij b_ij z_i z_j ∈ T                 (i,j ∈ A, i≠j).

Indeed the only unchecked four-sets contain both x,y, and every such four-set has precisely those four colours. Any strong amalgam in a larger structure restricts to the union. An ordinary amalgam can instead identify x and y exactly when a=b everywhere. Thus unequal links plus unsatisfiability over the full palette certify non-AP. An all-diagonal diagram never certifies non-AP by failure of strong completion alone. For base size 0 or 1 there are no constraints on z (P nonempty).

One-point amalgamation for every finite base implies general AP, and similarly SAP. To see the ordinary case, first induct on the number of vertices on one side when the other side adds one point. Amalgamate the one-point extension with all but the last vertex of the larger side by induction and restrict the result to the union of the images. If its new point was identified with an old point, no further constraint is needed; otherwise apply one-point amalgamation over the smaller large side, with the last point and the new point. Now induct on the number of added vertices on the other side, using the result for an arbitrary side and a one-point extension. This also proves the strong version by always retaining distinct added vertices.

HP is automatic and AP implies JEP by the empty base. K(T) is unbounded iff at least one monochromatic type cccc is allowed: one implication uses monochromatic structures, the other the finite hypergraph Ramsey theorem.

### 2.2 Constant and parity constructions

A constant colour c works by taking z_i=c for all i. For a parity family use the map pi to F_2 (rank one) or F_2² (rank two). For every base triangle ijk the legality of the two factor tetrahedra implies that delta_ij=pi(a_ij)+pi(b_ij) has sum zero around ijk, because the common base face cancels. Thus delta is a coboundary on the complete base graph: fix w, let e_w=0, e_i=delta_wi. Then e_i+e_j=delta_ij. Choose z_i=d_(e_i) in rank one, or the unique colour labelled e_i in rank two. Every new tetrahedron has zero parity sum and, in rank one, at least two representative faces. This is precisely the required kernel. Small bases are trivial. These constructions give SAP, not only AP.

### 2.3 Rectangle constructions

Restrict z to {0,1}. In A set D_22=D_33={0}, D_23={1}; in B set D_22={0}, D_23={1}; all other unordered pair labels have D_ab={0,1}. Every pair of values from D_ab is an allowed completion for old pair ab, by the required lists. The only possible conflicting unary demands at a vertex are between 22 and 23 (and in A also 33 and 23).

For a colour pair ab let B_ab={t : abtw∈T for some w∈P}. At the maximal mask A, B_22⊆{0,2}, B_33⊆{0,3}, B_23={1}. At maximal B, B_22⊆{0,2}, B_23⊆{1,3}. These statements follow directly from the lists. If incompatible labels were incident, the common base triple's colour would belong to both of the corresponding disjoint B-sets, one in each factor. This is impossible. Deleting optional types preserves the incompatibility. Choose z_i from the intersection of D_ab over the incident labels; this intersection is nonempty because incompatible singleton demands do not coexist. The CSP is satisfied. This is the same local fibre-forcing mechanism as the earlier oriented catalogue, now in a symmetric setting. The separate relative-completion result is in [RELATIVE_COMPLETION.md](../../q4/pilot/q4/local_census/RELATIVE_COMPLETION.md); it requires that every irreducible induced substructure already be legal. It is not a source of long relative-completion obstacles.

### 2.4 Counting

Let p∈S_4 act on the 35 types and write C(p) for its cycles. A p-fixed mask is a union of cycles. Burnside gives ∑_p 2^{|C(p)|}/24 total orbits; for bounded masks discard all cycles meeting the monochromatic types. This gives 1,432,772,864 and 89,626,752 respectively. For the constant family let K_c={abcc : a,b∈P}. For each p apply inclusion-exclusion over the four events K_c⊆T among p-fixed masks. For a nonempty J⊆P the intersection contributes 2 raised to the number of cycles disjoint from ∪_(c∈J) K_c. Sum with sign (-1)^{|J|+1}, then average over p. This gives 5,593,616 orbits. For the five other families enumerate their small free-bit subcubes and canonicalize each image under S_4; verify disjointness with the constant family and with one another. The standalone `audit_catalogue.py` does all these counts, checks the rectangle legality and the equality of the *actual* 65 initially marked labelled positive cubes with the six mathematical families. It gives 133,836,198 labelled positive masks and 5,594,095 orbits. The six maximal Boolean intervals modulo S_4 from [KERNELS_AND_PALETTES.md](../ternary_kernels/KERNELS_AND_PALETTES.md) describe the same positive region, but are not the six disjoint mechanisms (some intervals join cases by changing strategy).

## 3. Bounded sector, uniformly in the palette size

See [FINITE_THEOREM.md](../finite_sector/FINITE_THEOREM.md) for the full group-theoretic proof and references. Here is the logical core.

A bounded AP class has a largest member M universal for the class by JEP; AP makes M homogeneous, since an embedding of M into a legal amalgam must be surjective. Thus K(T)=Age(M). All colours occur on triples. In a complete symmetric ternary language G=Aut(M) is 2-transitive. If no monochromatic tetrahedron occurs, no subgroup can be transitive on a four-set. In particular G has no element of order four, and each Sylow 2-subgroup H is elementary abelian with every orbit of size at most two: a larger orbit admits a rank-two subgroup acting regularly on four points. Hence 4 does not divide the degree N.

For N≥4, G contains an involution by 2-transitivity. It cannot be a transposition, since conjugates would generate Sym(M). On two of its two-cycles the tetrahedron has type aabb with a≠b. Its two independent swaps extend by homogeneity, so its setwise stabilizer has a quotient C2² and |H|≥4. An affine 2-transitive group is impossible: in characteristic two translations have a regular four-orbit; in odd characteristic H fixes a point and acts faithfully on the translation space. Simultaneous sign eigenspaces for H give two independent characters, and the sum of corresponding nonzero vectors has orbit four.

For the almost simple case use Walter's list (including identification of Ree-type groups) and the standard classification of finite 2-transitive permutation actions. Their intersection consists of the natural PSL_2(r) actions, the exceptions PSL_2(11) of degree 11 and socle PSL_2(8) of degree 28, the Ree actions of degree r³+1 and the small A_5 action of degree five. The last has a four-orbit; degrees 28 and r³+1 are multiples of four. Even-field PSL_2 translations give four-orbits. For odd r any Klein four subgroup has at most six points in the union of the three fixed-point sets on the projective line, so N≤6. For the degree-11 exception each involution has centralizer of order at most 12 and fixes at most 12·15/60=3 cosets of A_5; a Klein four then has a four-orbit. Thus only N=6 remains. Complementation gives transitivity on four-sets, so all have type aabb and exactly two colours occur. This proves impossibility for |P|≥3. The q=1 bounded case T=∅ and q=2 case T={0011} are positive, the latter by reconstruction from a C5 link, as in the detailed note. This proof assumes the two standard group classifications; it is not a CFSG-free proof. References were rechecked against Walter's theorem and Huang–Li–Zhu, *On finite permutation groups of rank three*, J. Algebra 666 (2025), Theorem 2.9/Table 1 (arXiv:2311.04057v3). Priority of the uniform consequence is not asserted.

## 4. Necessity for unbounded masks: certificate framework

The computation needs only **sound negative rules and exhaustive coverage**. It does not need a decision procedure for AP for arbitrary q or a uniform bound on obstruction size. Its discovery processes (random sampling, SAT, greedy minimalization, partial template searches) are deliberately outside the trusted argument.

### 4.1 Exact implications

For literal one-point factors with unequal links let F be their union of tetrahedron types, and M_z the types of their missing tetrahedra for a completion z∈P^A. Then AP implies

    F ⊆ T  =>  there exists z with M_z ⊆ T.                    (1)

Under the antecedent one may project every M_z modulo F, remove duplicate terms and keep any inclusion-minimal antichain. To verify the representation, check that every retained term is realized by a completion and every completion contains a retained term (after projection). A hitting set H with H∩M_z nonempty for every z and H∩F=∅ gives the simpler negative cube F⊆T⊆V\H. Colour permutations preserve both kinds of certificate. No claim that H is minimum is required.

For a fixed unordered edge-pair pattern D, the mixed types M_z depend only on D, not on the orientation into two links or the base triple colours. Let F_D be the required type sets for all realizable factor choices. The existence of a non-diagonal obstruction is exactly

    (some F∈F_D is contained in T) and (no M_z is contained in T).

One may discard F terms containing some M term, and keep minimal F terms, retaining a literal realization for each. This is the basis of the complete AP4–AP6 compiler; the rule audit checks all 2,126 joint pattern representatives (1,17,2108), all factor realizations/coverage and all completion assignments. The complete finite-test census is convenient, but only soundness of the credited exclusions is needed for the theorem.

### 4.2 Large Ramsey certificates

The larger structural certificates also have form (1), with a finite set of sufficient factor types F and finitely many necessary completion states in place of literal z. Their mathematical proofs use the following two richness facts. Given a fixed alphabet of labels and an integer k, on sufficiently large N-sets or between two N-sets independently choose labels so that every subset of size ≥ceil(N/k), respectively rectangle with both sides that large, sees every label. The union bound gives existence. For sparse labelled graphs choose special edges with probability N^(-4/5), assigning labels uniformly. Every such subset has expected Ω(N^(6/5)) edges of each label, so Chernoff and union bounds give more than N of each with probability tending to one. The expected number of triangles and four-cycles is O(N^(4/5)); delete fewer than N edges, one per original short cycle. All large subsets still see all labels and, by triangle-freeness, a nonedge (take N large). For no special labels use the empty graph. These are existence proofs of finite diagrams; they need not give practical vertex counts.

* **Rectangle/sparse forest:** on a monochromatic base t, label the two links by independent ordered pairs in U×V. Check all t+three link colours in each palette. Every large monochromatic completion subset sees all pairs, requiring a common diagonal colour d. For sparse graphs use default pair p on nonedges and special labels U on edges. Assign base triple colours by a finite table of the three edge labels; all induced graphs on at most four vertices are forests. Check all such local base and factor types. The same richness argument yields the finite completion states M_d. At least one off-diagonal label must occur. The monochromatic sparse case is a constant triple table; the basic Ramsey rectangle uses dense complete edge labelling.
* **Block CSP:** fix k equal-size groups, and prescribed nonempty ordered pair-label palettes W_ij on pairs of groups (including within each group). Assume the local base/link template gives legal factors, and labels can be realized richly on large subsets and rectangles as above. Every completion has a large monochromatic subset in each group, and hence requires ab z_i z_j∈T for every (a,b)∈W_ij. Conversely a satisfying block assignment gives a constant colour in each group and completes the literal diagram. If some off-diagonal label occurs, unsatisfiability proves ordinary non-AP. This gives (1) with q^k states. The independent cuts, nonmonochromatic four-part base, and product templates are all instances. For products A and B of link palette matrices, a monochromatic base t is legal iff t a b c is allowed for every triple of group indices (including repeated indices) and all a,b,c in the indicated three palettes; on joint groups (i,p),(j,q) take W=A_ij×B_pq. The finite local checks certify all factors, regardless of template discovery. Maximality reductions affect discovery only.
* **Parity bridge:** if every allowed type has even pi-sum, a two-link parity difference given by a nontrivial block cut forces opposite completion parities on its blocks. One block uses D entirely. The four-part pair construction and sparse two-block bridges force, respectively, abuv for all a,b∈D and some u,v∈D, or abdd for all a,b∈D and some d∈D. The exact hypotheses, colour tables and proof including the ordered nonmonochromatic bridge are in [PARITY_BRIDGES.md](../ternary_kernels/parity/PARITY_BRIDGES.md). The same constructions without the parity assumption are checked using the full block CSP in [BLOCK_TRANSFER.md](../ternary_kernels/parity_transfer/BLOCK_TRANSFER.md). No parity-restricted failure is transferred to a nonparity mask without testing the unrestricted completions.
* **Packets:** replace a vertex in the sparse scheme by a two-point packet with fixed internal pair-label h. For each packet pair give all four cross edges the same label r∈W={p}∪U. Use a table g on triples meeting three packets, and ordered q_r^+,q_r^- on triples meeting two packets. Every selection of three or four vertices corresponds to packet multiplicities at most two and a forest on at most four packet indices. Checking all such local patterns verifies factor legality. A completion has at least ceil(N/q²) packets with identical ordered colour pair (u,v); richness forces the types huv and abij for every ab∈W and i,j∈{u,v}. Conversely a uniform packet state with those types allowed completes. Some off-diagonal label excludes identification. This is (1) with q² states. See [PACKETS.md](../ternary_kernels/finish/PACKETS.md). The verification uses literal packet tables, not completeness of their search.

These lemmas give the mathematical meaning of every structural exclusion used by the checker. They are necessary conditions only, not a purported finite-template characterization for all palettes. The negative proofs concern one-point amalgamation of complete factors, not arbitrary sparse relative completion.

## 5. Reproducible coverage proof

For the exact byte-level procedure and all source/archive paths see [REPRODUCTION.md](REPRODUCTION.md). The single entry point is `bash reproduce-q4.sh NEW_OUTPUT_DIRECTORY` from the repository root. It does not use Library, cached residuals, Z3, GitHub Actions, or an external server. Historical logs/expected hashes serve as regression checks; the certificate audits, exact universe coverage, and direct checking of every credited exclusion establish the mathematical result.

The initial negative corpus consists of 945,480 distinct labelled negative cubes plus 65 positive cubes, generated from the literal audited finite, Ramsey and sparse certificates. A bitset pass over all 2^35 masks gives the first canonical residual R0, 4,714,117 orbits. The new independent `audit_cover.cpp` verifies the covering relation

    all masks = negative cubes ∪ positive cubes ∪ S4·R0

without assuming counts or using the extraction program's marker. Its eight blocks have all passed. It uses a different low-bit coordinate order, explicit enumeration of free word coordinates and all colour images of R0, and tests every bit of every shard. This is sufficient for necessity even without the stronger equality of residuals from the original extraction. The original extraction also checks that no positive bit is marked negative. `audit_catalogue.py` independently reconstructs the positive cubes and checks their counts.

Every subsequent phase deletes only masks for which an independently verified negative certificate applies. Exact finite-rule filters check the full palette; palette-limited failures are used only for the separate palette theorem, not counted as ordinary AP failures unless the unrestricted audit succeeds. For each phase the sorted output is the input minus the checked removals. The checkpoints are:

| Stage | Remaining total | Unbounded |
|---|---:|---:|
| Initial cube coverage R0 | 4,714,117 | 2,874,573 |
| Larger historical literal rules | 3,638,768 | 2,265,082 |
| Full AP4–AP6 | 2,908,146 | 1,759,278 |
| Wave 4 | 1,092,840 | 637,678 |
| Unrestricted reuse of palette witnesses | 1,092,252 | 637,128 |
| Parity lemmas and literal witnesses | 967,916 | 556,921 |
| Parity-free block transfer | 395,412 | 26,115 |
| General block products and finite witnesses | 219,347 | 1,213 |
| Packets and last finite witnesses | 196,380 | 0 |

The last list has SHA256 `8a33d7f093309176b7d4f47e3b062bc134931fa9b36b3f895529fc9353adaf73`. Every remaining mask has all four monochromatic bits zero, which Section 3 excludes. This completes necessity, and together with Section 2 proves the theorem.

## 6. Audit scope and next problem

The fresh replay checked all logical certificate stages from original archives and the additional independent universe coverage. It ran in bounded phases rather than one uninterrupted wrapper; some long wrappers were observed through their complete PASS logs and matching files after the outer execution interface timed out. The new consolidated wrapper is an assembly of those commands, not a separately executed uninterrupted full run. One historical path error in parity_transfer/reproduce.sh was repaired; no witness was changed. No claim of formal verification in Lean, a computer-free unbounded classification, independent external review, or originality of every structural lemma. The historical discovery counts and solver experiments are not part of the proof.

The next research task is q=5, only the unbounded sector. Use fixed-palette kernels and maximal envelopes for positive compression, exact factor/completion antichains and block/packet certificates for negatives. Avoid raw 2^70 enumeration. The relative-completion programme remains separate. This note supersedes the older q4 theorem's "bounded branch open" and "historical replay needed" status; the archived detailed notes remain useful for provenance and proofs of individual reusable lemmas.
