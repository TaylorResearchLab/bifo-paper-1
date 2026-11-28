# BIFO frozen result audit

This record describes the initial frozen-source inspection. Subsequent recovery is documented in [the historical benchmark audit](historical_benchmark_audit.md), [the sensitivity audit](sensitivity_audit.md) and [the HPC assessment](hpc_inventory_assessment.md). Those records resolve the earlier missing 563-pathway resampling source and identify the separate 550-pathway primary experiment.

The 10,000-permutation cohort results are internally consistent at `TaylorResearchLab/bifo-graph` commit `0d18047c67d764cde82f47e738f63838eb014f68`. Other files in the same repository preserve earlier analyses. Cohort results, legacy baselines and the curated benchmark therefore require separate provenance.

## Verified cohort values

| Quantity | KF-CHD | KF-NBL |
| --- | ---: | ---: |
| Scored pathways | 1,988 | 2,056 |
| Rows passing the implemented calibration filter | 1,987 | 2,055 |
| WP_CILIOPATHIES rank by degree_norm | 1 | 1 |
| WP_CILIOPATHIES rank by null_z | 1 | 1 |
| Null z | 13.238322243060727 | 13.11357397786426 |
| Empirical p | 1/10,001 | 1/10,001 |
| BH q | 0.0060206100602061 | 0.0256849315068493 |
| Pathways sharing the minimum p and q, including WP_CILIOPATHIES | 33 | 8 |
| Pathways with q < 0.05 | 92 | 60 |
| Pathways with q < 0.01 | 40 | 0 |
| WP_CILIOPATHIES member-mean null z | 0.9741596849046024 | -0.0503031440708777 |
| WP_CILIOPATHIES member-mean p | 0.0795920407959204 | 0.290970902909709 |
| WP_CILIOPATHIES member-mean q | 0.7570764454655012 | 1.0 |

Independent BH recalculation from the stored calibrated p-values agrees with the stored q-values within 2.22e-16. Scoring CSVs and their summaries have exact Git blob matches. SHA256 values for all downloaded source files are recorded in `download_hashes.json`.

The excluded row is `MSIGDB:M27006`, `REACTOME_TERMINAL_PATHWAY_OF_COMPLEMENT`, in both cohorts. It has eight members. Its observed score divided by the null mean is 10.896894095117782 for KF-CHD and 10.519531814597466 for KF-NBL. These exceed the implemented threshold of 10. The term calibrated in the archived column identifies this filter result.

The membership-rewiring implementation rebuilds the operator and reruns PPR for every permutation. Seeds and nonbridge edges remain fixed. The separate member-mean null samples gene sets from fixed observed gene scores. The frozen parameters specify alpha = 0.5 and random seed 42. The membership null uses 10,000 permutations.

## Legacy Fisher files

The frozen `results/kf_*/baseline_comparison.csv` files report WP_CILIOPATHIES ranks 365 and 694 for seed Fisher enrichment. They contain exact zero p-values from a degenerate query universe. `build_membership_and_universe` excludes all seed IDs. The default `seed_fisher_enrichment` subsequently computes the query size as the intersection of seeds and that universe. This yields n = 0 while pathway overlap k can be positive.

These artifacts do not substantiate the manuscript explanation of floating-point underflow. Reintroducing seeds into archived counts would require a new definition of the tested background. The original background contains all C-prefixed nodes. Independently verified external GMT baseline results provide a preferable source for the manuscript comparison. The figure audit is checking the newer external MSigDB v7.4 results.

## Curated benchmark

The frozen curated benchmark contains 32 scored pathways and 14 reference pathways. Full and raw-input ablation both have stored P@10 = 0.70. The mechanistic arm has zero direct scores and zero degree-normalized scores for every pathway. Its recorded P@10 = 0.50 follows ordering among ties and cannot be interpreted as pathway recovery performance.

The raw-input ablation retains 1,106 Pathway Contribution edges. The full graph contains 43,698. This ablation omits the additional pathway-membership export while preserving pathway links already present in the raw graph. The scoring code uses direct pathway scores divided by the square root of degree. It has no fallback from a zero direct score to a member-mean score.

The complete main-ancestry history of `results/chd_benchmark/pathway_metrics_full.json` was inspected. Four earlier revisions contain 550 scored pathways and 18 reference pathways. The May 6 replacement contains 32 and 14. None of these five archived revisions contains the manuscript claim of 563 scored pathways. `benchmark_history_audit.json` records the exact commits and metrics. The earlier 550-pathway results and later 32-pathway results describe different analyses. A matching 563-pathway source is required to retain that claim.

## Preserved evidence

`source_audit.json` contains the initial source findings and hashes with contributing seed identifiers removed. `benchmark_history_audit.json` contains the historical benchmark metrics. Public pathway aggregates are in `data/frozen_10k/` at the repository root. `scripts/verify_10k_results.py` reproduces the numerical checks from those aggregates and writes `10k_numeric_audit.json` in this review directory. Original analysis exports remain identified by their commit, repository paths and hashes. The review reused completed propagation and permutation outputs.
