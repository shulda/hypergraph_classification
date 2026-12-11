# Reproduction and verification of the four-colour theorem

Frozen historical certificate source: commit `35a0aa97df8624f3618e2a735928e47bad7ca799`. The consolidated verifier and one path correction are added on top of it. No negative or positive certificate was changed by this consolidation. The theorem and the mathematical meaning of the certificates are in [CLASSIFICATION.md](CLASSIFICATION.md).

## Single entry point

From the repository root, in a clean clone, run

```sh
bash reproduce-q4.sh /absolute/path/to/NEW_OUTPUT_DIRECTORY
```

Use a new directory. Requirements: Linux on a little-endian 64-bit machine, GCC with C++17, GNU coreutils (`timeout`, `sha256sum`), Python 3 and NumPy, `python` resolving to Python 3 (used by the historical endgame wrapper), gzip/tar, and adequate memory/disk. Four workers are used in expensive bitset phases. Assertions must remain enabled in Python and C++. No Z3, GitHub Actions, remote server, Library or previously generated residual is required. The fresh staged audit used 1.3 GiB disk in its work directory; allow a few GiB. Resource caps are per subprocess and stage; slower machines may require increasing timeouts, without modifying verification predicates. The consolidated script saves logs and writes a PASS stage record only after the subprocess exits 0; on error it stops rather than continuing from partial output.

## Logical architecture

1. `replay_early.sh` regenerates initial cube certificates from `q4/pilot`, including its `q4/export` binary archives, `q4/local_census`, `q4/coverage`, `q4/coverage/next`, and `q4/coverage/wave2`. The negative cube audit reconstructs literal factor type requirements, full completion requirements and hitting-set conditions (or their Ramsey analogues), not SAT search results. The final corpus has 945,545 labelled cubes, including the 65 positive cubes. Its raw SHA256 is `e88b83fb88891af2898636850b36c4ddddb4dabfa1b5e2685219299c3d42063e`.
2. `replay_wave3.sh` extracts the canonical residual using packed bitsets in eight bounded blocks of 512 shards, verifies all historical per-shard counts as regression checks, regenerates and checks 30,684 labelled exact finite rules and 2,126 factorized small AP patterns, and checks every elimination reason. All nine raw hashes in `wave3/corpus.sha256` must match. Canonicality and orbit masses are audited separately. This recreates the old wave3 checkpoint without loading it.
3. **New independent coverage check** `audit_cover.cpp`: take all verified initial cubes and all colour images of the extracted first residual. Prove that their union covers every 35-bit mask. Use the same high prefix coordinates but reverse the 23 low coordinates, independently enumerate all colour permutations by seven-bit lookup tables, explicitly mark each residual image, and mark cube submasks using simple word OR operations (no contiguous-run marking from the extraction code). Assert every word in all 4,096 shards is full. This is a covering proof, not merely a comparison of counts; it does not assert disjointness of residual and cubes (the first extraction separately checks positive/negative disjointness and computes the exact residual). It is logically sufficient for the initial step of the theorem.
4. Wave4 and later wrappers regenerate exact rules or directly check local block/packet certificates. Every removed mask has a valid certificate; outputs must equal the input minus credited removals. Each subsequent input is the actual freshly generated output of the preceding phase. Full-palette checks are required for every ordinary non-AP exclusion. In particular palette failures alone are not exclusions. No historical sample completeness or solver timeout result is trusted.
5. `audit_catalogue.py` independently constructs the six mathematical positive families, checks that their 65 labelled cube representations exactly equal the positive cube records used in the initial extraction, checks the rectangle legality and disjointness, counts via Burnside and finite enumeration, and verifies that the final residual is canonical, strictly sorted and contains only bounded masks. The mathematical finite-sector theorem eliminates these, without any further computation of amalgamation diagrams.

## Fresh audit results

The consolidation replayed every load-bearing phase in a restored clean source tree, with the original literal archives and no cached input residual. The restored source blobs were individually checked against the Git blob hashes recorded at export. The one earlier corrected `reproduce4.sh` was restored in its committed form (copies both Python and C++ source files). Every intermediate expected hash was verified, and the final independently counted result is unchanged. The new independent cover checker was first piloted on 32 shards (1.71 s, limit 12 s), then one block of 512 (15.45 s), then the other seven blocks (limits 40 s per block; all exit normally, 13–17 s per block). It visits all 2^35 raw masks using fixed-size bitmaps; no extra unbounded brute force. Memory is limited to per-block prefix lists, residual images and four 1 MiB bitsets. All eight logs are retained in `AUDIT_LOG.txt`.

A genuine path bug in the historical `notes/ternary_kernels/parity_transfer/reproduce.sh` was found: the compiler/filter were referenced relative to `../parity` although their versioned source files live in `q4/pilot/q4/coverage/wave3`. The fixed wrapper passed with captured exit 0 and all six expected raw hashes; no certificates changed. Several other wrappers ran longer than the outer execution interface allowed. We checked all underlying PASS outputs and raw file hashes separately. Specifically, wave4 and finish reached their final PASS lines, and endgame reached all three literal-witness audits and its six hashes were checked by a separate `sha256sum -c`. Their wrapper exit codes were not captured in this consolidation. Pilot, palette, parity, corrected transfer and final catalogue audits have recorded exit 0. No claim that a single uninterrupted run of the newly assembled top-level wrapper was already executed: its constituent commands were executed in stages. Shell syntax of the new wrapper/subscripts was checked. This limitation does not affect the regenerated proof chain, but is relevant for reproducibility engineering.

| Checkpoint | SHA256 (raw sorted little-endian uint64 list) | Count |
|---|---|---:|
| First residual | `404a9fca21312c915441becbfb3096e8fe3a03a22d5a6b0e6997ac1444413d6a` | 4,714,117 |
| After historical larger rules | `55ff1fa052c253f609de45c0ddf2f7cb6f585298b0b62849916e21e8d18c8ce3` | 3,638,768 |
| Complete AP6 | `bc30267e27ced6bdb4bdfce9c6734db1e3126e7c70172b1212f3c11fb9b6e905` | 2,908,146 |
| Wave4 | `8e33adcded87940efe57ddd28a9295f4338d16e0236d35caebb64fb21b6067fd` | 1,092,840 |
| Palette unrestricted | `d6715e5ed498d740aaae4087ccb912ea333d09401120a772166a2b9e50e261fc` | 1,092,252 |
| Parity | `896037adc5a92acabf2a653515e4d055a1667cc5f7dcc5a3a059ab7bca834a61` | 967,916 |
| Block transfer | `a8b72a286eb3653e72f63772f9f14dfe6ee5fea6bb87d48e652f60d621d28ca7` | 395,412 |
| Endgame | `7399695e612edc8a236155c6b3a22433dac20ce95ae22513626d4f5b25fe853c` | 219,347 |
| Final residual, all bounded | `8a33d7f093309176b7d4f47e3b062bc134931fa9b36b3f895529fc9353adaf73` | 196,380 |

## What the proof trusts

The structural lemmas and group theorem, the finite certificate checkers and their arithmetic/bitset implementations, and ordinary compiler/runtime correctness. There is no trust in the SAT solver, a conjectured finite obstruction bound, or a completeness claim about the heuristic discovery. This is not a formal Lean verification and has not been independently refereed. The two independent universe algorithms make the largest coverage step substantially easier to audit. Publication should cite the exact release/commit and distinguish the mathematical bounded proof from the computer-assisted unbounded necessity proof. The first 35-bit pass and full certificate replay are significant but bounded; the new wrapper's stage caps sum to under 50 minutes, not an unlimited search.
