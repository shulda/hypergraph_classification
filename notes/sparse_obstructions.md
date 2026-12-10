# Sparse Ramsey obstructions and parity lift (2026-12-10)

## Definitions
P is the palette, T the allowed multisets of four colours. A link-pair label is an **ordered** pair r=(a,b) in P^2, recording the two one-point factors. Set L_r={d: abdd in T}. The completion colour on a vertex is z_i; each base edge ij with label r requires (z_i,z_j) in R_r. If some off-diagonal label occurs, the two added points cannot be identified.

## Sparse palette lemma (proved)
For any finite set U of special edge labels, any q>=2 and sufficiently large n there exists a graph on n vertices with its edges labelled in U, girth at least five, such that every subset of ceil(n/q) vertices contains an edge of every label in U and a nonedge. For U empty take the empty graph.

Proof: independently on each pair choose each special label with probability n^(-4/5)/|U|, otherwise declare a nonedge. For a fixed subset of size ceil(n/q), the expected number of edges of a fixed special label is Omega(n^(6/5)). Chernoff and the union bound over at most |U| 2^n subsets show that with probability tending to one every such subset has more than n edges of each label. The expected number of cycles of length three and four is O(n^(4/5)), so by Markov with probability tending to one there are fewer than n such cycles. Delete one edge per original short cycle (deleting additional edges is unnecessary). Each large subset still has each special label, and after deletion a triangle-free graph has a nonedge in every subset of size at least three. This proves the claim. In particular any finite pattern constructed below exists for sufficiently large n, without computing its size.

## Forest certificate (proved)
Choose a default ordered pair p and distinct special ordered pairs U disjoint from p. Let W=(p,U) be a list and let g assign a base triple colour to every multiset of three W indices with at least one zero. For every labelled forest on three or four vertices, label forest edges by any element of U and nonedges by p; colour the base triples via g. Require every tetrahedron containing one of the two new points to be legal (test on each three-vertex pattern), and every tetrahedron inside the base to be legal (test on each four-vertex pattern). There are 38 unlabelled-edge-choice forests on a fixed labelled set of four vertices before assigning edge colours: 1+6+15+16. These tests are finite; they include all local patterns of the sparse graph above. If the intersection of L_r for r in W is empty, the resulting diagram has no strong amalgam, because a large monochromatic set of completion colours sees every label. If W contains an off-diagonal pair then identification is impossible and AP fails. All one-block certificates used here have an off-diagonal pair.

The special case where g is constant is the monochromatic-base sparse obstruction. It requires the monochromatic tetrahedron and both legal links on all triangles with at least one default label. Unlike the preceding rectangle test, special-edge triangles need not be permitted.

## Symmetric two-block parity certificate (proved)
Suppose s in P (q=3), pi(c)=1 iff c=s, and every allowed tetrahedron has even pi-sum. Let D=P minus {s}. Choose W and g as above, but each pair (a,b) in W must satisfy pi(a)=pi(b). Choose a cross label h with pi(h_0)!=pi(h_1). Take two disjoint copies of a large sparse labelled graph, all cross pairs assigned h. For a base triple within a block use g; for a mixed triple use v(r), where r is its unique within-block pair label. Require local legality:
- all one-block tests as above;
- for every r in W, the two tetrahedra with link labels r,h,h and base colour v(r) are legal;
- for every allowed within-block triangle of labels r,t,u, the 3+1 base tetrahedron with colours g(r,t,u),v(r),v(t),v(u) is legal;
- for every r,t in W, the 2+2 tetrahedron v(r),v(r),v(t),v(t) is legal.

If D intersected with all L_r is empty, there is no strong completion: the parity of z is constant on each block and opposite across blocks, so exactly one block must use only D. Its large monochromatic subset forces a common loop in D, impossible. The off-diagonal cross label h prevents identification. This allows U empty; in that case simply use a large complete graph of default labels. An asymmetric variant uses independent W,g,v for the two blocks; only the 2+2 compatibility needs a mixed pair of rules. The symmetric version suffices for all seven certified negatives here.

## Parity SAP certificate (proved)
Suppose pi:P->F2 is surjective, all allowed tetrahedra have even pi-sum, and representatives r_0,r_1 with pi(r_i)=i satisfy
(a,b,r_i,r_(i+pi(a)+pi(b))) in T for all a,b in P and i in F2.
For an arbitrary one-point diagram, delta_ij=pi(a_ij)+pi(b_ij) has sum zero on every base triangle: the base triple colour occurs in both legal factor tetrahedra and cancels. On the complete graph delta is a coboundary: choose a root w and set e_w=0, e_i=delta_wi. Then e_i+e_j=delta_ij. Setting z_i=r_(e_i) satisfies all missing tetrahedra. Bases of size <=1 are trivial. Thus SAP holds. The four explicit positive certificates are in results/q3_parity_sap.tsv.

## Encoding and verification
results/q3_sparse.tsv contains all 41 negative certificates: p is an ordered colour pair written as two digits; U is a comma-separated list (or -); g is a string of colours, indexed by lexicographic multisets of three indices of (p,U) containing 0. For a two-block certificate, s is the singleton parity colour, h the cross label, mixed the values v on (p,U); otherwise these fields are -. Verify using python3 src/audit_sparse.py from repository root. This verifier uses union-find acyclicity and exhaustive local tests, not the discovery solver. The certificate audit plus the mathematical lemmas establishes global non-AP or SAP, not merely finite tests.

Discovery used the sparse palette up to three special labels, then symmetric parity blocks up to three special labels; asymmetric parity blocks up to two special labels gave no new certificates. No claim that these forms exhaust possible obstructions.
