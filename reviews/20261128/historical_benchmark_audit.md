# Historical curated benchmark recovery

The historical benchmark files are recovered. They contain separate primary and resampling experiments. The primary three-arm experiment scored 550 pathways with 18 eligible references. The later archived exhaustive resampling experiment used 563 entries with the same 18 references. The May 6 replacement uses 32 pathways with 14 references. These are distinct scoring definitions.

This audit verifies saved arithmetic and reconstructs membership counts from archived inputs. Scientific use of a final benchmark still requires a matched comparison under the selected corrected configuration. The historical files establish where the manuscript values came from. They do not establish that every earlier implementation choice remains valid after subsequent fixes.

## Sources and reproducible check

The principal historical source is analysis commit [`cbb86aa0ca84a805052301d3039423229f2840b6`](https://github.com/TaylorResearchLab/bifo-graph/tree/cbb86aa0ca84a805052301d3039423229f2840b6/results/chd_benchmark). The earlier resampling comparison is pinned to [`b5bb2f8a8eabe9e4c7c6a22175785e5b94d02000`](https://github.com/TaylorResearchLab/bifo-graph/tree/b5bb2f8a8eabe9e4c7c6a22175785e5b94d02000/results/chd_benchmark). The replacement is compared at frozen commit [`0d18047c67d764cde82f47e738f63838eb014f68`](https://github.com/TaylorResearchLab/bifo-graph/tree/0d18047c67d764cde82f47e738f63838eb014f68/results/chd_benchmark).

Run from the manuscript repository.

```sh
python scripts/verify_historical_benchmark.py
```

The script verifies all 16 aggregate file hashes. It reproduces the three historical arm metrics and the non-Fisher baseline summaries. It checks every distribution statistic and count in both 3,003-partition resampling exports. It verifies all 15-choose-10 combinations without exposing seed or heldout identity strings. Finally it reproduces the 550, 563 and 32 membership definitions from aggregate counts. Results are written to `historical_benchmark_audit.json` beside this report.

The aggregate evidence is stored in `data/recovered_20261128/benchmark/`. Its manifest records 40 original file hashes, pinned URLs and every transformation. Raw graph inputs, node vectors and seed identities remain outside this manuscript repository.

## Recovered primary experiment

| Arm | Scored / reference | P@10 | Enrichment@10 | Conditioned degree_norm mean rank | Raw direct mean rank | Recorded rank difference | Permutations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Full | 550 / 18 | 0.70 | 21.388889 | 86.555556 | 212.000000 | 125.444444 | 1,000 |
| Raw-input ablation | 550 / 18 | 0.60 | 18.333333 | 86.277778 | 99.777778 | 13.500000 | 0 |
| Mechanistic | 550 / 18 | Tied zero scores | Unevaluable | Unevaluable | 212.000000 | Unevaluable | 0 |

All three pathway CSVs have exactly 550 distinct identifiers and 18 reference flags. Their direct scores agree exactly with the saved PPR vectors at the archived node index. The vectors each contain 34,523 entries with unit probability mass and no negative scores. The node index has 34,523 unique consecutive indices. The ablation retains 1,106 Pathway Contribution edges. Its full counterpart retains 43,698. All 550 mechanistic direct and normalized scores are zero. The mechanistic ranking statistics in the original JSON reflect stable ordering of ties.

The source table's 21.4 enrichment and +125.4 rank difference belong to this 550-pathway experiment. Using 563 as the denominator would instead give 21.894444 for P@10 = 0.70.

### Meaning of the rank difference

The archived `evaluate_pathway_recovery` sorts the conditioned arm by `degree_norm` and the raw arm by `direct_raw`. The resampling worker uses the same comparison. Thus the rank difference compares conditioned PPR divided by the square root of membership count with unnormalized raw PPR. It combines conditioning and degree normalization. In addition, the full and ablation experiments have different raw reference operators. Their differences of +125.4 and +13.5 therefore cannot isolate one causal contribution from the added membership export.

The public aggregate tables include `source_order` to reproduce stable sorting of exact ties. This is required for the ablation raw mean rank of 99.777778. Re-sorting the already ranked score CSV without recovering source order changes a tied pair and gives 99.833333.

## Why the resampling experiment has 563 entries

The archived merged input contains 94,790 raw edges and 79,562 added membership edges. The resampling membership builder selects the documented membership predicates and applies the size range 8 to 300. That procedure produces exactly 563 entries. The primary scoring code additionally requires the appropriate pathway and HGNC source vocabularies and excludes name substrings `_Q2` through `_Q6` and `MIR`. It produces exactly the 550 primary identifiers and every stored member count. Its scored membership universe contains 4,217 unique genes.

The resampling script contains an optional `--bifo-scores` restriction. Its effect is absent from the recovered 563 export. The executed command is not retained in a reliable historical run log. The code and recovered output establish the effective broader definition. The old REPRODUCE resampling command also names CLI options absent from the archived parser and is insufficient to establish execution provenance on its own.

The 13 additional entries are recorded below. Eight are concepts outside the primary pathway source vocabularies. Five match the broad `MIR` substring filter. That filter also excludes names containing `SMIRNOV` and `MIRO`.

| Identifier | Name | Source vocabulary | Members | Primary exclusion |
| --- | --- | --- | --- | --- |
| C0020291 | Hydrolysis | NCI | 149 | source vocabulary |
| C0872079 | Protein-Protein Interaction | LCH_NW | 125 | source vocabulary |
| C1510699 | ATP Hydrolysis | NCI | 26 | source vocabulary |
| C1511632 | Cytoskeletal Modeling | NCI | 48 | source vocabulary |
| C1514762 | Receptor Signaling | NCI | 259 | source vocabulary |
| C1516355 | Cell Movement Process | NCI | 56 | source vocabulary |
| C1519726 | Tyrosine Phosphorylation | NCI | 34 | source vocabulary |
| C3537076 | Cytoskeletal Process | MTH | 57 | source vocabulary |
| MSIGDB:M2372 | IKEDA_MIR1_TARGETS_UP | MSIGDB | 11 | MIR name substring |
| MSIGDB:M2588 | SMIRNOV_RESPONSE_TO_IR_6HR_UP | MSIGDB | 50 | MIR name substring |
| MSIGDB:M39390 | WP_ROLE_OF_OSX_AND_MIRNAS_IN_TOOTH_DEVELOPMENT | MSIGDB | 9 | MIR name substring |
| MSIGDB:M39405 | WP_GENES_TARGETED_BY_MIRNAS_IN_ADIPOCYTES | MSIGDB | 10 | MIR name substring |
| MSIGDB:M41838 | REACTOME_SIGNALING_BY_RHO_GTPASES_MIRO_GTPASES_AND_RHOBTB3 | MSIGDB | 162 | MIR name substring |

The 567-row `membership_universe.csv` contains the union of the historical 563 entries and the later 32 pathways. Four later pathways fall outside the historical 550 primary universe. Per-entry member counts reproduce both filters without running propagation.

## Two resampling versions and the mixed Fisher row

| Quantity | Later archive cbb86aa | Earlier archive b5bb2f8 |
| --- | --- | --- |
| Pathways / references | 563 / 18 | 550 / 18 |
| Completed partitions | 3,003 | 3,003 |
| Mean BIFO P@10 | 0.430236 | 0.445155 |
| Mean BIFO AP | 0.307653 | 0.304665 |
| Mean Fisher AP | 0.349240 | 0.351419 |
| Original split BIFO AP | 0.408756 | 0.408377 |
| Original split Fisher AP | 0.426412 | 0.431014 |
| Original split rank difference | 128.944444 | 99.222222 |
| Partitions with BIFO AP above Fisher AP | 722 | 687 |

The manuscript BIFO distributions match cbb86aa. Every saved summary statistic recomputes from its 3,003 CSV rows. Positive rank differences occur in all 3,003 partitions. P@10 is at least 0.30 in 2,835 partitions and at least 0.50 in 1,314. The original split's AP is at the inclusive 97.536th percentile. Its rank difference is at the 73.760th percentile. These support rounded references to the 98th and 74th percentiles.

The manuscript Fisher mean of 0.351 and original split AP of 0.431 come from b5bb2f8. They were combined with BIFO statistics from the later 563-entry export. The matching cbb86aa Fisher row is mean 0.349240, SD 0.061956, minimum 0.170001, lower quartile 0.305740, median 0.347043, upper quartile 0.391916 and maximum 0.529083. Its original split Fisher AP is 0.426412.

### Standalone Fisher comparison

The standalone baseline implementation removes seed genes from the eligible gene universe. Its B1 query size is then calculated as the size of the seed intersection with that universe, while pathway overlaps can remain positive. Those quantities do not define a valid hypergeometric test. The earlier standalone Fisher rankings therefore cannot support claims that Fisher fails biologically or that BIFO improves on a valid matched Fisher comparison. The resampling worker uses a separate universe construction and retains eligible seeds. Its background comprises all C-prefixed concepts appearing as edge endpoints. The saved splitwise comparison is specific to that definition.

The aggregate evidence retains B0, B3, B3b and BIFO baseline ranks and metrics for historical reconciliation. B1 and B2 are excluded from those public comparison tables pending a common valid background and query definition.

## Interpreting the May 6 replacement

Transition commit [`0a50885aa46363124ee83ae45fc24c47f17a2a7e`](https://github.com/TaylorResearchLab/bifo-graph/commit/0a50885aa46363124ee83ae45fc24c47f17a2a7e) describes a replacement after deduplication and related fixes. It states that the old benchmark output was replaced by `/tmp/bench_threearm/` results. That record documents the intent of the replacement.

The benchmark change also altered the scoring definition. The later command scores memberships from the raw edge export alone with minimum size 3. Its benchmark configuration enables MSIGDB canonical and selected cardiac prefixes and disables GO. Applying those exact filters to the archived input reproduces all 32 later identifiers and every stored member count, with 14 unique member genes and 14 eligible reference pathways. The graph node export, raw edge export, added membership export and reference list retain their original Git blob hashes across versions.

The full conditioned vector, full raw vector, mechanistic conditioned vector and mechanistic raw vector are byte-identical across the historical and later trees. The two ablation vectors changed. Therefore the replacement's general statement about bug fixes does not establish that the 550-to-32 denominator change was a numerical correction of the same experiment. The membership input, size threshold and collection filters changed as well.

| Saved vector | Git blob SHA in both historical and later trees |
| --- | --- |
| full_conditioned | `59cc0bee56349ac49902df74b659ee2ced7d30f7` |
| full_raw | `42992630288c03df878d9e671730bab7153e3664` |
| mechanistic_conditioned | `98b805a25a02ec7be5979f9cbc51e4a516f31544` |
| mechanistic_raw | `42992630288c03df878d9e671730bab7153e3664` |

## HPC inventory interpretation

The uploaded inventory inspected all discovered benchmark pathway metric JSON files. Their hashes match the later 32/14 experiment already archived in Git. The discovered 550 counts belong to the separate C4 controls. Their reference counts are 11 for Notch and 10 for MAPK. Score CSVs and several raw inputs in that inventory were metadata-only after the total content read budget was exhausted. A matching size does not establish identical contents.

Historical Git recovery supplies the primary arm scores, metric summaries, vectors, node index, kept edges, graph inputs, reference and resampling exports. Another HPC search is unnecessary to recover those historical files. The remaining scientific decision concerns the selected common configuration and matched comparisons after fixes. The current 32/14 experiment should be preserved as a distinct result until that choice is explicit.

## Selected exact source hashes

All originals in this table were recovered as exact Git objects. The complete list and all derived-file hashes are in the aggregate manifest.

| Commit | File | Git blob SHA | SHA-256 |
| --- | --- | --- | --- |
| cbb86aa | `results/chd_benchmark/pathway_scores_full.csv` | `bd8f9e6d8252ae8440a3f351ee407131db4dee01` | `97d66b5ef60b31ab5f50097e4f67877dad1521bc13ee38d2db4ca829d9a9de87` |
| cbb86aa | `results/chd_benchmark/pathway_scores_ablation.csv` | `3a857ffb9eafa23129be21a3266656956d824515` | `4a3899068184b7e2e2f864ca527fa3da90398afc62c24609ae09afbf4638ca81` |
| cbb86aa | `results/chd_benchmark/pathway_scores_mech.csv` | `0c3f9fd9d40fdfeba530d0e87be2dc200e4273b9` | `1cb5bc05de14dc06fac04782a005795b1282a6aa69317debe55bcb9eadd3e176` |
| cbb86aa | `results/chd_benchmark/resampling_results.csv` | `0cab9f63452808438c55e2d33a780c3b159701f8` | `eca3224824fdc3b101494452ef8120c792a75c5eae9e9a7e17d95d4cf90b9435` |
| cbb86aa | `results/chd_benchmark/resampling_summary.json` | `7ecd5d40a9b7e4bd4d5799aa39d80de3b06d5d72` | `fb228ee663da69bc4c75f7e00891a9fd14c78b460bd81bee6d778797b0575591` |
| b5bb2f8 | `results/chd_benchmark/resampling_results.csv` | `8a01137c5f85c4530cb013058bec61c9003952a0` | `0c7afaa4dbb9d8a3cac881ca920a4f7711003763ead5d6614de3ccce8bd21689` |
| b5bb2f8 | `results/chd_benchmark/resampling_summary.json` | `beca582d418e2d7369b435543566d710d7e049c4` | `4613370998386d82b388a28f973b582f9c538b2a9d6653a0efe021cf732594c5` |
| cbb86aa | `data/benchmark/chd_curated_nodes.csv` | `2d9d44675649d7b2013e39d2e31fc5f32ca3aa35` | `d98dbf00a0793445f8a9570ce2d3e1cadd8006b04c868f767f805f1a11b39dd1` |
| cbb86aa | `data/benchmark/chd_curated_edges_raw.csv.zip` | `345846828dd4642c53ada88b6a6b596df678b0f2` | `69bc0cfab64763f9bc6ca47b73db4f3c4c7e5646fd12cca36efe40b144ce818c` |
| cbb86aa | `data/benchmark/chd_curated_pathway_membership_edges.csv.zip` | `9ac6336f37a69ff4049146e0b987907c33db71d8` | `c728a817c8a288e7075ff78c4cc1c8889fc8f19db7884b1f029142c15dd88913` |
| 0d18047 | `config/pipeline_config.benchmark.yaml` | `ad151ffc5f0ed3edeed58e9b5b18a8222fa23018` | `a056c7b3477d4d96d9379657c89254511abb649d71fd5a9082a91de7fc04c867` |
