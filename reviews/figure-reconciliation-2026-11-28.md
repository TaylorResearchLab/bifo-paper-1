# Figure reconciliation on 28 November 2026

Nine figures were regenerated from recorded aggregate outputs or a conceptual diagram. The manuscript image filenames and figure identifiers are preserved. Figure numbers in the manuscript are assigned by their order of appearance. The image filenames therefore remain the unambiguous identifiers used here.

## Reproducibility

Run `python scripts/generate_verified_figures.py` for the six figures reconciled initially. Numerical inputs are committed under `data/frozen_10k` and `data/reconciliation_20261128`. Run `python scripts/generate_recovered_benchmark_figures.py` for the three historical benchmark figures recovered subsequently. Source manifests record commits and checksums. The renderers use completed aggregate outputs. The numerical checks include pathway and partition counts, the cilia reference size, Fisher rank correlation and Jaccard overlap.

| Image | Pixel dimensions at 300 dpi | Change |
| --- | --- | --- |
| `fig2_gene_recovery.png` | 3060 × 3240 | Retains the archived gene metrics. Corrects the ablation label, entropy unit, average precision label and heldout probability mass definition. |
| `fig3_ablation.png` | 3060 × 2370 | Uses recovered historical 550/18 scores. Removes the invalid cohort Fisher panel and represents the mechanistic arm as zero pathway scores with ranking unevaluable. |
| `fig5_c4_controls.png` | 2820 × 1380 | Reports Notch and MAPK P@10 and average precision from their separate 550-pathway controls. Removes invalid Fisher comparisons and the unrelated 32-pathway benchmark value. |
| `fig6_resampling.png` | 3120 × 2430 | Uses the complete cbb86aa 563/18 resampling export. Corrects Fisher primary AP to 0.426 and labels the rank difference as combining conditioning and normalization. |
| `fig4_baseline_heatmap.png` | 2820 × 1320 | Replaces the stale baseline heatmap with full cohort P@10 and average precision from the later cohort subsampling exports. |
| `fig7_schematic.png` | 3120 × 1830 | Uses generic nodes and conceptual relations. Removes incorrect ranks, experimental counts and ablation outcomes. |
| `fig8_crosscohort.png` | 3660 × 2910 | Uses the verified pathway counts, the 1,852-pathway cohort intersection, all 17 cilia references and the later seed subsampling outputs. |
| `fig9_rank_vs_nullz.png` | 3240 × 1410 | Uses only calibrated pathways from the frozen 10,000-permutation results. |
| `fig10_fisher_vs_bifo_scatter.png` | 2580 × 2220 | Uses the external KF-CHD M3 Fisher comparison. Reports top 100 Jaccard as 0.54 and specifies ranks within the shared universe. |

All nine images were visually inspected after rendering. Labels and legends are fully visible.

The original `fig10_fisher_vs_bifo_scatter.R` hardcodes a gnomAD MAF threshold of 0.0001 in its title. That value conflicts with the canonical M3 label. At the current analysis commit, `runs/prepare_maf_substrate.sh` maps M1 to `maf00001`, M2 to `maf0001`, M3 to `maf001` and M4 to `maf01`. `data_prep/taylor_cohort_methods.md` defines those thresholds as MAF ≤10⁻⁵, ≤10⁻⁴, ≤10⁻³ and ≤10⁻² respectively. The regenerated image identifies the canonical M3 analysis. The manuscript M3 threshold of 10⁻³ agrees with those primary sources.

MAF tier sources at `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c` are [the substrate preparation script](https://github.com/TaylorResearchLab/bifo-graph/blob/e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c/runs/prepare_maf_substrate.sh) and [the cohort methods](https://github.com/TaylorResearchLab/bifo-graph/blob/e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c/data_prep/taylor_cohort_methods.md).

## Caption text for incorporation into the manuscript

### `fig:gene_recovery`

**Gene recovery in the curated CHD experiment.** Four propagation arms were evaluated in the full graph, the raw-input ablation and the graph restricted to mechanistic classes. Each configuration used ten seed genes and five heldout genes. The propagation arms use raw edges, metadata filtering, BIFO conditioning or random sparsification. **A** AUROC with an expanded axis from 0.97. **B** Average precision calculated from the heldout gene labels. **C** The sum of propagated probability mass over the five heldout genes. **D** PPR entropy computed with the natural logarithm and reported in nats. The raw-input ablation omits the added membership export and retains 1,106 Pathway Contribution edges after conditioning.

### `fig:baseline_heatmap`

**Cilia reference retrieval in the full cohort runs.** **A** Precision at rank 10. **B** Average precision across the ranked pathways. BIFO-PPR and seed Fisher enrichment were evaluated against 17 cilia reference pathways in each cohort. KF-CHD contains 1,276 seeds and 1,988 scored pathways. KF-NBL contains 1,395 seeds and 2,056 scored pathways. Values come from the primary full seed rows in the later cohort subsampling exports. BIFO-PPR and Fisher P@10 are 0.10 and 0.30 in KF-CHD and 0.20 and 0.30 in KF-NBL. Their average precision values are 0.110 and 0.170 in KF-CHD and 0.125 and 0.149 in KF-NBL.

### `fig:schematic`

**Conceptual graph structure for pathway scoring.** Filled gene nodes provide the seed probability distribution. Solid arrows represent admissible relations among gene and molecular entities. Dashed orange arrows represent Pathway Contribution relations that connect member genes to pathway entities. Propagated probability at each pathway node is divided by the square root of its membership size to obtain the degree-normalized score. Generic nodes and relations illustrate the scoring architecture.

### `fig:crosscohort`

**Pathway ranks and seed subsampling across the KF-CHD and KF-NBL cohorts.** **A** KF-CHD contains 1,988 scored pathways of which 1,987 pass null calibration. KF-NBL contains 2,056 scored pathways of which 2,055 pass null calibration. Each cohort has one degenerate null. **B** Degree-normalized score ranks for the 1,852 pathways shared by both cohorts. Each axis retains ranks from its complete scored universe. Teal points mark the 17 cilia reference pathways. WP_CILIOPATHIES is highlighted in orange and ranks first in both cohorts. Logarithmic axes place rank 1 at the upper right. **C** Degree-normalized score ranks of all 17 cilia reference pathways. Blue and orange points show KF-CHD and KF-NBL respectively. **D** Mean P@10 across 500 stored seed subsampling draws at each seed size. Colors identify cohorts. Solid lines show BIFO-PPR and dashed lines show seed Fisher enrichment. Draws sample genes without replacement from the full cohort seed pool. Panels A to C use the frozen 10,000-permutation exports. Panel D uses the later cohort subsampling exports.

### `fig:rank_vs_nullz`

**Pathway score rank and rewiring-null z in KF-CHD and KF-NBL.** Each point is a pathway that passes null calibration in the frozen 10,000-permutation run. Rank is determined by the degree-normalized score among all scored pathways. The horizontal logarithmic axis places rank 1 at the right. Blue points have BH q < 0.05. Grey points represent the other calibrated pathways. WP_CILIOPATHIES is highlighted in orange and ranks first by score and null z in each cohort. Its z is 13.24 with q = 0.00602061 in KF-CHD and 13.11 with q = 0.02568493 in KF-NBL. Both empirical p-values equal 1/10,001. Adjusted q-values are tied with other pathways. There are 92 pathways at q < 0.05 in KF-CHD and 60 in KF-NBL.

### `fig:fisher_vs_bifo`

**BIFO-PPR and external Fisher enrichment in the KF-CHD M3 analysis.** The scatter compares pathway ranks within the 1,988-pathway intersection of the BIFO output and the 2,619 pathways tested by Fisher enrichment using MSigDB v7.4 canonical definitions. BIFO ranks use degree-normalized score with null z as a tie breaker. Fisher ranks use the enrichment p-value with odds ratio as a tie breaker. Logarithmic axes place rank 1 at the upper right. The dashed diagonal indicates equal ranks. Colors identify the MSigDB pathway source. Open rings mark the 17 cilia reference pathways. Both methods rank WP_CILIOPATHIES first and REACTOME_DISEASES_OF_METABOLISM second within the shared universe. WP_JOUBERT_SYNDROME ranks 13th by BIFO-PPR and third by Fisher enrichment. The rank correlation is Spearman rho = 0.751. Jaccard overlap is 0.25 for the top 10 pathways and 0.538 for the top 100.

## Historical benchmark figures recovered subsequently

The three benchmark images were regenerated after recovering complete historical data from analysis commit cbb86aa. `historical_benchmark_audit.md` under `reviews/20261128/` documents the primary 550-pathway experiment and the separate 563-entry resampling universe. Figure 3 uses the primary experiment. Figure 6 uses the matching resampling data. Both explicitly identify their historical definitions. Arithmetic reproducibility is distinct from validating a final matched comparison under the selected corrected configuration.

Figure 3 shows P@10, enrichment, the combined raw-to-conditioned rank difference and positive pathway-score counts. Full and raw-input ablation each have 550 positive scores. The mechanistic arm has zero. The raw-input ablation retains 1,106 Pathway Contribution edges.

Figure 5 shows P@10 and average precision for Notch and MAPK. The two controls use 550 scored pathways with 11 and 10 eligible references respectively. Their source pathways rank first. Figure 6 shows distributions of P@10, BIFO average precision, Fisher average precision and the combined rank difference over all 3,003 partitions. Its original partition values are 0.70, 0.4088, 0.4264 and +128.9 respectively. Captions in Results Sections 3, 5 and 6 describe the regenerated panels.

## Recovered benchmark figures

The recovered historical sources resolve the provenance of Figures 3, 5 and 6. They were regenerated on 28 November 2026 with `scripts/generate_recovered_benchmark_figures.py`. The script verifies 20 aggregate input hashes before reading the stored scores and split-level results.

| Image | Recovered experiment | Corrected presentation |
| --- | --- | --- |
| `fig3_ablation.png` | Historical primary benchmark with 550 pathways and 18 references | Full and raw-input ablation P@10 are 0.70 and 0.60. The mechanistic arm has 550 zero pathway scores and an unevaluable ranking. Rank differences explicitly combine conditioning and normalization. The old mixed cohort-baseline panel is replaced. |
| `fig5_c4_controls.png` | Two controls with 550 pathways each | Notch and MAPK P@10 are 0.50 and 0.10. Average precision is 0.450 and 0.174. Reference counts are 11 and ten. The earlier explanation of expected negative rank improvement is removed. |
| `fig6_resampling.png` | Historical exhaustive analysis with 563 pathways, 18 references and 3,003 partitions | Uses the recovered cbb86aa distribution. Primary BIFO AP is 0.408756 and Fisher AP is 0.426412. BIFO AP exceeds Fisher AP in 722 partitions, or 24.0%. |

The historical primary and exhaustive experiments use different membership filters. Their figures retain those declared universes. The rank-difference statistic uses raw direct PPR on one side and conditioned degree-normalized PPR on the other. The figure records its implemented definition. A comparison isolating conditioning requires the same normalization in both arms.

| Regenerated image | SHA-256 |
| --- | --- |
| `fig3_ablation.png` | `5a26d4ac7c2b98c3c3534464f3d4f234ab0efe719fbd7a069cf5f5ee868a3622` |
| `fig5_c4_controls.png` | `cc0bcaa4c66f3dfa76007467b0abc309d7da0c2832d97dc1a66ae1b1366290c0` |
| `fig6_resampling.png` | `180c8a1ffd1fc23a99262266a0cee048c5652d45bb62fc1cad17568a3715311a` |

## Extended-context figure awaiting the HPC aggregate check

`fig11_multi_entity_strips.png` remains an archived image with an explicit review caption. Its subtitle is clipped at the right edge. The underlying node table has now been located on HPC. The source-code audit establishes that the saved z uses positive-score HGNC genes outside the seed set as its reference, with population standard deviation. The historical compound rule includes clinical-vocabulary names.

Methods 16 and Results 7.7 describe those implemented definitions. The narrow HPC helper will verify the subtitle count, plotted-class counts, standardization and selected labels from the original node export. The recovered source definitions and the helper command are in `reviews/20261128/extended_context_source_audit.md`. A revised figure follows that numerical check.
