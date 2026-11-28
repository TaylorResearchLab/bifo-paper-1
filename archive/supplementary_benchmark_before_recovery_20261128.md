# Historical benchmark supplement before source recovery

Preserved from the manuscript review branch on 28 November 2026. These tables mix source versions and include the earlier invalid standalone Fisher results. Reconciled tables are regenerated from the recovered historical exports.

### ST1: Top-10 ranked pathways per propagation arm, curated CHD benchmark

*Source reconciliation for ST1-ST2. These tables retain the prior manuscript benchmark with 563 pathways and an 18-pathway CHD reference. The frozen analysis files inspected for this revision describe a different benchmark with 32 pathways and 14 reference pathways. Matching source outputs for the 563-pathway experiment remain to be identified.*

Three-arm comparison: BIFO-PPR full-arm (57,005 propagating edges), raw-input ablation (14,413 propagating edges including 1,106 Pathway Contribution edges), and mechanistic-only (9,710 edges). Pathway universe: 563 pathways (8-300 members). CHD reference pathways marked with ✓ in the Ref. column. Score = degree_norm (direct PPR score at pathway node / √member count). Note: the curated benchmark universe includes all MSigDB collections (HALLMARK_, REACTOME_, WP_, KEGG_, PID_, BIOCARTA_, and CGP author-named sets); the CGP exclusion filter applies only to KF cohort analyses (ST3-ST4).

**BIFO-PPR full-arm**

| Rank | Pathway name | SAB | Score (degree_norm) | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | BRUNEAU_SEPTATION_VENTRICULAR | MSIGDB | 2.233e-04 | 8 | ✓ |
| 2 | WP_HEART_DEVELOPMENT | MSIGDB | 2.142e-04 | 37 | ✓ |
| 3 | REACTOME_YAP1_AND_WWTR1_TAZ_STIMULATED_GENE_EXPRESSION | MSIGDB | 1.845e-04 | 8 | — |
| 4 | WP_CARDIAC_PROGENITOR_DIFFERENTIATION | MSIGDB | 1.630e-04 | 32 | ✓ |
| 5 | BIOCARTA_NFAT_PATHWAY | MSIGDB | 1.589e-04 | 27 | ✓ |
| 6 | WP_22Q112_COPY_NUMBER_VARIATION_SYNDROME | MSIGDB | 1.093e-04 | 35 | ✓ |
| 7 | REACTOME_MUSCLE_CONTRACTION | MSIGDB | 1.005e-04 | 85 | ✓ |
| 8 | Cardiac Muscle Contraction | GO | 9.440e-05 | 12 | — |
| 9 | REACTOME_CARDIAC_CONDUCTION | MSIGDB | 9.104e-05 | 39 | ✓ |
| 10 | MEISSNER_BRAIN_HCP_WITH_H3K27ME3 | MSIGDB | 8.695e-05 | 145 | — |

**Raw-input ablation (1,106 Pathway Contribution edges retained)**

| Rank | Pathway name | SAB | Score (degree_norm) | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | BRUNEAU_SEPTATION_VENTRICULAR | MSIGDB | 1.523e-04 | 8 | ✓ |
| 2 | WP_HEART_DEVELOPMENT | MSIGDB | 1.259e-04 | 37 | ✓ |
| 3 | REACTOME_YAP1_AND_WWTR1_TAZ_STIMULATED_GENE_EXPRESSION | MSIGDB | 1.121e-04 | 8 | — |
| 4 | WP_CARDIAC_PROGENITOR_DIFFERENTIATION | MSIGDB | 9.378e-05 | 32 | ✓ |
| 5 | BIOCARTA_NFAT_PATHWAY | MSIGDB | 9.293e-05 | 27 | ✓ |
| 6 | WP_22Q112_COPY_NUMBER_VARIATION_SYNDROME | MSIGDB | 6.837e-05 | 35 | ✓ |
| 7 | REACTOME_MUSCLE_CONTRACTION | MSIGDB | 5.456e-05 | 85 | ✓ |
| 8 | Cardiac Muscle Contraction | GO | 5.370e-05 | 12 | — |
| 9 | RIZ_ERYTHROID_DIFFERENTIATION_HBZ | MSIGDB | 5.171e-05 | 12 | — |
| 10 | RIZ_ERYTHROID_DIFFERENTIATION_HEMGN | MSIGDB | 5.171e-05 | 12 | — |

**Mechanistic-only**

*All 563 pathway scores are exactly zero under mechanistic-only propagation. Pathway nodes are structurally unreachable from seed genes through mechanistic edges alone; gene-to-pathway connectivity requires Pathway Contribution bridge edges. P@10 = 0.00, Enrichment@10 = 0×.*

### ST2: Baseline enrichment method comparison, curated CHD benchmark

Top-20 ranked pathways under each enrichment method, evaluated on the identical 563-pathway universe (all MSigDB collections including CGP; CGP exclusion applies to KF analyses only). CHD reference pathways marked with ✓. Score/stat column: degree_norm for B0 and B4; hypergeometric stat for B1/B2; enrichment score for B3/B3b.

**B0: Degree-weighted seed overlap**

| Rank | Pathway name | SAB | Score / stat | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | BRUNEAU_SEPTATION_VENTRICULAR | MSIGDB | 1150.8163 | 8 | ✓ |
| 2 | WP_HEART_DEVELOPMENT | MSIGDB | 1111.5016 | 37 | ✓ |
| 3 | PID_HES_HEY_PATHWAY | MSIGDB | 1032.5000 | 16 | — |
| 4 | WANG_THOC1_TARGETS_DN | MSIGDB | 904.8355 | 11 | — |
| 5 | REACTOME_PRE_NOTCH_PROCESSING_IN_GOLGI | MSIGDB | 879.3333 | 9 | — |
| 6 | REACTOME_YAP1_AND_WWTR1_TAZ_STIMULATED_GENE_EXPRESSION | MSIGDB | 856.3063 | 8 | — |
| 7 | REACTOME_NOTCH4_INTRACELLULAR_DOMAIN_REGULATES_TRANSCRIPTION | MSIGDB | 834.2088 | 10 | — |
| 8 | WP_CARDIAC_PROGENITOR_DIFFERENTIATION | MSIGDB | 806.6321 | 32 | ✓ |
| 9 | FUKUSHIMA_TNFSF11_TARGETS | MSIGDB | 761.5250 | 12 | — |
| 10 | HALLMARK_NOTCH_SIGNALING | MSIGDB | 761.5250 | 12 | ✓ |
| 11 | WP_CANONICAL_AND_NONCANONICAL_NOTCH_SIGNALING | MSIGDB | 681.1287 | 15 | ✓ |
| 12 | WP_NOTCH_SIGNALING | MSIGDB | 659.5000 | 16 | ✓ |
| 13 | WP_ENDODERM_DIFFERENTIATION | MSIGDB | 653.0103 | 40 | — |
| 14 | PID_NOTCH_PATHWAY | MSIGDB | 621.7826 | 18 | ✓ |
| 15 | REACTOME_PRE_NOTCH_EXPRESSION_AND_PROCESSING | MSIGDB | 621.7826 | 18 | — |
| 16 | REACTOME_ACTIVATED_NOTCH1_TRANSMITS_SIGNAL_TO_THE_NUCLEUS | MSIGDB | 615.8900 | 8 | — |
| 17 | WP_NOTCH1_REGULATION_OF_HUMAN_ENDOTHELIAL_CELL_CALCIFICATION | MSIGDB | 615.8900 | 8 | — |
| 18 | LUND_SILENCED_BY_METHYLATION | MSIGDB | 615.8900 | 8 | — |
| 19 | REACTOME_NOTCH1_INTRACELLULAR_DOMAIN_REGULATES_TRANSCRIPTION | MSIGDB | 615.8900 | 8 | ✓ |
| 20 | WP_PTF1A_RELATED_REGULATORY_PATHWAY | MSIGDB | 615.8900 | 8 | — |

**B1: Seed-only Fisher (hypergeometric)**

| Rank | Pathway name | SAB | Score / stat | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | LINDGREN_BLADDER_CANCER_CLUSTER_3_DN | MSIGDB | 0.000e+00 | 53 | — |
| 2 | PEREZ_TP63_TARGETS | MSIGDB | 0.000e+00 | 104 | — |
| 3 | PHONG_TNF_RESPONSE_VIA_P38_COMPLETE | MSIGDB | 0.000e+00 | 50 | — |
| 4 | LU_TUMOR_ANGIOGENESIS_UP | MSIGDB | 0.000e+00 | 9 | — |
| 5 | PID_NOTCH_PATHWAY | MSIGDB | 0.000e+00 | 16 | ✓ |
| 6 | REACTOME_ACTIVATED_NOTCH1_TRANSMITS_SIGNAL_TO_THE_NUCLEUS | MSIGDB | 0.000e+00 | 7 | — |
| 7 | REACTOME_RNA_POLYMERASE_II_TRANSCRIPTION | MSIGDB | 0.000e+00 | 227 | — |
| 8 | FUKUSHIMA_TNFSF11_TARGETS | MSIGDB | 0.000e+00 | 10 | — |
| 9 | REACTOME_SIGNALING_BY_NOTCH | MSIGDB | 0.000e+00 | 42 | ✓ |
| 10 | REACTOME_SIGNALING_BY_NOTCH1 | MSIGDB | 0.000e+00 | 13 | ✓ |
| 11 | REACTOME_SIGNALING_BY_NOTCH1_PEST_DOMAIN_MUTANTS_IN_CANCER | MSIGDB | 0.000e+00 | 11 | — |
| 12 | REACTOME_SIGNALING_BY_NOTCH2 | MSIGDB | 0.000e+00 | 10 | ✓ |
| 13 | REACTOME_SIGNALING_BY_NOTCH3 | MSIGDB | 0.000e+00 | 17 | — |
| 14 | REACTOME_SIGNALING_BY_NOTCH4 | MSIGDB | 0.000e+00 | 19 | — |
| 15 | ZHOU_INFLAMMATORY_RESPONSE_FIMA_UP | MSIGDB | 0.000e+00 | 173 | — |
| 16 | REACTOME_DISEASES_OF_SIGNAL_TRANSDUCTION_BY_GROWTH_FACTOR_RECEPTORS_AND_SECOND_MESSENGERS | MSIGDB | 0.000e+00 | 103 | — |
| 17 | ZWANG_CLASS_3_TRANSIENTLY_INDUCED_BY_EGF | MSIGDB | 0.000e+00 | 75 | — |
| 18 | REACTOME_TRANSCRIPTIONAL_REGULATION_BY_RUNX3 | MSIGDB | 0.000e+00 | 21 | — |
| 19 | GOZGIT_ESR1_TARGETS_DN | MSIGDB | 0.000e+00 | 238 | — |
| 20 | VART_KSHV_INFECTION_ANGIOGENIC_MARKERS_UP | MSIGDB | 0.000e+00 | 73 | — |

**B2: 1-hop neighborhood Fisher**

| Rank | Pathway name | SAB | Score / stat | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | SHEPARD_CRASH_AND_BURN_MUTANT_DN | MSIGDB | 3.468e-04 | 68 | — |
| 2 | MEISSNER_BRAIN_HCP_WITH_H3K27ME3 | MSIGDB | 3.810e-04 | 140 | — |
| 3 | HOLLERN_SQUAMOUS_BREAST_TUMOR | MSIGDB | 5.597e-04 | 91 | — |
| 4 | GRAESSMANN_APOPTOSIS_BY_DOXORUBICIN_UP | MSIGDB | 0.0018 | 276 | — |
| 5 | PURBEY_TARGETS_OF_CTBP1_NOT_SATB1_DN | MSIGDB | 0.0019 | 114 | — |
| 6 | SMID_BREAST_CANCER_LUMINAL_B_DN | MSIGDB | 0.0021 | 247 | — |
| 7 | LEE_BMP2_TARGETS_UP | MSIGDB | 0.0024 | 254 | — |
| 8 | VECCHI_GASTRIC_CANCER_ADVANCED_VS_EARLY_DN | MSIGDB | 0.0035 | 64 | — |
| 9 | ACEVEDO_METHYLATED_IN_LIVER_CANCER_DN | MSIGDB | 0.0036 | 292 | — |
| 10 | HUPER_BREAST_BASAL_VS_LUMINAL_UP | MSIGDB | 0.0039 | 36 | — |
| 11 | OISHI_CHOLANGIOMA_STEM_CELL_LIKE_DN | MSIGDB | 0.0044 | 116 | — |
| 12 | SHEPARD_BMYB_TARGETS | MSIGDB | 0.0053 | 34 | — |
| 13 | VERHAAK_AML_WITH_NPM1_MUTATED_UP | MSIGDB | 0.0058 | 60 | — |
| 14 | BLANCO_MELO_BRONCHIAL_EPITHELIAL_CELLS_INFLUENZA_A_DEL_NS1_INFECTION_UP | MSIGDB | 0.0096 | 208 | — |
| 15 | RIGGI_EWING_SARCOMA_PROGENITOR_UP | MSIGDB | 0.0107 | 135 | — |
| 16 | Intercellular Communication Process | GO | 0.0110 | 153 | — |
| 17 | Developmental process | GO | 0.0122 | 54 | — |
| 18 | SHEPARD_BMYB_MORPHOLINO_DN | MSIGDB | 0.0159 | 73 | — |
| 19 | PEDERSEN_METASTASIS_BY_ERBB2_ISOFORM_7 | MSIGDB | 0.0205 | 127 | — |
| 20 | BOCHKIS_FOXA2_TARGETS | MSIGDB | 0.0221 | 117 | — |

**B3: Raw PPR preranked GSEA**

| Rank | Pathway name | SAB | Score / stat | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | BRUNEAU_SEPTATION_VENTRICULAR | MSIGDB | 0.9680 | — | ✓ |
| 2 | WANG_NFKB_TARGETS | MSIGDB | 0.9653 | — | — |
| 3 | LEE_CALORIE_RESTRICTION_MUSCLE_UP | MSIGDB | 0.9646 | — | — |
| 4 | LIN_TUMOR_ESCAPE_FROM_IMMUNE_ATTACK | MSIGDB | 0.9543 | — | — |
| 5 | Hematopoiesis | GO | 0.9541 | — | — |
| 6 | SASAKI_TARGETS_OF_TP73_AND_TP63 | MSIGDB | 0.9506 | — | — |
| 7 | SHETH_LIVER_CANCER_VS_TXNIP_LOSS_PAM5 | MSIGDB | 0.9465 | — | — |
| 8 | REACTOME_STAT5_ACTIVATION_DOWNSTREAM_OF_FLT3_ITD_MUTANTS | MSIGDB | 0.9385 | — | — |
| 9 | VALK_AML_CLUSTER_2 | MSIGDB | 0.9361 | — | — |
| 10 | WP_NEOVASCULARISATION_PROCESSES | MSIGDB | 0.9354 | — | — |
| 11 | WP_CANCER_IMMUNOTHERAPY_BY_PD1_BLOCKADE | MSIGDB | 0.9319 | — | — |
| 12 | REACTOME_ACTIVATED_NOTCH1_TRANSMITS_SIGNAL_TO_THE_NUCLEUS | MSIGDB | 0.9317 | — | — |
| 13 | REACTOME_PD_1_SIGNALING | MSIGDB | 0.9304 | — | — |
| 14 | WP_NOTCH1_REGULATION_OF_HUMAN_ENDOTHELIAL_CELL_CALCIFICATION | MSIGDB | 0.9300 | — | — |
| 15 | REACTOME_INTERLEUKIN_20_FAMILY_SIGNALING | MSIGDB | 0.9273 | — | — |
| 16 | REACTOME_REGULATION_OF_IFNG_SIGNALING | MSIGDB | 0.9253 | — | — |
| 17 | MA_MYELOID_DIFFERENTIATION_UP | MSIGDB | 0.9238 | — | — |
| 18 | SWEET_KRAS_ONCOGENIC_SIGNATURE | MSIGDB | 0.9237 | — | — |
| 19 | PID_IL5_PATHWAY | MSIGDB | 0.9224 | — | — |
| 20 | REACTOME_NOTCH3_ACTIVATION_AND_TRANSMISSION_OF_SIGNAL_TO_THE_NUCLEUS | MSIGDB | 0.9212 | — | — |

**B3b: Conditioned PPR preranked GSEA**

| Rank | Pathway name | SAB | Score / stat | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | HALLMARK_WNT_BETA_CATENIN_SIGNALING | MSIGDB | 0.9737 | — | — |
| 2 | REACTOME_PD_1_SIGNALING | MSIGDB | 0.9705 | — | — |
| 3 | SASAKI_TARGETS_OF_TP73_AND_TP63 | MSIGDB | 0.9662 | — | — |
| 4 | REACTOME_NOTCH4_INTRACELLULAR_DOMAIN_REGULATES_TRANSCRIPTION | MSIGDB | 0.9660 | — | — |
| 5 | BRUNEAU_SEPTATION_VENTRICULAR | MSIGDB | 0.9628 | — | ✓ |
| 6 | VALK_AML_CLUSTER_2 | MSIGDB | 0.9601 | — | — |
| 7 | FONTAINE_FOLLICULAR_THYROID_ADENOMA_UP | MSIGDB | 0.9595 | — | — |
| 8 | WP_NEOVASCULARISATION_PROCESSES | MSIGDB | 0.9582 | — | — |
| 9 | Hematopoiesis | GO | 0.9572 | — | — |
| 10 | MA_MYELOID_DIFFERENTIATION_UP | MSIGDB | 0.9549 | — | — |
| 11 | REACTOME_INTERLEUKIN_20_FAMILY_SIGNALING | MSIGDB | 0.9540 | — | — |
| 12 | REACTOME_REGULATION_OF_IFNA_SIGNALING | MSIGDB | 0.9520 | — | — |
| 13 | LIN_TUMOR_ESCAPE_FROM_IMMUNE_ATTACK | MSIGDB | 0.9498 | — | — |
| 14 | FUKUSHIMA_TNFSF11_TARGETS | MSIGDB | 0.9492 | — | — |
| 15 | GUO_HEX_TARGETS_DN | MSIGDB | 0.9490 | — | — |
| 16 | WANG_CLIM2_TARGETS_DN | MSIGDB | 0.9470 | — | — |
| 17 | WP_CANCER_IMMUNOTHERAPY_BY_PD1_BLOCKADE | MSIGDB | 0.9468 | — | — |
| 18 | Protein dephosphorylation | GO | 0.9467 | — | — |
| 19 | PETROVA_PROX1_TARGETS_UP | MSIGDB | 0.9457 | — | — |
| 20 | REACTOME_REGULATION_OF_IFNG_SIGNALING | MSIGDB | 0.9456 | — | — |

**B4: BIFO-PPR full-arm (degree_norm)**

| Rank | Pathway name | SAB | Score / stat | Members | Ref. |
| --- | --- | --- | --- | --- | --- |
| 1 | BRUNEAU_SEPTATION_VENTRICULAR | MSIGDB | 2.230e-04 | — | ✓ |
| 2 | WP_HEART_DEVELOPMENT | MSIGDB | 2.140e-04 | — | ✓ |
| 3 | REACTOME_YAP1_AND_WWTR1_TAZ_STIMULATED_GENE_EXPRESSION | MSIGDB | 1.840e-04 | — | — |
| 4 | WP_CARDIAC_PROGENITOR_DIFFERENTIATION | MSIGDB | 1.630e-04 | — | ✓ |
| 5 | BIOCARTA_NFAT_PATHWAY | MSIGDB | 1.590e-04 | — | ✓ |
| 6 | WP_22Q112_COPY_NUMBER_VARIATION_SYNDROME | MSIGDB | 1.090e-04 | — | ✓ |
| 7 | REACTOME_MUSCLE_CONTRACTION | MSIGDB | 1.000e-04 | — | ✓ |
| 8 | Cardiac Muscle Contraction | GO | 9.400e-05 | — | — |
| 9 | REACTOME_CARDIAC_CONDUCTION | MSIGDB | 9.100e-05 | — | ✓ |
| 10 | MEISSNER_BRAIN_HCP_WITH_H3K27ME3 | MSIGDB | 8.700e-05 | — | — |
| 11 | RIZ_ERYTHROID_DIFFERENTIATION_HBZ | MSIGDB | 8.300e-05 | — | — |
| 12 | RIZ_ERYTHROID_DIFFERENTIATION_HEMGN | MSIGDB | 8.200e-05 | — | — |
| 13 | LEE_AGING_CEREBELLUM_DN | MSIGDB | 8.100e-05 | — | — |
| 14 | KAAB_FAILED_HEART_VENTRICLE_DN | MSIGDB | 7.900e-05 | — | — |
| 15 | DNA Binding | GO | 7.700e-05 | — | — |
| 16 | CHEN_LVAD_SUPPORT_OF_FAILING_HEART_DN | MSIGDB | 7.600e-05 | — | — |
| 17 | Myogenesis | GO | 7.400e-05 | — | — |
| 18 | Transcriptional Regulation | GO | 7.400e-05 | — | — |
| 19 | INGRAM_SHH_TARGETS_UP | MSIGDB | 7.100e-05 | — | — |
| 20 | WP_MESODERMAL_COMMITMENT_PATHWAY | MSIGDB | 6.900e-05 | — | — |

