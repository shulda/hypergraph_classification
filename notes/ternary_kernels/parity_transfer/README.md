# Parity-free block transfer and residual reduction

See BLOCK_TRANSFER.md for the mathematical proofs and full preflight, timings, status and counts. Final status in results_final.tsv. The frozen input is the previous parity-sector checkpoint (`hypergraph_classification_q4_parity_remaining_2026-12-11.bin.gz` in Library, or regenerate with the previous parity reproduction). Run:

```
bash reproduce.sh VERIFIED_POOL[.gz] NEW_OUTPUT_DIRECTORY
```

This verifies the input SHA256, regenerates all block rules and finite transfer reasons, and independently audits the credited exclusions and all intermediate SHA256 hashes. Requires C++17, Python3/NumPy, GNU timeout and the existing sibling parity code in the repository. No Z3 required. `certificates.tar.gz` includes literal deep and new SAT witnesses, minimized variants, sample and discovery logs, not the large derived pools or rules. New discovery is optional: `python discover.py targets.json new_sat 250 11` in a scratch directory with the earlier `parity/sat_search.py` on PYTHONPATH; use timeout 15s. For factor minimization use the previous wave4 minimizer; exact `min_input.txt` is archived, run `timeout 12s ./minimize after_nonmono.bin min_input.txt NEW.jsonl 400 8` with an executable compiled from `q4/pilot/q4/coverage/wave4/minimize_factors.cpp` and its sibling pattern_search.cpp. The compiler warning in the renamed unused `pattern_search_main` is inherited and does not affect the invoked minimizer. Use the archived literal witnesses for reproducible verification, not new solver runs.

These are non-AP certificates; no new positive construction. The final unbounded pool has 26115 canonical masks and is backed up in Library (hash in WORKLOG.md).
