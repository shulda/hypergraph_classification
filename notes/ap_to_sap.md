# AP versus SAP: a one-point lifting lemma

Let P be a finite palette and T the allowed tetrahedron multisets. Suppose there are c in P and D subset P with at least two elements, such that

1. tccc belongs to T for every t in P;
2. acdd' belongs to T for every a in P and d,d' in D.

Then K(T) has AP iff it has SAP.

Proof: by the one-point reduction, if SAP fails, take A+x and A+y without a strong amalgam. If their links differ, identification cannot occur and AP already fails. Otherwise add a new common base point u, colour every uij by c, and use arbitrary colours in D on uxi and uyi in their respective factors. Condition (1) checks every new tetrahedron in the base, condition (2) checks every remaining new tetrahedron in either factor. The old base must be nonempty (indeed of size at least two). Choose different values of uxi and uyi for some i. Identification is impossible, and a strong amalgam would restrict to a strong amalgam of the old diagram. QED.

## Application: mask 3551
Forbidden multisets: 0022, 0222, 1122, 1222, 2222. Thus all types with at most one 2 are allowed, and the sole allowed type with exactly two 2's is 0122.

Let A be a 5-set equipped with an auxiliary cycle C5. Colour each triple of A by 1 if it contains two cycle edges and 0 otherwise. Colour both links by 2 along cycle edges and 0 on other pairs. All tetrahedra of A use only 0 and 1. A tetrahedron containing x (or y) contains at most two faces of colour 2, since C5 is triangle-free. If there are two, the remaining faces are 0 and 1 by the definition of the base. Both factors are legal. In any strong amalgam, each edge ij of C5 forces the two colours z_i,z_j to be 0 and 1 in some order. The odd cycle makes this impossible.

The lifting hypotheses hold with c=0 and D={0,1}, so AP fails on eight vertices. This eliminates the sole AP7-but-not-SAP7 survivor. Neither the finite-test census nor this lemma proves AP for the remaining 52 candidates.
