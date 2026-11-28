# Review manuscript build validation

Validated on 28 November 2026 after recovery of the historical benchmark and sensitivity summaries. The refreshed PDF is saved as `BIFO_PPR_review_recovered_2026-11-28.pdf` in the deliverables directory. The earlier review deliverable is preserved. Repository build outputs are `output/manuscript.pdf`, `output/manuscript.html` and the self-contained `output/manuscript-local.html`.

## Completed build

The complete manuscript rendered as 71 A4 pages with 11 figures, 46 locally converted equations and 24 references. The historical LLM transcript remains in `archive/` outside the compiled manuscript. The review status statement precedes the abstract.

The local build used Python 3.12.14, pandoc 2.19.2, Manubot 0.6.1 from the repository-pinned commit, Node.js v24.22.3, MathJax 3.2.2, WeasyPrint 53.4, pydyf 0.5.0, lxml 6.1.1 and Pango 1.56.3. PyYAML 6.0.2 supports this Python 3.12 environment. The portable Conda environment retains Python 3.11 and PyYAML 6.0. Earlier CI runs successfully built the review with the pinned Conda environment and Node.js 20. The workflow now also runs the recovered benchmark, control and sensitivity audits.

## Numerical and source checks

The cohort audit, historical benchmark audit, recovered-control audit and sensitivity audit record their checks in this review directory. They evaluate saved aggregate outputs and hashes. The source distinguishes the historical 550-pathway primary experiment, the 563-pathway resampling experiment and the later 32-pathway configuration. Figures 3, 5 and 6 were regenerated from the recovered aggregate files. The supplementary tables were regenerated from the same declared sources.

The canonical cohort values remain 1,988 scored and 1,987 calibrated pathways in KF-CHD, and 2,056 scored and 2,055 calibrated pathways in KF-NBL. Text extraction confirmed the revised denominator statements. The obsolete cohort values 48.7 and 19.0 are absent from the refreshed PDF. The Methods 5.4 text reports the recovered 20-cell sensitivity summary. Methods 16 defines the saved standardized score using positive-score HGNC genes outside the seed set.

Every source file hash recorded by the renderer was compared with the current local file after rendering. All matched. The deliverable PDF hash matches `output/manuscript.pdf`.

## Visual checks

The final rendered pages were inspected for the following content.

| Pages | Content inspected |
| --- | --- |
| 1 | Title, author superscripts, review status and abstract |
| 10 | Methods 5.4 sensitivity analysis and numerical ranges |
| 18 | Methods 16, HGNC reference population and historical class rule |
| 23–27 | Historical benchmark Table 3, Figure 3, Table 4, control Table 5 and Figure 5 |
| 29 | Figure 6 and transition to the cohort results |
| 38 | Archived Figure 11 and the caption marking pending node-table verification |
| 45–49 | Recovered ST1 and ST2, repeated table headings and transition to ST3 |

Figures and captions are legible. Table columns fit the page width and repeated headings remain aligned. The renderer now gives Method and Arm columns sufficient width and keeps a numbered table caption with the preceding table. This resolved the initial separation of Table 4 from its caption. The regenerated figures and table text are fully visible on the inspected pages. The archived Figure 11 retains its known subtitle clipping and its caption identifies the pending source review. The local equation conversion completed for all 46 expressions.

`git diff --check` passed. No graph propagation or permutation analysis was run during the rebuild.

## Local rendering and provenance

The renderer strips scripts, remote stylesheets and CSS imports from the intermediate HTML. It embeds local figure images and converts MathML to SVG in a local Node.js process. Its PDF resource loader accepts data URLs only. No attempted external resource request was recorded. Dependency installation is separate from rendering.

The source manifest, software versions and resource policy are recorded in `render_audit.json`.

| Artifact | SHA-256 |
| --- | --- |
| Source manifest | `ded3c4dc931f44e86990de75d39fc7677cc126fba143be7029a315f6d630ceb4` |
| Standard HTML | `e60ca0869949d7f7c981400d86b0f46f899034e9a90d3d8121c5bb64671dd351` |
| Self-contained HTML | `94d01a4cf27ea149e1692fbe9b91503f5d8032433278edad4806c40e69362a1d` |
| PDF and recovered-review deliverable | `377b7e7cd48b221b6cc4aa4b26e03a0cdb0dc3a2fb417459d541140889f2f94f` |

## Scientific review status

The 10K cohort score exports and sensitivity summaries are reconciled. The recovered historical benchmark outputs now support the stated primary, control and resampling summaries. A final comparison under a common corrected configuration remains part of the scientific review. Figure 11 retains the archived image with a source-review caption. Its source code establishes the HGNC standardization and historical vocabulary/name rule. Its node counts and named labels await the aggregate HPC evidence export. The remaining source and comparison requirements are detailed in `recovery_requirements.md`.

## Reproduction

From a clone with the manuscript Conda environment activated and Node.js installed, run

```sh
npm ci --prefix build --ignore-scripts --no-audit --no-fund
python scripts/verify_10k_results.py --output /tmp/bifo-10k-audit.json
python scripts/verify_sensitivity_summary.py
python scripts/verify_historical_benchmark.py
python scripts/verify_recovered_controls.py
python scripts/generate_supp_tables.py --update-supplement
bash build/build.sh
```

These commands verify existing aggregates and generate the PDF, standard HTML, self-contained HTML and render audit. Page breaks may vary with system fonts and Pango. Each build records its own output hashes.
