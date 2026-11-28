# Review manuscript build validation

Validated on 28 November 2026 from the review branch. The deliverables are `output/manuscript.pdf` and the self-contained `output/manuscript-local.html`. `output/manuscript.html` is the standard Manubot HTML output.

## Completed build

The complete manuscript rendered as 79 A4 pages with 11 figures, 38 locally converted equations and 24 references. The historical LLM transcript is preserved in `archive/` and is outside the compiled manuscript. The review status statement precedes the abstract. The author affiliation and correspondence superscripts are correctly rendered.

The build used Python 3.12.14, pandoc 2.19.2, Manubot 0.6.1 from the repository-pinned commit, Node.js v24.22.3, MathJax 3.2.2, WeasyPrint 53.4, pydyf 0.5.0, lxml 6.1.1 and Pango 1.56.3. PyYAML 6.0.2 was used for Python 3.12 compatibility. The portable Conda environment retains its Python 3.11 and PyYAML 6.0 pins. CI selects Node.js 20 and installs the locked Node dependencies. The full Conda setup and GitHub Actions run were not executed in this workspace.

## Validation

- The independent standard-library audit passed for both frozen cohort exports. KF-CHD has 1,988 scored and 1,987 calibrated pathways. KF-NBL has 2,056 scored and 2,055 calibrated pathways. WP_CILIOPATHIES has score and null-z ranks of 1 in both cohorts. Recomputed Benjamini-Hochberg values matched the exports.
- Supplementary regeneration reproduced `content/07.supplementary.md` and both ST5 aggregate CSV files byte for byte. CI runs the same verification and checks the generated files for changes.
- Text extraction confirmed the updated cohort values and denominator statements. The obsolete values 48.7 and 19.0 are absent from the final PDF. Historical benchmark results remain identified for source reconciliation.
- Visual review covered page 1, the equations on page 8, the six regenerated figures on pages 24, 28, 36, 39, 41 and 43, and supplementary tables on pages 58 through 61. Figures are legible. Equations display fractions, Greek symbols, vectors and superscripts. The tables fit the page width and repeat column headings across pages. No clipping, missing figure or overlapping table text was observed on these pages. The final first page was rendered again after correcting the author superscripts.
- `git diff --check` passed. Temporary root HTML and PDF files from the earlier renderer were removed.

## Local rendering and provenance

The PDF renderer strips scripts, remote stylesheets and CSS imports from the intermediate HTML. It embeds local figure images and converts the MathML equations to SVG in a local Node.js process. Its resource loader accepts data URLs only. No attempted external resource request was recorded during rendering. Dependencies are installed separately through the declared package sources.

The complete source file hashes, software versions and rendering policy are recorded in `render_audit.json`.

| Artifact | SHA-256 |
| --- | --- |
| Source manifest | `8445bc17141ebc816a7cdd8dcf65b432917cdafe66de596a8d4897b4638b6f5b` |
| Standard HTML | `1a4312fcc089ffd30dc40e908ad7388a573dcf1fdc9257a63c71de6c22f264be` |
| Self-contained HTML | `9e1645b75142467ac5aae4bde258f9196b6e068942868f5a7994ced104d81754` |
| PDF | `68983cd9a9435f2b788adb137f7f72b7c889508b3e3ee4378b99e4428b19645a` |

## Scientific review status

The cohort score exports and the regenerated cohort figures are reconciled. The manuscript retains historical curated benchmark claims and Figures 3, 5 and 6 while their original 563-pathway and 18-reference source is recovered. Figure 11 retains the prior extended-context analysis pending its source reconciliation. The current 32-pathway and 14-reference curated export describes a different experiment. These retained materials require the evidence listed in `recovery_requirements.md` before submission.

## Reproduction

From a clone with the manuscript Conda environment activated and Node.js installed, run

```sh
npm ci --prefix build --ignore-scripts --no-audit --no-fund
python scripts/verify_10k_results.py --output /tmp/bifo-10k-audit.json
python scripts/generate_supp_tables.py --update-supplement
bash build/build.sh
```

The same commands generate the PDF, standard HTML, self-contained HTML and render audit. Rendering does not run propagation, permutations or cohort analysis. Page breaks can vary with system fonts and Pango. Each build records its own output hashes.
