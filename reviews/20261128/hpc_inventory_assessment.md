# HPC recovery assessment on 28 November 2026

The uploaded inventory locates the canonical cohort outputs and their graph inputs in the original HPC project. The canonical pathway metric summaries and conditioning summaries have exact SHA-256 matches to the frozen source. Completed aggregate sensitivity and historical benchmark results are also recoverable. These findings support continued reconciliation from existing outputs.

## Evidence and scope

The inventory was created on 28 November 2026. Its SHA-256 is `69450a269795542239d4397b5948ac9240a8541f670ae9ba81d362a8da161793`. The project root is `/mnt/isilon/taylor_lab/data/projects/BIFO_2026`.

The search examined 703 directories and 8,934 filenames. It recorded 1,318 candidates with no traversal errors or reached traversal limits. It hashed 221 files. Another 406 files exceeded the 8 MiB individual limit. The remaining 691 files received metadata after the 128 MiB content budget was exhausted. File presence and size therefore have broader coverage than byte-level verification.

The accompanying `hpc_inventory_assessment.json` preserves the relevant BIFO file records and their comparisons with retrieved sources. A filename absent from this inventory may fall outside its matching rules. Modification times record filesystem state and do not establish execution dates.

## Canonical cohort outputs

All paths in the following table are relative to the project root.

| Evidence | KF-CHD | KF-NBL | Assessment |
| --- | --- | --- | --- |
| Canonical output directory | `bifo-graph/results/kf_chd` | `bifo-graph/results/kf_nbl` | Located |
| `pathway_metrics_standard.json` | Exact frozen hash | Exact frozen hash | Parameters and aggregate metrics match |
| `results.json` | Exact frozen hash | Exact frozen hash | Conditioning summaries match |
| `pathway_scores_standard.csv` | 976,831 bytes | 1,019,313 bytes | Sizes match. Narrow hash verification is the next step |
| `node_scores.tsv.gz` | 31,290,878 bytes | 33,598,012 bytes | Located. Contents require targeted inspection |
| Graph exports, node index and score vectors | Located | Located | Presence and size recorded |

The nested `kf_chd_results` and `kf_nbl_results` directories contain duplicate summary hashes and matching score-table sizes. Equality of the large compressed node tables remains to be checked.

The frozen cohort source is [analysis commit 0d18047](https://github.com/TaylorResearchLab/bifo-graph/tree/0d18047c67d764cde82f47e738f63838eb014f68/results). The verified counts remain 1,988 scored and 1,987 passing the null-quality filter for CHD, and 2,056 scored and 2,055 passing the filter for NBL. The metric files record 10,000 permutations, restart probability 0.5 and random seed 42.

| Summary | SHA-256 |
| --- | --- |
| CHD pathway metrics | `a231b38d16b005f847fa508a415d44b1c280337c034a44803d660a8ee88b8d7e` |
| NBL pathway metrics | `08b6d0be92320d7e96bde7fc576957c3970ca9bc6cd0a571529f4460f086bd20` |
| CHD conditioning results | `31df814cc0f8d95f826240346cdbc6634e4f0a78efa1e6569c5aa54feeca6a28` |
| NBL conditioning results | `b5a97c61426510a35ae4fced013461eeeb96ccd3324d37c2189927cf5a36a32e` |

The current resampling summaries match the later analysis revision. The `.pre10K.json` summaries match the earlier frozen versions. Their distinct provenance is retained.

## Sensitivity grid recovered

The 20-cell CSV and JSON summaries were recovered from [analysis commit e36bf7d](https://github.com/TaylorResearchLab/bifo-graph/tree/e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c/figures/sensitivity). The JSON hash matches the HPC file exactly. The CSV matches its HPC file size. Exact source bytes and provenance are preserved under `data/recovered_20261128/sensitivity`.

The summary records WP_CILIOPATHIES at rank 1 in all 20 cells. The canonical M3/A3 row agrees with the frozen CHD results. The scored universes are 1,729, 1,916, 1,988 and 2,014 pathways across the four MAF thresholds. The respective numbers passing the null-quality filter are 1,725, 1,915, 1,987 and 2,013. Null z ranges from 8.30 to 13.89. The largest range across restart probabilities within a MAF tier is 0.173.

These findings correct Methods 5.4. `scripts/verify_sensitivity_summary.py` reproduces the aggregate audit. The per-cell pathway tables, seed counts, input hashes, commands and execution records remain necessary for complete computational provenance. See `sensitivity_audit.md`.

## Historical benchmark recovered from Git history

[Analysis commit cbb86aa](https://github.com/TaylorResearchLab/bifo-graph/tree/cbb86aa0ca84a805052301d3039423229f2840b6/results/chd_benchmark) contains both a 550-pathway primary experiment and a 563-pathway exhaustive resampling experiment. Each contains 18 eligible reference pathways. The 13 additional resampling entries arise from different vocabulary and name filters. They comprise eight concepts outside the primary pathway vocabularies and five names caught by the primary `MIR` exclusion.

The later 32-pathway experiment has 14 eligible references. Its membership map uses the raw edge file, a minimum size of three and canonical/cardiac collection filters. The historical 550-pathway experiment uses the merged raw and added membership edges, a minimum size of eight and its recorded vocabulary/name filters. Reconstructing these memberships reproduces both pathway sets and every stored member count without running PPR. The archived full and mechanistic PPR vectors are byte-identical between the earlier and later versions. The difference therefore includes a change to the scoring experiment.

The historical rank-improvement statistic compares ranks from raw direct PPR with ranks from conditioned PPR divided by the square root of membership size. Its interpretation combines conditioning and normalization. The stored primary and exhaustive values can be reproduced as recorded while that distinction remains explicit.

The earlier Fisher AP values of 0.351 across splits and 0.431 for the primary split belong to an older 550-pathway resampling version. The 563-pathway version gives approximately 0.349 and 0.426. Manuscript sections now identify the experiments separately. Complete sources, filtered aggregate tables and the numerical audit are recorded in the benchmark recovery files. A final matched comparison requires the intended universe, valid Fisher construction and matching score definitions.

## Extended-context figure

The Figure 11 input exists at `bifo-graph/results/kf_chd/node_scores.tsv.gz`. The plotting code reads the saved `z_global_nonseed` column. The exporter defines this score using positive-score HGNC genes outside the seed set as its reference and uses the population standard deviation.

The subtitle denominator is computed before entity-class filtering and before the HGNC sampling step. The historical compound mapping also admits many clinical-vocabulary names. Methods 16 and the Figure 11 discussion now describe those implemented rules. Exact counts, reference moments and selected labels require the narrow aggregate report described below. See `extended_context_source_audit.md` for the pinned scripts and hashes.

## NBL Fisher comparison

The inventory identifies the original NBL `baseline_comparison.json` with SHA-256 `d7cb6f03cb34d3aac642c8a5bf18aa0f2ab0592e8c5a7b67768176fd2217f12e`. This is the previously audited version with an inconsistent seed query and background. The independently generated external MSigDB v7.4 Fisher summaries found in this inventory all belong to CHD M1–M4.

The later NBL subsampling summary supplies aggregate full-cohort Fisher P@10 of 0.30 and AP of 0.14926520109145525. A valid complete NBL Fisher pathway table still requires recovery or deterministic recalculation from verified query/background sufficient statistics. This calculation is separate from the completed graph propagation and rewiring runs.

## Next HPC evidence

Run the helper from the updated manuscript review branch. It uses Python 3.9 or later and the standard library.

```sh
BIFO_ROOT=/mnt/isilon/taylor_lab/data/projects/BIFO_2026
BIFO_RECOVERY=$(mktemp -d "$BIFO_ROOT/recovery_evidence.XXXXXX")
python3 scripts/export_hpc_review_evidence.py \
  --bifo-graph "$BIFO_ROOT/bifo-graph" \
  --output "$BIFO_RECOVERY/bifo_hpc_review_evidence.json"
```

Upload the resulting `bifo_hpc_review_evidence.json`. It contains both cohort score-table hash comparisons and a bounded aggregate audit of Figure 11. HGNC gene names and identifiers, seed flags and the full node table remain on HPC. The helper reads completed outputs and writes a new report. The original graph and analysis repositories remain unchanged.
