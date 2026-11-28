# BIFO-PPR manuscript

This repository contains the BIFO-PPR pathway-analysis manuscript and its reproducibility records. The BIFO ontology preprint is a separate publication.

The current review reconciles Kids First cohort results to completed 10,000-permutation analyses. The curated benchmark requires source reconciliation before submission.

## Current review

- [Recovery requirements](reviews/20261128/recovery_requirements.md)
- [Numerical audit](reviews/20261128/10k_numeric_audit.json)
- [Original source audit](reviews/20261128/source_audit.md)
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

Manifests record original paths, Git blob identifiers, SHA-256 hashes and aggregate transformations. Complete input identifiers remain in the original analysis workspace.

## Reproduce checks, tables and figures

```bash
python -m pip install -r requirements-reconciliation.txt
python scripts/verify_10k_results.py
python scripts/generate_supp_tables.py --update-supplement
python scripts/generate_verified_figures.py
```

The numerical audit and table generator use the Python standard library. Figure dependencies are pinned in `requirements-reconciliation.txt`. The scripts verify input hashes and reuse completed outputs. They run no propagation, subsampling or permutations.

To compare every aggregate value with the original pinned exports, run `python scripts/verify_10k_results.py --source-root /path/to/verified/bifo-graph`.

These commands reproduce reporting from saved outputs. Reproducing the original computation also requires the inputs and software versions listed in the recovery requirements.

## Build the manuscript

See [build instructions](build/README.md) for the Manubot environment and local PDF renderer. Cached references in `content/manual-references.json` preserve the bibliographic metadata used in this review. Regenerate tables and figures before building. The `gh-pages` branch contains generated output and is updated through the build workflow.

## Remaining source reconciliation

The manuscript describes a curated benchmark with 563 pathways and 18 references. Archived metric versions contain 550/18 or 32/14. The intended experiment must be identified before finalizing its numerical comparisons.

The complete corrected Fisher ranking has been recovered for KF-CHD. KF-NBL requires a corrected export with a valid query and background. Full-cohort resampling summaries already support Fisher precision and average precision for both cohorts.

Historical curated figures and the extended-context figure remain identified in the review record as requiring reconciliation. This branch is a review draft.

## Analysis code

The preserved implementation and completed runs are in [TaylorResearchLab/bifo-graph](https://github.com/TaylorResearchLab/bifo-graph). This repository contains manuscript reporting and verification code.
