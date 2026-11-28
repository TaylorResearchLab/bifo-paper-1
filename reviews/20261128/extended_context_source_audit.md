# Figure 11 source and standardization audit

This audit traces the archived plotting code and node-score exporter. The HPC inventory establishes that the canonical CHD node-score file exists. Its rows have not yet been inspected in this workspace. The aggregate export helper will test the count and numerical claims against that file on the HPC host.

## Source definitions

The archived plot is [`figures/fig11_multi_entity_strips.R`](https://github.com/TaylorResearchLab/bifo-graph/blob/e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c/figures/fig11_multi_entity_strips.R) at analysis commit `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c`.

The exporter is [`pipeline/score_pathways.py`](https://github.com/TaylorResearchLab/bifo-graph/blob/0d18047c67d764cde82f47e738f63838eb014f68/pipeline/score_pathways.py) at frozen commit `0d18047c67d764cde82f47e738f63838eb014f68`. The file fetched at `e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c` is byte-identical to the frozen exporter. Its `write_node_scores`, `_compute_global_gene_stats` and `_compute_z_global` functions define the saved column.

| Source | SHA-256 | Git blob SHA |
| --- | --- | --- |
| Figure 11 R script | `0defa6b79d778695fd2ca1f16a362414868843956cdc78505174960a8fbeee74` | `5b8dee04ecbf163586cc1cccfbf73e3dd8ff9945` |
| Node-score exporter | `78acd20003196220200d302e8786c19dd85d01d138775b2cb275d8faa583c9e6` | `8ec40f7ca2ecb6b24b986125cea43bf96cd874ae` |
| Frozen pipeline configuration | `a36c0ef6dee92e7afd933bdc726f772de61fa49815d2308f8a6ac85b4e3fc90c` | `5ba3a1da2253f0ebddbb680c0e8275dcaf911cbd` |

The plot defaults to `results/kf_chd/node_scores.tsv.gz`. This matches the file found in the HPC inventory at `/mnt/isilon/taylor_lab/data/projects/BIFO_2026/bifo-graph/results/kf_chd/node_scores.tsv.gz`, with compressed size 31,290,878 bytes. The nested `kf_chd_results/` directory contains another file with the same name and size. Equality of those compressed tables requires hashes.

## Saved z and plotted z

**The plot reads the saved `z_global_nonseed` column directly. It neither recomputes nor overwrites this column.**

The Python exporter constructs a reference from gene-SAB nodes with positive conditioned PPR that are absent from the seed set. The frozen `config/pipeline_config.yaml` declares `gene_sabs: [HGNC]`. Therefore the canonical reference is positive-score non-seed HGNC genes.

For that reference, the exporter computes the mean and population standard deviation using NumPy `mean()` and `std()` with the default `ddof=0`. It writes

\[
z_{\mathrm{global,nonseed}}(v)
=\frac{s_v-\mu_{\mathrm{HGNC,nonseed},\,s>0}}
{\sigma_{\mathrm{HGNC,nonseed},\,s>0}}.
\]

Here `s_v` is the conditioned PPR score of any graph node. The reference remains the same for genes, compounds, pathways and other entity classes. An empty reference produces NaN. A zero reference standard deviation produces 0.0. The table rounds PPR scores to `.8e` and z to `.4f`.

The helper independently reconstructs the reference mean and population SD from the rounded TSV scores. Its `independent_z_check_from_rounded_TSV` is a diagnostic comparison with the saved column. It is separate from the original plot procedure. It reports maximum and root mean squared differences and the count exceeding an absolute difference of 0.001. The original unrounded NumPy arrays remain on HPC.

Methods 16 now specifies the source-code definition of positive-score non-seed HGNC genes. The archived node-score file and the Figure 11 numerical claims remain pending verification with the aggregate output.

## The 322,158 count and the displayed points

The subtitle count is computed from every row with `is_seed == False` and `ppr_score_cond > 0`. It is calculated before entity-class filtering and before sampling HGNC rows. The manuscript's value of 322,158 refers to that denominator if the archived input reproduces it.

The actual plotting data undergo three further steps.

1. Require a present `z_global_nonseed` and a present positive conditioned PPR score.
2. Keep rows assigned to one of the five displayed families.
3. If the HGNC family exceeds 3,500 rows, retain its highest 200 saved z values and sample 3,000 remaining node IDs after R `set.seed(42)`.

Thus the subtitle denominator and the plotted point count are different quantities. The helper reports both the full positive-flow count and the class-filtered count. It also reports the expected point count after the documented HGNC rule. It leaves the exact R sample and jitter on HPC.

## Historical class rule

The displayed families are HGNC genes, MSigDB sets, GO terms, Compounds and Clinical concepts. HP, MONDO, OMIM, DOID, ORDO and all other unmatched SABs are omitted.

The compound mapping uses a name set built from the entire input table before row filtering. It collects names under CHEBI, PUBCHEM, DRUGBANK, SNOMEDCT_US, NCI, MSH and MEDGEN. It also adds names whose node ID begins with `CHEBI:`. It then removes an exact-case list of 21 terms before matching trimmed lowercase names.

The rule classifies every CHEBI, PUBCHEM or DRUGBANK row as a compound. It also classifies clinical-SAB and UNKNOWN rows as compounds when their name occurs in the collected set. Remaining clinical-SAB rows become Clinical concepts. Since clinical names enter the name set from those same vocabularies, most named clinical terms pass the compound rule. This classification therefore extends beyond a curated set of chemical entities.

The excluded terms are Ligand Binding, Receptor Signaling, Hydrolysis, Phosphorylation, Transcriptional Regulation, Signal Transduction, Transmembrane Transport, Ionophore activity, Binding, Activation, Inhibition, Regulation, Pathway, Cascade, Synthesis, Metabolism, Catalysis, Function, Process, Activity and Component.

The plot labels the five highest-z compound names after deduplication by trimmed lowercase name. Other families receive up to four labels each. Labels with z at or below zero are omitted. The helper reproduces the non-gene label selection and records the SAB and class rule for each retained label. The compound interpretation can then be reviewed against both the named entities and the source-vocabulary counts.

## Minimum evidence and helper output

The original plot requires six columns on HPC, `node_id`, `node_name`, `node_sab`, `ppr_score_cond`, `is_seed` and `z_global_nonseed`. It uses the full table to build the compound name set. It uses the filtered rows to select points and labels. The raw PPR column, rank columns and contributing-seed lists are unnecessary for this figure.

The helper exports a bounded JSON record with the following evidence.

- Counts before class filtering, after class filtering and under the original HGNC sampling rule.
- The reference count, reconstructed mean and population SD, and agreement with the exported z column.
- Per-family counts, nine quantiles and a 64-bin histogram of the saved z values before HGNC sampling.
- Source-vocabulary counts and counts for each branch of the historical class rule.
- At most 17 named non-gene records, comprising five compounds and four entries in each remaining non-gene family.
- Source-file hashes, the current analysis repository commit, selected numeric summary fields and selected command parameters.
- Exact SHA-256 comparisons of both canonical pathway score CSVs with the frozen exports.

The JSON supports aggregate review and a distribution redraw. Exact reproduction of the historical jittered strip plot requires its R sampling and row-level inputs on HPC. The helper omits HGNC gene names and identifiers, per-row seed flags, contributing-seed lists and the full node table. Provenance Markdown and YAML are hashed without copying their free text into the output.

Run from the manuscript checkout on HPC, with the output outside the analysis repository.

```sh
BIFO_ROOT=/mnt/isilon/taylor_lab/data/projects/BIFO_2026
BIFO_RECOVERY=$(mktemp -d "$BIFO_ROOT/recovery_evidence.XXXXXX")
python scripts/export_hpc_review_evidence.py \
  --bifo-graph "$BIFO_ROOT/bifo-graph" \
  --output "$BIFO_RECOVERY/bifo_hpc_review_evidence.json"
```

The helper requires Python 3.9 or later and uses only the standard library. It creates its output exclusively and preserves an earlier report at the same path. A synthetic check verified the gene-reference mean and population SD, compound name deduplication, the broad clinical-name classification, exclusion of private test sentinels and gene labels, detection of pathway hash mismatches, and rejection of malformed seed flags. The actual HPC node table has yet to be processed with this helper.
