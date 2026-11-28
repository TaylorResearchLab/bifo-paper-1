# BIFO-PPR manuscript

This repository contains the BIFO-PPR pathway-analysis manuscript and its reproducibility records. The BIFO ontology preprint is a separate publication.

The current review reconciles Kids First cohort results to completed 10,000-permutation analyses. The curated benchmark requires source reconciliation before submission.

## Current review

- [Recovery requirements](reviews/20261128/recovery_requirements.md)
- [HPC inventory assessment](reviews/20261128/hpc_inventory_assessment.md)
- [Recovered sensitivity audit](reviews/20261128/sensitivity_audit.md)
- [Figure 11 source audit](reviews/20261128/extended_context_source_audit.md)
- [Numerical audit](reviews/20261128/10k_numeric_audit.json)
- [Original source audit](reviews/20261128/source_audit.md)
- [Historical benchmark recovery](reviews/20261128/historical_benchmark_audit.md)
- [Benchmark version history](reviews/20261128/benchmark_history_audit.json)
- [Figure reconciliation](reviews/figure-reconciliation-2026-11-28.md)
- [PDF build validation](reviews/20261128/build_validation.md)
- [Notion recovery record](https://app.notion.com/p/42629187800881e295acc30f7f2748e6)

Scientific source is in `content/`. Earlier LLM interpretations and superseded supplementary comparisons are preserved in `archive/`.

## Source versions

| Material | Analysis repository commit | Aggregate inputs |
| --- | --- | --- |
| KF cohort 10K pathway scores | `0d18047c67d764cde82f47e738f63838eb014f68` | `data/frozen_10k/` |
| Corrected resampling and KF-CHD external Fisher comparison | `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c` | `data/reconciliation_20261128/` |
| Recovered KF-CHD sensitivity summaries | `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c` | `data/recovered_20261128/sensitivity/` |
| Historical curated benchmark and exhaustive resampling | `cbb86aa0ca84a805052301d3039423229f2840b6` | `data/recovered_20261128/benchmark/` |

Manifests record original paths, Git blob identifiers, SHA-256 hashes and aggregate transformations. Complete input identifiers remain in the original analysis workspace.

## Reproduce checks, tables and figures

```bash
python -m pip install -r requirements-reconciliation.txt
python scripts/verify_10k_results.py
python scripts/verify_sensitivity_summary.py
python scripts/verify_historical_benchmark.py
python scripts/verify_recovered_controls.py
python scripts/generate_supp_tables.py --update-supplement
python scripts/generate_verified_figures.py
python scripts/generate_recovered_benchmark_figures.py
```

The numerical audit and table generator use the Python standard library. Figure dependencies are pinned in `requirements-reconciliation.txt`. The scripts verify input hashes and reuse completed outputs. They run no propagation, subsampling or permutations.

To compare every aggregate value with the original pinned exports, run `python scripts/verify_10k_results.py --source-root /path/to/verified/bifo-graph`.

These commands reproduce reporting from saved outputs. Reproducing the original computation also requires the inputs and software versions listed in the recovery requirements.

## Build the manuscript

See [build instructions](build/README.md) for the Manubot environment and local PDF renderer. Cached references in `content/manual-references.json` preserve the bibliographic metadata used in this review. Regenerate tables and figures before building. The `gh-pages` branch contains generated output and is updated through the build workflow.

## Remaining source reconciliation

Historical sources now distinguish a 550-pathway primary benchmark from a 563-pathway exhaustive resampling experiment. Both contain 18 eligible references. The later 32/14 experiment uses a different membership definition. Historical benchmark tables and Figures 3, 5 and 6 now regenerate from saved aggregates. Final benchmark comparisons require the intended scoring universe and compatible score definitions.

The complete corrected Fisher ranking has been recovered for KF-CHD. KF-NBL requires a corrected export with a valid query and background. Full-cohort resampling summaries already support Fisher precision and average precision for both cohorts.

The extended-context figure remains identified in the review record as requiring reconciliation. Its canonical Figure 11 node table has been located on HPC. A narrow aggregate helper verifies its score reference and class counts alongside both cohort score-table hashes. The next HPC command is in the inventory assessment. This branch is a review draft.

## Analysis code

The preserved implementation and completed runs are in [TaylorResearchLab/bifo-graph](https://github.com/TaylorResearchLab/bifo-graph). This repository contains manuscript reporting and verification code.
