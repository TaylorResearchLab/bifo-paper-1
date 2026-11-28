# Recovering the remaining BIFO manuscript results

The completed 10,000-permutation cohort results can be retained. `scripts/verify_10k_results.py` reproduces their ranks, denominators, probability floor, ties and BH adjustment from the aggregate files in `data/frozen_10k/`. The remaining work concerns the intended curated benchmark and a valid full-cohort Fisher comparison for KF-NBL.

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

The manuscript describes 563 scored pathways and 18 reference pathways. The archived history of `results/chd_benchmark/pathway_metrics_full.json` contains 550/18 in four earlier revisions and 32/14 in the May 6 replacement. The corresponding evidence is recorded in `benchmark_history_audit.json`.

Recover the matching completed run from the original HPC workspace or another analysis archive. These are the required result files.

| Artifact | Required content |
| --- | --- |
| `pathway_scores_full.csv` | Complete pathway identifiers, membership counts, direct scores, degree-normalized scores, reference flags and available null statistics |
| `pathway_scores_ablation.csv` and `pathway_scores_mech.csv` | The same fields for the two comparison arms with the same declared pathway universe |
| `pathway_metrics_full.json`, `pathway_metrics_ablation.json` and `pathway_metrics_mech.json` | Scored and reference counts, ranking metrics, scoring parameters and permutation counts for the corresponding score files |
| `results_full.json`, `results_ablation.json` and `results_mech.json` | Aggregate graph counts, retained edge classes and held-out recovery metrics for those same runs |
| `chd_resampling_summary.json` and the associated resampling table | Aggregate results for the declared 3,003 splits with their scored universe and reference count |
| `baseline_comparison.csv` and `baseline_comparison.json` | Valid comparison statistics against the same declared pathway universe with a documented query and background |
| Run manifest or archived commands and log | Analysis commit, configuration and ontology versions, export and reference hashes, seed/held-out counts, file hashes and execution dates |

Older runs may use `resampling_summary.json` and `resampling_results.csv` without the `chd_` prefix. Match files by their recorded inputs and hashes rather than by their names alone. The frozen resampling tables contain `seeds` and `heldout` columns. Retain those identifiers within the private analysis workspace. Public review data need only split identifiers, aggregate scores and provenance hashes.

The matching score files should account for all 563 pathways and identify the 18 reference members. Their reported precision, enrichment and rank improvements should follow from those rows. If the intended analysis instead used 550 or 32 pathways, record that scientific choice explicitly and align the manuscript, figures and supplementary tables to that complete run. These alternatives change the evaluated pathway universe.

Two arm definitions require particular attention. The archived raw-input ablation retains 1,106 Pathway Contribution edges compared with 43,698 in the full graph. It removes the added membership export while retaining pathway links already in the raw graph. The archived mechanistic arm assigns zero direct and degree-normalized scores to every pathway. Its reported P@10 of 0.50 results from ordering tied zero scores. A zero-score arm can document loss of pathway-node signal; its arbitrary ranking cannot measure pathway recovery.

If the matching completed benchmark cannot be recovered, the bounded replacement is a rerun of the selected curated experiment and its associated comparisons with an explicitly chosen universe. The verified KF-CHD and KF-NBL 10K calculations can remain frozen.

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

The aggregate data behind the extended-context figure require recovery. Retain source identifiers, entity class, score definition and the distribution used to standardize those scores in the private analysis workspace. The existing image and biological interpretations remain historical review material pending this check.

The shared-gene count of 570 was reported against a 1,287-gene CHD list. The canonical graph analysis uses 1,276 resolved seeds. Recover identifiers at each resolution stage before reporting overlap for the canonical gene sets.

## Methods 5.4 sensitivity grid provenance

The numerical claims for the KF-CHD sensitivity grid have not been independently verified in this reconciliation. Recover the completed 20-cell grid covering M1–M4 and A1–A5. The MAF thresholds are ≤10⁻⁵, ≤10⁻⁴, ≤10⁻³ and ≤10⁻². The restart probabilities are 0.15, 0.30, 0.50, 0.70 and 0.85. M3/A3 is the canonical reference. A manifest should link that reference to its frozen outputs and identify the other 19 cells.

| Artifact | Required content |
| --- | --- |
| `figures/sensitivity/sweep_summary.csv` and any corresponding `sweep_summary.json` | One row for each of the 20 cells with MAF, restart probability, input and effective seed counts, scored and calibrated pathway counts, and WP_CILIOPATHIES score, null z, empirical p, BH q and defined ranks |
| Outputs under `runs/sweep_chd_mafalpha/cell_M{m}_A{a}/` or the actual archived locations | Complete pathway score tables, pathway metrics, conditioning summaries and execution logs for each cell. Recover the actual filenames from the run manifest if they differ from these documented paths. |
| Per-cell configuration and execution record | Exact analysis commit, ontology mapping, configuration files and commands. Record degree_norm scoring, membership rewiring, 10,000 permutations, random seed 42, pathway size limits of 8 to 300 and the retained canonical collection prefixes. Include the scripts used to prepare, execute and aggregate the grid. |
| Input provenance for each MAF row | Seed files before and after burden exclusions and identifier resolution, graph node and edge exports, membership definitions and the 17-pathway cilia reference. Record hashes and versions. Identify inputs shared across restart probabilities and any inputs that change between MAF rows. Private identifiers can remain in the analysis workspace. |

These records are needed to assess the reported resolved seed counts of 670, 1,034, 1,276 and 1,394; the claimed common 1,988-pathway universe; rank 1 in all 20 cells; null_z from 8.34 to 13.90; variation below 0.15 within each MAF row; and the reported increase in null_z across MAF thresholds. Distinguish rank among all scored pathways from rank among pathways passing the null-quality filter. Recovery and review of completed outputs can address these claims without rerunning the sensitivity grid.

## HPC file inventory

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

For benchmark identification, compare `metrics.n_pathways_scored` with `metrics.n_chd_in_reference`. The latter counts eligible references. `parameters.n_chd_reference` describes the supplied reference list and can differ. Retain 550/18 candidates as well as 563/18 candidates. The archived 550/18 result with top-ten enrichment 21.3889 and rank improvement 125.4444 matches two manuscript values. Matching counts and metrics identify a candidate for full provenance review.

The initial review requires only `bifo_hpc_inventory.json`. The file list will identify which aggregate exports and configuration records to recover next.
