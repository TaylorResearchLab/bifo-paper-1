# Population background and the next BIFO-PPR experiment

Assessment date 28 November 2026.

## Recommendation

Retain the recovered data and the BIFO framework. Evaluate its disease relevance through a matched population comparison that preserves quantitative genetic evidence. The primary questions are whether cases differ in the amount of qualifying variation and whether that variation occurs in different genes within the same pathway. BIFO should then be evaluated for improvement over direct genetic measurements under the same statistical design.

The recovered 10,000-permutation pathway results remain reproducible historical measurements. The later population experiments change their biological interpretation. Cilia membership enrichment also occurs in the population reference. A graph readout must therefore distinguish disease-associated variation from the variation and annotations shared across populations.

This document records retrieved evidence, implementation findings and a proposed experiment. The proposed population contrast has not been executed. The archived analysis repositories remain the source record. Future analysis development belongs in bifo-flow.

## Evidence recovered from the collaboration records

The July records describe a later community analysis and a separate carrier-frequency subtraction experiment. Their statistics and input definitions differ from the canonical May pathway-node analysis.

| Record | Finding | Interpretation and evidence status |
| --- | --- | --- |
| [3 July population analysis](https://app.notion.com/p/39229187800881f59752ee09ee78dec0) | Cilia is detected by membership in 1KG. Its community occupancy z is −3.41. A complement/xenobiotic community has z = 7.27 and q approximately 8.8 × 10⁻¹³. | Retrieved analysis record. Numerical exports remain to be checked independently. |
| [Approved poster manifest](https://app.notion.com/p/3922918780088171a7c4f7e1574a816e) | Population reference N = 2,599 nonchildren. MSigDB v7.4 Hallmark and C2.CP with KEGG excluded. Occupancy uses an analytic null stratified by out-degree and bridge-degree. A separate bridge-topology record has 10,000 permutations. | These definitions identify a later experiment. Its occupancy z and the original membership-rewiring z have different reference distributions. |
| [Accepted interpretation](https://app.notion.com/p/392291878008815c9feef5f6bc825edb) | The earlier null_z = 13.24 discovery framing was retired. Cilia membership enrichment and community occupancy were separated. | This correction predates the manuscript recovery and belongs in its scientific history. |
| [Corrected carrier rollups](https://app.notion.com/p/39229187800881ad9fcfd1529feb3947) | Distinct carriers were rebuilt from parquet. The separate VEP HIGH experiment used MAF ≤ 0.01, a carrier-fraction ratio threshold labeled k = 2 and at least three baseline carriers. It retained 720 CHD and 677 NBL genes. | The exact threshold equation, denominators and equality convention require the saved code. Earlier tier, MAF and truncated-tail mismatches were corrected. |
| [Completed CHD subtraction result](https://app.notion.com/p/39229187800881658292e7b6c03b424b) | Complement fell from z = 5.26 to 1.25. Biotransformation fell from 3.19 to 0.99. The sole remaining significant community had z = 3.50 and q = 0.0011. Eight of its 11 genes were classified as keratin family members, including five KRTAP genes. | The recorded review attributed the residual to gene family and sequence observation effects. No completed NBL subtraction result was located in the reviewed records. |
| [Approved 3 July closeout](https://app.notion.com/p/39229187800881f6a25adf7817a87f1f) | Poster population and disease analyses all used AutoGVP P/LP inputs. VEP HIGH was used for the separate subtraction experiment. Complement and xenobiotic modules reproduced in 1KG. GPCR/hormone lacked a calibrated 1KG community. | This approved correction supersedes the earlier ambiguous phrase P/LP HIGH and the claim that every recurrent module reproduced in 1KG. |
| [4 July follow-up](https://app.notion.com/p/3932918780088131a742d85644d677d5) | The active 1KG AutoGVP analysis covered exomic regions. Full genome processing, mutation-target controls and population subtraction that preserves disease biology were proposed. | These are recorded future analyses. Their completion is not established by this record. |

The completed subtraction was a carrier-frequency filter. Describing it as simple deletion of every shared gene would misrepresent the experiment. Its thresholded survivor list still discards the quantitative uncertainty in carrier fractions. Its residual gene family signal motivates a comparison based on matched measurement and continuous evidence.

The separate August STRING/spatial analysis is outside this BIFO comparison. Its default-background enrichment and its subsequent matched-background result should remain in that analysis record.

## What can be recovered from the HPC inventory

The uploaded inventory has SHA256 69450a269795542239d4397b5948ac9240a8541f670ae9ba81d362a8da161793. It locates completed population and subtraction outputs under /mnt/isilon/taylor_lab/data/projects/BIFO_2026.

| Directory | Inventory evidence |
| --- | --- |
| 1000_Genomes_AutoGVP | Pathway scores, metrics, graph exports, node scores, saved vectors and provenance are present. The pathway table has 2,059 rows and SHA256 0259643f7b3436610ab5e0d1f0cb3231e97f563262f7f3240d32398f2e1328bf. Metrics record 1,593 seeds. |
| KF_cohort_pathways/1KG_vs_cohorts_rollups_parquet/subtracted_HIGH_maf01_k2_min3/kf_chd_1KG_filtered | Pathway scores, metrics, graph exports, node scores, saved vectors and provenance are present. Metrics record 701 seeds and 967 pathways. Some files received metadata only after the inventory read budget was exhausted. |

The Notion counts of 1,612 population input genes and 720 CHD survivors differ from the metrics counts of 1,593 and 701. Identifier resolution is a plausible explanation. The exact accounting remains to be verified from provenance and resolution logs. The numerical community tables named in Notion also need to be associated with their exact HPC run directories.

The next recovery should read existing files. It should obtain population and subtraction community diagnostics, the cohort and 1KG pathway summaries, last commands, configuration, source commits and input hashes. It should identify the complete carrier rollup sources and callable-region metadata. Participant records and variant-level data should remain on HPC. Public review outputs can contain aggregate effects, uncertainty, counts, version identifiers and hashes.

## Four measurements that need separate interpretation

| Measurement | Question |
| --- | --- |
| Gene membership enrichment | Are selected genes overrepresented in an annotation relative to a declared gene universe? |
| Graph occupancy or rewiring statistic | Does the observed score differ from the chosen graph reference model conditional on the selected input? |
| Population burden contrast | Do cases carry more qualifying variation than comparable reference individuals? |
| Gene composition contrast | Does qualifying variation occur in different genes or functional components even when total pathway burden is similar? |

A large membership-rewiring z and a low degree-stratified occupancy z can coexist. Each uses a different measurement and expectation. Neither can be converted to a case–population effect by subtracting z values or q values from another run. A module significant in cases and nonsignificant in 1KG also requires a direct group comparison before a differential claim.

The population finding may reflect real carrier biology, clinical annotation patterns, gene properties or observation differences. Their contributions must be measured. A broad cilia annotation can contain different genetic patterns in different populations.

## Preserve quantitative genetic evidence

The analytical unit should be a person. Construct a person by gene matrix using a declared variant mask and a declared genotype interpretation. Suitable inputs include carrier indicators or allele dosage within a specified consequence and inheritance class. Distinct variants, heterozygous carriage and biallelic genotypes should retain their appropriate meanings. AutoGVP P/LP and VEP HIGH should be analyzed under separate definitions.

For a gene with per-person carrier probability p, the chance of its inclusion in a union of N people is 1 − (1 − p)ᴺ. Union gene lists therefore depend on sample size even when the carrier distribution is unchanged. The reported cohort sizes and the larger population reference make this distinction material. Equalizing the number of selected genes does not equalize the people or their observation opportunities.

Use matching or a justified statistical model for ancestry, relatedness and sequence observation. The first comparison should use the shared callable coding regions of the available inputs. A new genome-wide 1KG analysis is unnecessary for this initial coding comparison if the existing calls and callability records support it.

The July subtraction record identifies rare baseline counts and exonic coverage as concrete concerns. Zero observed carriers should retain sampling uncertainty. Genes with inadequate coverage should carry an explicit observation status. Arbitrary infinite ratios or automatic retention of absent genes obscure this distinction. If rate estimates are regularized, the procedure and its tuning must be fixed independently of the observed disease result or repeated within every inference resample.

Pathogenicity labels and inheritance context should remain distinct. The first pilot can recover the documented AutoGVP P/LP definition for continuity. A separately specified consequence-based mask can later assess dependence on clinical annotation. This is a scientific sensitivity analysis with declared comparisons.

## A common operator and an explicit score scale

Use a single graph, node index, edge orientation, membership map, degree normalization and restart parameter for all people. A graph built from a label-blind eligible gene universe is one option. Different seed-centered exports change the operator as well as the input and therefore complicate a case–population contrast.

Let xᵢ contain the quantitative gene evidence for person i. Let E map genes into graph nodes. Let P be a fixed row-normalized transition matrix. A linear propagated readout can be defined by

$$
H = α[I − (1 − α)Pᵀ]^{-1}E, \qquad fᵢ = Hxᵢ.
$$

If terminal nodes lose mass, this formula represents discounted visitation with absorption. Its mass scale should be retained. A fixed absorbing termination node provides an explicit representation of that lost mass while preserving the original-node solution. This is the most direct linear version of the archived propagation calculation. Alternatively, a fixed rule can complete dangling rows before constructing H. That rule must be independent of the person and group. These are choices of measurement and should be compared only under a prespecified design.

For a fixed pathway readout cₚ, define the mean genetic contrast δ = mean(x cases) − mean(x reference). The corresponding propagated contrast is

$$
Δₚ = cₚᵀHδ.
$$

This identity follows from the fixed linear operator. Appropriate matching or covariate standardization defines the means. It does not supply statistical calibration by itself.

Normalizing each person's input to unit mass changes the question to relative allocation of that person's variation. Total qualifying burden should therefore remain explicit. A secondary analysis conditional on total burden can address composition. Its interpretation differs from an absolute burden comparison.

### The archived implementation uses a ratio

The pinned [PPR implementation](https://github.com/TaylorResearchLab/bifo-graph/blob/0d18047c67d764cde82f47e738f63838eb014f68/pipeline/bifo_conditioning.py) leaves zero out-degree rows at zero and normalizes the final propagated vector to sum to one. The same routine appears in [score_pathways.py](https://github.com/TaylorResearchLab/bifo-graph/blob/0d18047c67d764cde82f47e738f63838eb014f68/pipeline/score_pathways.py). For binary seeds b, its pathway score takes the form

$$
qₚ(b) = (aₚᵀb)/(hᵀb).
$$

Define C = α[I − (1 − α)Pᵀ]⁻¹, aₚ = Cᵀeₚ/√mₚ and h = Cᵀ1. The denominator hᵀb is the surviving mass for the unnormalized binary input. The code first divides b by B = 1ᵀb, so its actual surviving mass before final normalization is (hᵀb)/B. The initial factor B cancels in the final ratio. The denominator can depend on seed composition. Consequently, the linear contrast identity above applies to the proposed fixed linear readout rather than directly to the published normalized scores. Preserving the old outputs and defining the new score explicitly prevents an unnoticed change of measurement. Removing the common denominator preserves pathway ordering within one observed run. The original permutation z, p and q values still belong to the original normalized statistic.

### Verify edge direction in the actual export

The pinned [export generator](https://github.com/TaylorResearchLab/bifo-graph/blob/0d18047c67d764cde82f47e738f63838eb014f68/pipeline/generate_export_cypher.py) matches an undirected seed–neighbor pattern in query 3. It emits the seed as source and the neighbor as target while retaining the relationship type. Incoming relations can therefore be reversed by this query. Query 5 explicitly exports gene-to-pathway membership separately.

The source finding establishes a property of this generator. The executed query and raw export provenance determine which historical runs it affected. The archived conditioner preserves those source and target endpoints. Its flow resolver returns the classification without applying the mapping's direction fields. A new common graph should preserve stored edge endpoints and apply documented BIFO orientation rules. Small tests of incoming, outgoing and inverse predicates should verify that a graph step has its intended meaning before evaluating disease interpretation.

## Retain gene composition within pathways

A scalar pathway score can miss a shift between different member genes. Consider equal total qualifying burden in cases and reference individuals with variation concentrated in gene A in one group and gene B in the other. The pathway sum can match while the gene contrast contains positive and negative components.

Use a prespecified multivariate comparison alongside the scalar burden test. A simple pilot statistic is a weighted squared difference between group mean gene vectors. If Dₚ selects and weights the original pathway genes, then

$$
Q_{gene,p} = δᵀDₚδ.
$$

For graph features, use a fixed nonnegative diagonal Wₚ that selects multiple relevant gene or node coordinates. Then

$$
Q_{graph,p} = δᵀHᵀWₚHδ.
$$

Selecting only the pathway node makes the graph statistic rank one and returns to a scalar comparison. Multiple coordinates can retain gene-composition differences that a scalar readout removes. The graph can also smooth distinct gene patterns together. The raw gene comparison is therefore essential. The raw and graph statistics have different numerical scales. Compare their calibrated behavior and validation performance rather than their unscaled magnitudes. Report original gene carrier-rate or burden contrasts in common units.

This design has a statistical precedent in [SKAT](https://doi.org/10.1016/j.ajhg.2011.05.029), which models heterogeneous variant effects with covariate adjustment, and in [network kernel pathway tests](https://doi.org/10.1159/000357567). A directed graph can define a positive semidefinite kernel through XHᵀWₚHXᵀ when Wₚ has nonnegative diagonal entries. The proposed BIFO implementation and its performance remain to be evaluated.

The linear profile test addresses shifts in mean gene evidence. Co-occurrence differences with unchanged gene means are a further hypothesis. They should be evaluated separately if the first analysis and sample size support them.

## Population inference and structural inference

Permuting whole-person labels within justified matched strata preserves the variation and correlation structure within individuals. Families require an appropriate family design or exchangeability blocks. If residualization or parameters are fitted using disease labels, the corresponding fit must be included in resampling or handled through a valid score-test model.

Comparison across data sources needs an explicit observation check. [Kim and colleagues](https://doi.org/10.1371/journal.pone.0280951) found inflated rare-variant tests under different calling and filtering procedures in expected-null synonymous comparisons. Their results motivate a comparable cross-source check here. Perfect confounding between disease group and processing cannot be separated by adding a batch covariate alone.

A reference-versus-reference split checks the computational null within that reference. A carefully specified synonymous comparison across Kids First and 1KG checks a different issue involving source comparability. Neither check alone establishes all assumptions of the disease comparison. Same-pipeline unaffected samples would strengthen the design. If parental or trio data are used, a family-based transmission or de novo analysis should respect the family relationship.

A graph null addresses structural questions after those population measurements are defined. [DADA](https://doi.org/10.1186/1756-0381-4-19) documents degree effects and tradeoffs in network prioritization. Degree, annotation density and callable mutation opportunity should therefore have explicit comparator models. These graph controls answer how much graph structure contributes. They remain separate from the person-based disease test.

Fixed individual features make population resampling economical. Once Hxᵢ or the required adjoint readout weights are computed, person-label permutations operate on those features. They do not require a new graph export or propagation for every label permutation. Label-blind feature construction is required for this reuse.

## Measure whether BIFO adds useful information

All comparisons should use the same people, variant definition, eligible genes and outcome definition.

| Comparator | Purpose |
| --- | --- |
| Direct genetic burden and raw gene profile | Establish the information already present in qualifying variation. |
| Membership and degree-weighted one-step readout | Measure the effect of annotation overlap and degree weighting without additional propagation. |
| Common raw graph and common BIFO-conditioned graph | Isolate the contribution of BIFO relationship selection and orientation under the same readout and normalization. |
| Prespecified structural randomization | Evaluate dependence on relations beyond the retained degree and annotation features. |

The historical mechanistic-only arm removes the pathway membership routes and produces zero pathway-node scores. It cannot quantify the incremental value of additional propagation into those same pathway nodes. A valid path-length comparison retains the necessary membership readout in every arm. A separate gene-node readout can evaluate membership-free propagation if that is its declared target.

A smaller p-value in the analysis used to choose the method provides limited evidence of general improvement. Evaluate calibration and power with prespecified controls and simulations. Compare reproduction in held-out participants or an independent cohort. Keep relatives together. Freeze the variant mask, graph settings and target definitions before evaluation.

Cilia has already been selected from observed results and is a targeted diagnostic. Broader method evaluation should include independently defined targets. Developmental or cardiac annotations can support that evaluation when their provenance and independence are documented. Using the same annotations to build the graph and to define success should be identified explicitly.

The distinctive BIFO claim concerns whether biologically typed relations improve the interpretation of genetic contrasts. Every propagated feature remains a transformation of the same genetic observations. Useful improvement would arise from biological structure that supplies effective weights or shared information across genes. Population centering of a diffusion score has existing statistical precedents. Its novelty and scientific value depend on the tested graph contribution.

## Exact source attribution

The archived scoring code constructs one list of global_top_seeds and copies it into every pathway's contributing_seeds field. That field is a global proxy. It does not provide pathway-specific attribution.

For the proposed fixed linear contrast, the contribution of gene g is (cₚᵀH)g × δg. Contributions sum exactly to Δₚ. A pathway-specific adjoint solve can recover those weights efficiently. Report direct member genes and indirect graph contributors separately. These are mathematical score contributions rather than causal variant effects.

For the archived ratio score, an exact decomposition of the observed score is b_g × a_pg / (hᵀb). The denominator is specific to that input. Removing a gene and renormalizing changes all contributions. Historical attribution and a new linear population attribution therefore require distinct definitions.

Existing graph and node-score exports also support a cheaper receiving-edge decomposition. For an unseeded pathway p, each incoming node u contributes (1 − α)P_up f_u / √m_p to its published degree-normalized score. These contributions sum to that score at convergence. They describe final-step inflow from the receiving pathway's neighbors. Tracing the original seed responsible for that inflow requires the source decomposition above. This distinction can clarify the current cilia result before a new population run.

## Small decisive experiment

Start with CHD and a comparable reference subset. Recover the existing inputs before choosing any new mask. Retain restart probability 0.5 for continuity unless implementation verification establishes a concrete reason to change it.

1. Recover the complete person-level carrier evidence, callable coding regions and analysis provenance. Resolve the population 1,612/1,593 and subtraction 720/701 count differences. Associate the saved community tables with their exact run directories.
2. Select one common coding observation space and one documented genetic mask. Examine population structure, missingness, family relationships and the expected-null synonymous comparison. Use a reference split to check computational calibration.
3. Freeze one direction-preserving graph and one explicit mass convention. Compute direct burden, raw gene profile and graph profile statistics. Record case and reference effects in a common unit.
4. Test the targeted comparisons using valid person-level inference. A pilot of 999 matched permutations has resolution 1/1,000 and can diagnose the targeted behavior. Final precision and multiplicity requirements determine whether more are needed.
5. Compare the observed graph contribution with the direct and one-step comparators. Require reproduction or independent validation before a general disease-prioritization claim. Broader pathway testing should use a declared testing family and correction.

The first recovery and descriptive comparison can proceed without propagation. A corrected common-operator analysis will require targeted new computation. Repeating the original 10,000 graph rewirings would answer the old question again.

## Decisions supported by possible outcomes

| Outcome | Supported direction |
| --- | --- |
| Shared absolute cilia prominence with little matched burden or gene-profile difference | Present cilia as a population and annotation stress test. |
| Similar total burden with a reproducible gene-profile difference | Focus the biological analysis on which genes, variants and functions differ. |
| A reproducible direct genetic difference with comparable or better performance from the direct model | Report the genetic finding and use BIFO for structured description where useful. |
| Improved calibrated detection or independent reproduction using BIFO relations | Develop the population-adjusted BIFO method around that measured contribution. |
| Differences associated with coverage, synonymous variation or poorly observed gene families | Improve the genetic comparison before interpreting network results. |

The historical results support a reproducible study of how membership, occupancy and population reference affect knowledge graph interpretation. The proposed experiment determines whether an additional disease analysis contribution is supported. Both outcomes should preserve the complete analysis history.
