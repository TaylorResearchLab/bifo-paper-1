# Aggregate inputs for the reconciled figures

These files contain completed analysis outputs used by `scripts/generate_verified_figures.py`. The renderer reads the committed aggregate data and produces figures 2, 4, 7, 8, 9 and 10 under their existing image filenames. It performs no graph propagation, seed subsampling, enrichment tests or null permutations.

Run the renderer from the repository root.

```sh
python scripts/generate_verified_figures.py
```

Python requires `numpy`, `pandas`, `matplotlib` and `scipy`. The script checks SHA256 hashes before rendering. The manifest records the original source commit, Git blob hash, SHA256 hash, file path and projection for each aggregate input.

## Sources and scope

| Input | Source commit in `TaylorResearchLab/bifo-graph` | Use |
| --- | --- | --- |
| `*_seed_subsampling.csv` and `*_subsampling_metadata.json` | `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c` | Full cohort P@10 and average precision plus the stored 500 subsampling draws at each of 10, 20 and 30 seeds |
| `kf_chd_fisher_m3_comparison.csv` and associated summaries | `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c` | Comparison with the external MSigDB v7.4 Fisher analysis in KF-CHD |
| `curated_gene_recovery_*.json` | `0d18047c67d764cde82f47e738f63838eb014f68` | Archived gene recovery metrics for four propagation arms in three graph configurations |
| `../frozen_10k/*_pathways.csv` | `0d18047c67d764cde82f47e738f63838eb014f68` | Cohort pathway ranks and calibration summaries from the 10,000-permutation runs |

The subsampling tables retain six aggregate columns. Gene identifiers and the lists of genes in individual draws are excluded. `boot_id = -1` identifies the full seed run. Other rows represent sampling without replacement within each draw. The stored column name `boot_id` is retained to preserve its relation to the original output.

The cohort subsampling Fisher scores and the external MSigDB v7.4 Fisher comparison represent distinct recorded comparisons. Figure 4 uses primary metrics from the cohort subsampling exports. Figure 10 uses only the external KF-CHD M3 comparison. The external Fisher analysis tests 2,619 pathways. Its Figure 10 comparison re-ranks both methods within their 1,988-pathway intersection.

The curated gene recovery inputs reproduce the values in Figure 2. In `pipeline/bifo_conditioning.py`, `localization` sums propagated probability over heldout genes. Entropy uses the natural logarithm and is measured in nats. The stored `auprc` metric is computed by `sklearn.metrics.average_precision_score`. Figure 2 uses those definitions. These gene metrics do not resolve the inconsistent pathway universes and pathway recovery metrics in the other curated experiment figures.

Figure 7 is a conceptual diagram using generic nodes. It contains no measured counts or named biological interactions.
