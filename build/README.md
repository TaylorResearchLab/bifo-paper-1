# Building the manuscript

[`build.sh`](build.sh) builds the repository.
`bash build/build.sh` should be executed from the root directory of the repository.
By default, `build.sh` creates HTML and PDF outputs.
However, setting the `BUILD_PDF` environment variable to `false` will suppress PDF output.
For example, run local builds using the command `BUILD_PDF=false bash build/build.sh`.

To build a DOCX file of the manuscript, set the `BUILD_DOCX` environment variable to `true`.
For example, use the command `BUILD_DOCX=true bash build/build.sh` locally.
To export DOCX for all CI builds, set an environment variable in the CI configuration file.
For GitHub Actions, set the variable in `.github\workflows\manubot.yaml` (see [docs](https://help.github.com/en/actions/automating-your-workflow-with-github-actions/using-environment-variables)):

```yaml
name: Manubot
env:
  BUILD_DOCX: true
```

To generate a single DOCX output of the latest manuscript with GitHub Actions, click the "Actions" tab at the top of the repository.
Select the "Manubot" workflow, then the "Run workflow" button and check "generate DOCX output" before clicking the green "Run workflow" button.

Currently, equation numbers via `pandoc-eqnos` are not supported for DOCX output.

Format conversion is done using [Pandoc](https://pandoc.org/MANUAL.html).
`build.sh` calls `pandoc` commands using the options specified in [`pandoc/defaults`](pandoc/defaults).
Each file specifies a set of pandoc `--defaults` options for a given format.
To change the options, either edit the YAML files directly or add additional `--defaults` files.

## Environment

Note: currently, **Windows is not supported**.

The Manubot environment is managed with [conda](https://conda.io).
If you do not have `conda` installed, we recommend using the Miniforge3 installer from [miniforge](https://github.com/conda-forge/miniforge) (includes `conda` and `mamba`).
Install the environment from [`environment.yml`](environment.yml) by running one of following commands
(from the repository's root directory):

```sh
# Install the environment using conda
conda env create --file build/environment.yml

# Install the environment using mamba (faster)
mamba env create --file build/environment.yml
```

If the `manubot` environment is already installed, but needs to be updated to reflect changes to `environment.yml`, use one of the following options:

```shell
# option 1: update the existing environment.
conda env update --file build/environment.yml

# option 2: remove and reinstall the manubot environment.
# Slower than option 1, but guarantees a fresh environment.
conda env remove --name manubot
conda env create --file build/environment.yml

# option 3: reinstall the manubot environment faster using mamba.
mamba env create --force --file build/environment.yml
```

Activate with `conda activate manubot` (assumes `conda` version of [at least](https://github.com/conda/conda/blob/9d759d8edeb86569c25f6eb82053f09581013a2a/CHANGELOG.md#440-2017-12-20) 4.4).
The environment should successfully install on both Linux and macOS.
However, it will fail on Windows due to the [`pango`](https://anaconda.org/conda-forge/pango) dependency.

Because the build process is dependent on having the appropriate version of the `manubot` Python package,
it is necessary to use the version specified in `environment.yml`.
The latest `manubot` release on PyPI may not be compatible with the latest version of this rootstock repository.

## Building PDFs with local equation rendering

The PDF build uses Pandoc's native MathML output. MathJax 3.2.2 converts each expression to SVG in a local Node.js process. WeasyPrint 53.4 embeds the SVG equations and figure images in the PDF. The renderer accepts embedded data URLs only. It also writes `output/manuscript-local.html` as a self-contained review copy.

Install Node.js 20 or later, activate the manuscript Python environment and install the locked rendering dependencies from the repository root.

```sh
npm ci --prefix build --ignore-scripts --no-audit --no-fund
bash build/build.sh
```

Set `BUILD_PDF=false` for HTML only. The GitHub Actions workflow uses the same renderer. `build/render_pdf.py` records tool versions, figure and equation counts, page count, source and output SHA-256 hashes, and the resource policy in `output/manuscript.render.json`.

The build needs network access to install dependencies. Equation conversion and PDF generation operate locally with the locked MathJax package and embedded figures.

### Cached references

`content/manual-references.json` contains the 23 references from the previously compiled manuscript and the DOI metadata for the separately published BIFO ontology preprint. Manubot loads these records through its standard manual-reference mechanism. This preserves citation identities and allows the current bibliography to build from local metadata. A new citation needs a corresponding verified bibliographic record.

### Reproducing the November 2026 review build

The build uses Pandoc 2.19.2, the Manubot commit pinned in `environment.yml`, MathJax 3.2.2, WeasyPrint 53.4, pydyf 0.5.0 and lxml 6.1.1. The Node dependencies are pinned with integrity hashes in `build/package-lock.json`. The review environment used Node.js 24.22.3, Python 3.12.14 and PyYAML 6.0.2 for Python 3.12 compatibility. CI selects Node.js 20. The repository Conda environment retains its Python 3.11 and PyYAML 6.0 pins. Equations, figures and references come from the same source files in both environments. System font and Pango versions may affect page breaks, so output hashes are recorded for each build.

For numerical provenance, verify the cohort and recovered historical aggregates and regenerate the supplement before building.

```sh
python scripts/verify_10k_results.py --output /tmp/bifo-10k-audit.json
python scripts/verify_sensitivity_summary.py
python scripts/verify_historical_benchmark.py
python scripts/verify_recovered_controls.py
python scripts/generate_supp_tables.py --update-supplement
bash build/build.sh
```

The numerical audits and table generator use only the Python standard library. They read committed pathway aggregates. They do not run graph propagation or permutations. CI also checks that supplementary regeneration leaves the committed manuscript tables and ST5 CSV files unchanged.
