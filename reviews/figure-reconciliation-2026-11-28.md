# Figure reconciliation on 28 November 2026

Six figures were regenerated from recorded aggregate outputs or a conceptual diagram. The manuscript image filenames and figure identifiers are preserved. Figure numbers in the manuscript are assigned by their order of appearance. The image filenames therefore remain the unambiguous identifiers used here.

## Reproducibility

Run `python scripts/generate_verified_figures.py`. Numerical inputs are committed under `data/frozen_10k` and `data/reconciliation_20261128`. Their manifests record source commits and checksums. The renderer checks those hashes and verifies row counts, subsampling counts, the cilia reference size, Fisher rank correlation and Jaccard overlap. No analytical run was repeated.

| Image | Pixel dimensions at 300 dpi | Change |
| --- | --- | --- |
| `fig2_gene_recovery.png` | 3060 × 3240 | Retains the archived gene metrics. Corrects the ablation label, entropy unit, average precision label and heldout probability mass definition. |
| `fig4_baseline_heatmap.png` | 2820 × 1320 | Replaces the stale baseline heatmap with full cohort P@10 and average precision from the later cohort subsampling exports. |
| `fig7_schematic.png` | 3120 × 1830 | Uses generic nodes and conceptual relations. Removes incorrect ranks, experimental counts and ablation outcomes. |
| `fig8_crosscohort.png` | 3660 × 2910 | Uses the verified pathway counts, the 1,852-pathway cohort intersection, all 17 cilia references and the later seed subsampling outputs. |
| `fig9_rank_vs_nullz.png` | 3240 × 1410 | Uses only calibrated pathways from the frozen 10,000-permutation results. |
| `fig10_fisher_vs_bifo_scatter.png` | 2580 × 2220 | Uses the external KF-CHD M3 Fisher comparison. Reports top 100 Jaccard as 0.54 and specifies ranks within the shared universe. |

All six images were visually inspected after rendering. Labels and legends are fully visible.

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

## Figure claims that still depend on source recovery

The original numerical images `fig3_ablation.png`, `fig5_c4_controls.png` and `fig6_resampling.png` are retained for review. Their data provenance and relation to the 563-pathway manuscript experiment remain under examination. They should be read with the manuscript review status.

`fig3_ablation.png` mixes a 550-pathway heading with values from the archived 32-pathway experiment. Its baseline rank panel includes the malformed Fisher rank 365. The mechanistic arm displays P@10 = 0.50 although all archived mechanistic pathway scores are zero and their ordering is arbitrary.

`fig5_c4_controls.png` refers to a curated CHD rank improvement of +1.6 in its image text. That is an archived 32-pathway value and differs from the manuscript claim of +125.4 for the 563-pathway experiment.

`fig6_resampling.png` plots the archived 31-pathway resampling experiment. Its primary split has P@10 = 0.80 and rank improvement about +2.8. These values differ from the manuscript experiment that reports P@10 = 0.70 and rank improvement +128.9.

`fig11_multi_entity_strips.png` is retained. Its subtitle is clipped at the right edge. The underlying full entity score export was not retrieved for this reconciliation. Its score is a descriptive standardization over nonseed entities and has a different reference distribution from the membership null used in the pathway figures.
