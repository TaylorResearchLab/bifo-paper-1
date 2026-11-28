# Recovered historical benchmark aggregates

These files document the historical 550-pathway primary benchmark, two exhaustive resampling versions and the later 32-pathway scoring definition. They support source reconciliation. The final comparison under a selected corrected configuration remains under review.

Run `python scripts/verify_historical_benchmark.py` from the manuscript repository. The script verifies source-derived file hashes and reproduces the archived arithmetic. It performs no graph propagation or permutation calculation.

The manifest records each original file path, commit, Git blob SHA, SHA-256 and transformation. Score tables retain pathway aggregates. Resampling tables omit the seed and heldout identity columns. Their split identifiers contain only combinatorial indices from 0 through 14. Source order in the primary score tables preserves stable sorting of tied scores.

`membership_universe.csv` contains distinct member counts for the union of 567 entries. It reproduces the historical 550 and 563 universes and the later 32-pathway universe. Raw graph edges and member identities remain in the original analysis archive.

Read `reviews/20261128/historical_benchmark_audit.md` for the experiment definitions, the mixed Fisher versions, the role of degree normalization in the rank difference and the limits of interpreting the May 6 replacement.
