# (4,5), two colours — complete theorem; bounded sector uniform in q

Status 2026-12-11. Scope: complete symmetric 4-uniform colourings, all q named colours allowed on 4, only 5-set constraints, modulo global colour permutations. The following theorem is computer-assisted, using the classical classification of finite 3-transitive permutation groups. No external referee review.

**Theorem.** For q=2 identify T with allowed numbers of ones among the five faces. Up to colour swap, AP holds iff {0,1,2} is contained in T, T={0,2,4}, or T={1}. The first eight orbits and the parity orbit have SAP; the last is a bounded AP class. Exactly 10 AP, 9 SAP, 26 non-AP, out of 36 orbits.

## Positive constructions and one-point reduction

For common base A, use links a_S,b_S on triples S and missing colours z_U on pairs U of A. A strong completion exists iff each multiset {a_S,b_S} plus the three z_U for U in S is allowed. All other five-sets are already legal. Distinct links exclude identification, equal links permit it. One-point amalgamation for arbitrary bases implies general AP (and likewise SAP) by the usual two successive inductions on points added on each side.

Constant z=0 works for {0,1,2} contained in T. Eight colour orbits: eight masks containing the low three bits, and no two of them equivalent except the full mask fixed under swap.

More generally for parity let pi map the colours onto F2, let e be the common permitted sum on five faces, and choose one representative d_i from each fibre. Assume every multiset a,b,d_i,d_j,d_k of parity e is required, and no opposite parity multiset is allowed. The difference cochain pi(a)+pi(b) on triples is closed: on each four-set of A, sum the two legal factor equations and cancel the common base face. The constant e triple cochain is also closed (four summands), so h=e+pi(a)+pi(b) is closed. Fix w in A, set u(wi)=0 and u(ij)=h(wij) for i,j distinct from w. The cocycle equation on wijk gives delta u=h on all triangles. Use z_ij=d_(u(ij)). Small bases are trivial. This proves SAP including the q=2 even/odd case.

## Bounded theorem for arbitrary q

**Theorem.** The only bounded AP masks for (4,5) are q=1,T=empty and q=2,T={1} up to colour swap. In particular for q>=3 every bounded mask fails AP.

Boundedness is equivalent to omission of every monochromatic 5-type by finite hypergraph Ramsey. A bounded AP class has a maximal-size member M, universal by JEP. For a partial isomorphism of M, AP amalgamates two copies of M over its domain/range, and both embeddings must be surjective by maximal size, proving homogeneity. Every named colour occurs on a four-set. If |M|=4, q=1 and T=empty. For |M|>=5, G=Aut(M) is 3-transitive. It has no element of order five, since a 5-cycle on a five-set would make its faces monochromatic. Thus 5 does not divide |G|.

Apply the standard finite 3-transitive permutation-group classification: Dixon–Mortimer, Permutation Groups (1996), section 7.7; explicit list in Derek Holt's answer at https://mathoverflow.net/questions/222639/reference-on-classfication-of-multiply-transitive-permutation-groups; corroborating affine/almost-simple list at https://www.sciencedirect.com/science/article/pii/S0195669824001422. Alternating/symmetric groups on >=5 points, Mathieu exceptions and 2^4:A7 are excluded by divisibility by 5. For AGL(d,2), d>=4 is excluded by GL(4,2) and 5 dividing 2^4-1. Thus the only affine candidate of degree >=5 is AGL(3,2). All remaining projective candidates act on the natural projective line and are contained in PΓL(2,Q).

Projective exclusion, uniform in q: fix any lambda in F_Q minus {0,1}. Every permutation of {infinity,0,1,lambda} is a partial isomorphism, since a four-set has only one face. Lift two transpositions of {0,1,lambda}, fixing infinity, to its setwise stabilizer in G. The commutator (or inverse) restricts to (0,1,lambda). The field automorphism homomorphism PΓL -> Gal(F_Q) has abelian image, so the commutator is projective linear. Fixing infinity, it is t -> at+b. The three images imply b=1, a=lambda-1, and lambda^2-lambda+1=0. This must hold for every lambda, whence Q<=4; degree Q+1>=5 is impossible because it is five.

AGL(3,2) has two orbits on four-sets, planes and affine bases. They must be distinct colours (otherwise a monochromatic five-set), and every colour is realized and an orbit by homogeneity. Thus q=2. Every five-set contains exactly one plane (the unique plane containing its complementary triple has complementary plane inside the five-set). Each allowed type must occur since every allowed five-type is a member of K(T), so T={1} after naming planes colour one.

Conversely, K({1})=Age(M) for M the affine space F2^3 coloured by four-point sum zero. At n=9, counting five-sets through red four-sets gives 5|B|=126, impossible; hence n<=8. At n=6,7,8 complements of red four-sets are respectively a perfect matching, STS(7), SQS(8). The STS(7) is unique: choose a point, its lines pair the six remaining points into three pairs; the four remaining triples are transversals, with each two-coordinate projection bijective, hence the even parity array after relabelling within pairs. An SQS(8) is unique: derive the STS(7) at a point. Blocks not through it must avoid containing any STS line. Of 35 four-subsets of the other points, 28 contain one line (seven lines, four extensions each, and union of distinct lines has size five); the seven complements of lines are exactly the remaining four-sets. Thus the structures on 6,7,8 points are unique and occur as restrictions of M. Smaller n immediate. For homogeneity, represent vertices by (v,1) of rank 4 over F2. All circuits have even length <=5, hence length four; a partial isomorphism preserves all dependencies (every dependency decomposes into circuits). Its linear extension to the spanned subspaces preserves last coordinate. For nonempty domain extend using bases of the kernels of that functional to a full linear automorphism preserving last coordinate, equivalently an affine automorphism. Empty domain trivial. This gives AP, not SAP by boundedness.

This proof depends on the external group classification; no CFSG-free proof or priority claim. It applies to every palette size, not merely q=2,3.

## Negative q=2 certificates

Canonical integer mask t=sum_{i in T}2^i <= its bit reversal. The following 23 rows give (t,n,c,a,b), where n=base size, c encodes base four-sets, a,b encode links on triples, using lexicographic combinations and low bit first:

```
0 3 0 0 1
1 3 0 0 1
3 5 0 1 33
4 5 3 368 424
5 5 0 236 787
6 5 1 84 100
9 5 0 63 455
11 5 1 3 753
12 5 3 364 368
13 5 0 254 885
14 6 1100 500483 119589
17 5 15 63 990
18 4 0 1 15
19 4 0 1 15
22 6 1101 688329 85487
25 5 7 748 1016
27 6 0 301609 65793
33 3 0 0 1
35 6 0 16512 278656
37 5 0 236 787
43 5 1 3 751
45 6 7 776914 244432
51 5 0 12 75
```

All independently verified on literal unions, factors legal, unequal links, all 2^binom(n,2) assignments fail. The remaining nonbounded negative t=29,T={0,2,3,4} has a three-block Ramsey obstruction. Base all 0. First link one exactly on profiles BBC,BCC,ABB,ACC; second one exactly CCC,BCC,ACC,ABC,ABB. All four-profiles legal, links differ. By iterated finite Ramsey and bipartite Ramsey choose sufficiently large initial blocks to extract three vertices per block, homogeneous within and between each pair. With z_UV the six constants, CCC forces z_CC=1, BCC forces z_BC=0, BBC forces z_BB=1, ABB and ACC force z_AB=z_AC=0, ABC then has sum 1, contradiction. The standalone checker also checks all factor profiles and 64 assignments. No linear-size homogeneous subset claimed.

The 24 negative certificates plus bounded negatives 10,30; positive constants 7,15,23,31,39,47,55,63; parity 21; finite positive 2 partition all 36 orbits. Audit passed.

## Reproduction

See archive `hypergraph_r4_frontier_2026-12-11.tar.gz` in Library, SHA256 fe8c5da556e73f386ea16675314f440869560fccba897207594ca1c1e1cec76f. Contains all actual discovery code, logs, literal witnesses, standalone audit_q2.py, full theorem note and q3 pilot source/output. Run `cd hypergraph_r4q2 && timeout 5s python audit_q2.py`. No SAT or prior checkpoints needed for q2 audit. The q3 pilot is experimental pending independent audit.
