# Recovered CHD sensitivity summaries

The archived summaries contain all 20 combinations of four MAF thresholds and five restart probabilities. Every stored WP_CILIOPATHIES rank is 1. The recorded null z values range from 8.30413095191949 to 13.89456738205789. The pathway universe varies with the MAF threshold.

## Source identity

The [CSV](https://github.com/TaylorResearchLab/bifo-graph/blob/e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c/figures/sensitivity/sweep_summary.csv) and [JSON](https://github.com/TaylorResearchLab/bifo-graph/blob/e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c/figures/sensitivity/sweep_summary.json) were recovered from analysis commit `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c`. Exact bytes are preserved in `data/recovered_20261128/sensitivity/`. The accompanying manifest records Git blob identities, SHA256 values and the selected HPC inventory observations.

| File | Git blob | SHA256 |
| --- | --- | --- |
| `sweep_summary.json` | `8ec39a51dc32d14c8c938fb0b7b724f2caa42fd6` | `60b702e0187bafad957036a12fd1827821cb8878968aada73ccdab05baa38444` |
| `sweep_summary.csv` | `26b56004a4cc3aad21a4381af80d994c8308bb21` | `e9491b7686a30e6776c6db17aafe9aa2341b03c2f0006b6a19dc78a81c6b5d4e` |

The uploaded HPC inventory was generated on 28 November 2026 at 14:20:10 UTC. Its SHA256 is `69450a269795542239d4397b5948ac9240a8541f670ae9ba81d362a8da161793`. It records the same JSON hash at `/mnt/isilon/taylor_lab/data/projects/BIFO_2026/bifo-graph/figures/sensitivity/sweep_summary.json`. The HPC CSV has the same 3,072-byte size as the archived CSV. Its content was skipped after the inventory reached its total content-read budget, so the HPC CSV comparison establishes file size only.

These sources belong to the analysis repository. The inventory also contains copies of manuscript aggregate manifests in `bifo-paper-1`. Those copies identify the previously prepared report inputs and provide no additional original run evidence.

## Verified aggregate values

Each row below includes five restart probabilities, 0.15, 0.30, 0.50, 0.70 and 0.85. Each setting contains 17 eligible reference pathways. The counts and values come from the recovered CSV and JSON and are independently checked by `scripts/verify_sensitivity_summary.py`.

| MAF tier | Maximum MAF | Scored pathways | Calibrated pathways | Minimum null z | Maximum null z | Range across restart probabilities |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | 0.00001 | 1,729 | 1,725 | 8.30413095191949 | 8.476885844375383 | 0.17275489245589348 |
| M2 | 0.0001 | 1,916 | 1,915 | 12.402609087807903 | 12.5433278756735 | 0.14071878786559644 |
| M3 | 0.001 | 1,988 | 1,987 | 13.175190748881317 | 13.30000916838452 | 0.12481841950320316 |
| M4 | 0.01 | 2,014 | 2,013 | 13.794065538733893 | 13.89456738205789 | 0.10050184332399681 |

The report should therefore use a null z range of 8.30 to 13.89 and a maximum within-tier range of approximately 0.173. The M3 pathway counts describe the canonical setting. Separate counts describe the other MAF tiers.

## Canonical comparison

The M3/A3 summary uses MAF 0.001 and restart probability 0.5. Its 1,988 scored pathways, 1,987 calibrated pathways, 17 references and mean reference rank of 416.88235294117646 agree with the frozen CHD metrics. Its WP_CILIOPATHIES rank of 1 agrees with a fresh ordering of the stored frozen degree-normalized scores.

The sensitivity summary records z = 13.238322243060727 and q = 0.0060206100602061. The full precision frozen pathway row records z = 13.238322243060729 and q = 0.0060206100602061005. These agree within an absolute tolerance of 1e-12. The frozen canonical metrics record 10,000 permutations.

## Reproduction and remaining evidence

Run the audit from the manuscript repository with Python 3.8 or later.

```sh
python3 scripts/verify_sensitivity_summary.py
```

The script uses the standard library. It checks exact source bytes, all 20 unique cells, the seven shared CSV/JSON matrices, per-tier pathway counts and ranges, and the canonical comparison. It writes `reviews/20261128/sensitivity_audit.json`. The recorded execution passed.

The audit establishes consistency of archived aggregate summaries. Per-cell pathway exports remain necessary for independent reranking and BH verification across the full grid. Seed counts, input hashes, configuration, run commands and permutation provenance remain part of source recovery. The inventory lists the two aggregate summaries and records no matching files under the expected sweep run directory. Its filename search reached no traversal limits. This inventory result describes the files that matched its search patterns.
