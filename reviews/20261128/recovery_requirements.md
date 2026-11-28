# Recovering the remaining BIFO manuscript results

The completed 10,000-permutation cohort results can be retained as historical measurements. `scripts/verify_10k_results.py` reproduces their ranks, denominators, probability floor, ties and BH adjustment from the aggregate files in `data/frozen_10k/`. The principal scientific question now concerns disease-associated variation relative to the population reference and the additional information supplied by the graph. The intended curated benchmark and a valid full-cohort Fisher comparison for KF-NBL remain part of that review.

## Population reference and method assessment

The [population background assessment](population_background_assessment.md) reconciles the July 1KG community records and the completed CHD carrier-frequency subtraction experiment. The approved closeout distinguishes AutoGVP P/LP population analyses from the separate VEP HIGH subtraction analysis. Cilia membership enrichment occurs in the population reference. The recorded CHD subtraction weakens complement and xenobiotic communities while leaving a keratin-family signal that the reviewers associated with gene properties and sequence observation.

These are retrieved analysis records pending independent checks of their numerical exports. The HPC inventory locates the population and CHD subtraction outputs. Their source definitions, seed resolution counts and community tables need to be linked to exact run provenance. Existing person-level carrier evidence and callable coding regions are the inputs for a proposed matched population contrast. The proposal measures both total burden and the distribution of burden across genes.

The assessment also documents three source findings. The contributing_seeds field copies a global list into every pathway. The PPR implementation rescales surviving mass after dangling-node loss. One export generator can reverse incoming relationships. The executed export provenance determines the historical scope of the direction finding. A future common-graph comparison needs explicit direction, a common score scale and pathway-specific attribution. Proposed implementation and validation belong in bifo-flow.

The current PDF is a recovery review of the historical results. The population assessment is additional scientific review. Its proposed statistics and comparisons have not been run.

## Verified cohort evidence

Run this command from the manuscript repository to reproduce the public aggregate audit.

```bash
python scripts/verify_10k_results.py
```

An optional comparison against the original analysis exports verifies the source hashes and every published CSV value.

```bash
python scripts/verify_10k_results.py --source-root /path/to/verified/bifo-graph
```

The report is written to `reviews/20261128/10k_numeric_audit.json`. The source files are pinned to analysis commit `0d18047c67d764cde82f47e738f63838eb014f68`. The audit uses completed outputs and requires no propagation or permutation calculation.

## Curated benchmark source

The historical benchmark files have been recovered from Git history. Analysis commit `cbb86aa0ca84a805052301d3039423229f2840b6` contains a 550-pathway primary experiment and a separate 563-pathway exhaustive resampling experiment. Both contain 18 eligible reference pathways. The current HPC checkout contains the later 32-pathway experiment with 14 eligible references.

The 550-pathway scoring universe uses merged raw and added pathway-membership edges with the recorded vocabulary/name exclusions and size limits of 8 to 300. The 563-pathway resampling universe retains 13 additional entries because its membership builder uses different vocabulary/name filtering. The later 32-pathway universe uses raw membership edges, size limits of 3 to 300 and canonical/cardiac collection filters. Reconstruction of the membership maps reproduces both the earlier and later scored pathway sets and member counts without PPR. Full and mechanistic PPR vectors have identical hashes across these versions.

The historical score tables and split-level aggregates support arithmetic reconstruction of their reported metrics. Their final scientific comparison requires an explicit choice of pathway universe and compatible score definitions. The stored rank-improvement statistic compares raw direct PPR ranks with conditioned degree-normalized ranks. It therefore combines conditioning and normalization. The manuscript now distinguishes the 550-pathway primary analysis from the 563-pathway exhaustive analysis.

The raw-input ablation retains 1,106 Pathway Contribution edges compared with 43,698 in the full graph. It removes the added membership export while retaining pathway links already in the raw graph. The mechanistic arm assigns zero direct and degree-normalized scores to every pathway. Its arbitrary tied ordering is treated as unevaluable.

The historical benchmark tables and Figures 3, 5 and 6 have been regenerated from the recovered aggregates. The remaining benchmark requirements are a declared final scoring universe, a valid matched Fisher comparison and a comparison using the same normalization in both propagation arms. Recovered aggregate sources and their manifests are preserved under `data/recovered_20261128/benchmark`. The historical resampling exports omit seed and heldout identity columns from public review data. Complete private inputs remain in the original analysis workspace.

Future analysis changes belong in `bifo-flow`. The preserved `bifo-graph` and `bifo-ppr` repositories provide the original source record. The verified KF-CHD and KF-NBL 10K calculations remain frozen.

## Valid KF-NBL Fisher comparison

The archived KF-NBL `baseline_comparison.csv` contains an invalid seed Fisher test. Its implementation removes seeds from the background and then computes the query size from the intersection with that background. The resulting query size is zero while overlap counts can be positive. This explains its zero p-values and tied ordering.

Recover a corrected completed KF-NBL Fisher export or reconstruct the exact test from verified sufficient statistics. The following artifacts are sufficient for a reviewable aggregate comparison.

| Artifact | Required content |
| --- | --- |
| `pathway_scores_fisher.csv` | Canonical pathway identifier or a mapping to it, pathway name, overlap k, pathway size K, query size n, background size N, raw p-value, BH q-value and rank |
| `fisher_summary.json` | Cohort and variant/MAF definition, query count before and after identifier mapping, dropped counts, gene-set release, pathway filters, number of tested pathways, background definition and tie rule |
| Query, background and gene-set provenance | Hashes and versions of the private input gene set, eligible background and pathway definitions, including the symbol mapping method |
| `method_comparison.csv` and summary | The matched pathway intersection, BIFO score and null z, Fisher p/q, ranks and deterministic comparison metrics |

The sufficient statistics must satisfy `0 ≤ k ≤ min(K, n)`, `K ≤ N`, `n ≤ N` and `N - K - n + k ≥ 0`. Query genes and pathway members must refer to the same eligible background. BH adjustment should cover the declared Fisher testing family. The BIFO scored denominator and the Fisher testing denominator should each be reported explicitly.

A deterministic Fisher recalculation from validated k, K, n and N requires no graph propagation or new rewiring permutations. Use a one-sided upper-tail probability and stable numerical evaluation. A matching corrected NBL result is needed before the manuscript can state that seed-only Fisher also ranks WP_CILIOPATHIES first in both cohorts. The recovered external MSigDB v7.4 CHD comparison addresses CHD separately.

## Review records

`source_audit.md` and `source_audit.json` preserve the source findings at the start of reconciliation. `benchmark_history_audit.json` records the five archived benchmark revisions. `10k_numeric_audit.json` is regenerated by the public audit script. These records contain aggregate values, file locations and hashes. They omit contributing seed identifiers and patient-level inputs.

## Additional source checks

The canonical node-score file for Figure 11 has been located on HPC. The pinned exporter defines `z_global_nonseed` relative to positive-score HGNC genes outside the seed set and uses a population standard deviation. The plotting code reads this saved field. Its subtitle counts nodes before class filtering and HGNC sampling. Its historical compound class also includes clinical-vocabulary concepts. Methods 16 now describes these rules. `extended_context_source_audit.md` records the code and hashes.

Run `scripts/export_hpc_review_evidence.py` to verify the count, reference moments, selected non-gene labels and class distributions from the existing node table. The same helper hashes both canonical pathway score CSVs. See the next-step command in `hpc_inventory_assessment.md`. The resulting JSON supplies aggregate evidence while seed identities and HGNC identifiers remain on HPC.

The shared-gene count of 570 was reported against a 1,287-gene CHD list. The canonical graph analysis uses 1,276 resolved seeds. Recover identifiers at each resolution stage before reporting overlap for the canonical gene sets.

## Methods 5.4 sensitivity grid provenance

The aggregate summaries for all 20 cells have been recovered from analysis commit `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c`. The JSON has an exact hash match to the HPC copy. The CSV and JSON agree on their shared values. `scripts/verify_sensitivity_summary.py` checks source hashes, cell coverage, per-tier counts and the canonical M3/A3 comparison. The audit and findings are recorded in `sensitivity_audit.json` and `sensitivity_audit.md`.

The grid covers MAF thresholds of 10⁻⁵, 10⁻⁴, 10⁻³ and 10⁻² and restart probabilities of 0.15, 0.30, 0.50, 0.70 and 0.85. Stored WP_CILIOPATHIES rank is 1 throughout. The scored pathway counts are 1,729, 1,916, 1,988 and 2,014 across MAF tiers. Null z ranges from 8.30 to 13.89. The maximum within-tier range is 0.173. These values correct the earlier common-universe and range claims.

The remaining computational provenance requires the following records.

| Artifact | Required content |
| --- | --- |
| Per-cell pathway score and metric exports | Complete tables for independent reranking and BH verification across the grid |
| Execution record | Analysis commit, configuration, commands, permutation count, random seed and software versions |
| Inputs for each MAF tier | Seed counts before and after exclusions and identifier resolution, graph export hashes, membership definitions and reference hashes |
| Grid aggregation code | The mapping from completed cell outputs to the archived CSV and JSON summaries |

The HPC inventory lists the aggregate summaries. It reports no matching filenames under the expected sweep run directory. That result describes the inventory's filename rules. Input identifiers can remain in the original analysis workspace.

## HPC file inventory

The first inventory has been received and assessed. See `hpc_inventory_assessment.md` and its accompanying JSON for the actual results. The next requested file is `bifo_hpc_review_evidence.json` from the narrow aggregate helper. The command below documents the initial inventory procedure for reuse.

The recorded HPC project root is `/mnt/isilon/taylor_lab/data/projects/BIFO_2026`. Completed analyses occur both within `bifo-graph/results` and in sibling work directories. Recorded locations include `runs/analysis_2026-05-04/chd`, `runs/sweep_chd_mafalpha`, `kf_chd_results`, `kf_chd_results_perm10k`, `kf_nbl_results` and `kf_nbl_results_perm10k`. The inventory searches the project root to cover these locations.

Run the following from a checkout of this manuscript review branch on the HPC.

```sh
BIFO_ROOT=/mnt/isilon/taylor_lab/data/projects/BIFO_2026
BIFO_RECOVERY=$(mktemp -d "$BIFO_ROOT/recovery_inventory.XXXXXX")
python3 scripts/inventory_hpc_recovery.py \
  --root "$BIFO_ROOT" \
  --output "$BIFO_RECOVERY/bifo_hpc_inventory.json"
```

The script uses Python 3.8 or later and its standard library. It reads source files in place and creates one new JSON report. The report contains file locations, sizes, modification times, small-file SHA-256 hashes, repository heads, selected aggregate JSON fields and pathway table counts. Gene lists, table rows and log excerpts remain in the source files. The script does not execute analyses or change a checkout.

Default search limits are ten directory levels, 10,000 directories, 200,000 filenames and 3,000 matching files. Content reads are limited to 8 MiB per file and 128 MiB in total. Large files receive metadata entries. The report records any reached limits or unreadable paths. Environment directories and named individual-patient directories are excluded. Directory symlinks are recorded without recursive traversal. File symlinks are read only when their resolved targets fall within the supplied roots. Additional roots can be supplied explicitly with `--root` after the first report identifies them.

The inventory includes both `*_standard` and `*_full` pathway exports. It also finds resampling, Fisher, sensitivity and provenance files. `node_scores.tsv.gz` is a candidate source for the extended-context figure. Archives receive metadata and, when small enough, a hash. They remain compressed.

For benchmark identification, compare `metrics.n_pathways_scored` with `metrics.n_chd_in_reference`. The latter counts eligible references. `parameters.n_chd_reference` describes the supplied reference list and can differ. The historical 550/18 primary experiment and 563/18 exhaustive experiment have now been recovered separately. Their recorded membership filters explain the denominator difference.

The initial inventory report has served its purpose. The narrow helper will next verify the canonical score hashes and the Figure 11 source aggregates.
