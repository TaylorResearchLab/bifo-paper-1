#!/usr/bin/env python3
"""Export aggregate evidence for the archived KF-CHD Figure 11.

Run on the HPC host with Python 3.9 or later and only its standard library. Reads the existing
canonical node-score export and declared sidecars. Writes a bounded JSON report.
Seed flags and all HGNC gene names/IDs remain on the host. No propagation is run.

Example:
    python scripts/export_hpc_review_evidence.py \
        --bifo-graph /path/to/bifo-graph --output bifo_hpc_review_evidence.json
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import shlex
import subprocess


FROZEN_COMMIT = "0d18047c67d764cde82f47e738f63838eb014f68"
FIGURE_COMMIT = "e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c"
FIGURE_SHA256 = "0defa6b79d778695fd2ca1f16a362414868843956cdc78505174960a8fbeee74"
EXPORTER_SHA256 = "78acd20003196220200d302e8786c19dd85d01d138775b2cb275d8faa583c9e6"
PATHWAY_SHA256 = {
    "kf_chd": "523a4e0d5ff4fd5987fa6e590e69ac83bdc69ac9d551ecdad49dbe99c6ebbe4b",
    "kf_nbl": "f61d1ea3438c98e4bbb76606280048584111dbb8f2fb564d9c6ddcbe0454efca",
}
REQUIRED_COLUMNS = {
    "node_id", "node_name", "node_sab", "ppr_score_cond", "is_seed", "z_global_nonseed",
}
CHEMISTRY_SABS = {"CHEBI", "PUBCHEM", "DRUGBANK"}
CLINICAL_SABS = {"SNOMEDCT_US", "NCI", "MSH", "MEDGEN"}
NON_DRUG_TERMS = {
    "Ligand Binding", "Receptor Signaling", "Hydrolysis", "Phosphorylation",
    "Transcriptional Regulation", "Signal Transduction", "Transmembrane Transport",
    "Ionophore activity", "Binding", "Activation", "Inhibition", "Regulation",
    "Pathway", "Cascade", "Synthesis", "Metabolism", "Catalysis", "Function",
    "Process", "Activity", "Component",
}
FAMILIES = ("Genes (HGNC)", "Pathways (MSigDB)", "GO terms", "Compounds", "Clinical concepts")
MISSING = {"", "NA", "NULL", "nan", "NaN"}
METRIC_FIELDS = (
    "parameters.score_variant", "parameters.n_seeds_provided",
    "parameters.n_seeds_effective", "parameters.n_chd_reference",
    "parameters.n_permutations", "parameters.null_type", "parameters.ppr_alpha",
    "parameters.random_seed", "metrics.n_pathways_scored", "metrics.n_null_calibrated",
    "metrics.n_null_degenerate", "metrics.n_permutations_run", "metrics.null_universe_size",
    "metrics.top10_precision", "metrics.n_significant_q05",
)
RESULT_FIELDS = (
    "parameters.alpha", "parameters.n_seeds_provided", "graph_stats.raw_concept_edges",
    "graph_stats.conditioned_propagating_edges",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def source_path(root: Path, relative: str) -> Path:
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Source resolves outside the declared repository: {relative}")
    return path


def source_record(root: Path, relative: str) -> dict:
    path = source_path(root, relative)
    if not path.is_file():
        return {"path": relative, "exists": False}
    return {"path": relative, "exists": True, "bytes": path.stat().st_size,
            "sha256": sha256(path)}


def node_rows(path: Path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if not REQUIRED_COLUMNS.issubset(reader.fieldnames or []):
            raise ValueError("Canonical node-score table lacks required columns")
        for row_number, row in enumerate(reader, 2):
            flag = row["is_seed"]
            if flag not in {"True", "False", "TRUE", "FALSE"}:
                raise ValueError(f"Unrecognized seed flag at row {row_number}; no row data exported")
            try:
                score = None if row["ppr_score_cond"] in MISSING else float(row["ppr_score_cond"])
                saved_z = None if row["z_global_nonseed"] in MISSING else float(row["z_global_nonseed"])
            except (TypeError, ValueError):
                raise ValueError(f"Invalid numeric field at row {row_number}; no row data exported") from None
            if any(v is not None and not math.isfinite(v) for v in (score, saved_z)):
                raise ValueError(f"Nonfinite numeric field at row {row_number}; no row data exported")
            yield row, flag in {"True", "TRUE"}, score, saved_z


def read_gene_sabs(path: Path) -> set[str]:
    """Read only the simple top-level gene_sabs list in the pinned YAML schema."""
    values = []
    in_list = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line == "gene_sabs:":
            in_list = True
            continue
        if in_list and not line[0].isspace():
            break
        if in_list:
            match = re.fullmatch(r"\s+-\s+['\"]?([A-Za-z0-9_]+)['\"]?", line)
            if not match:
                raise ValueError("Unsupported gene_sabs YAML syntax; explicit source review required")
            values.append(match.group(1).upper())
    if not values:
        raise ValueError("No explicit gene_sabs list in pipeline configuration")
    return set(values)


def name_key(name: str) -> str:
    return name.strip().lower()


def classify(row: dict, known_names: set[str]) -> tuple[str | None, str]:
    """Faithful class mapping from the archived R script, including its broad rule."""
    sab, name = row["node_sab"], row["node_name"]
    drug_name = name_key(name) in known_names
    if sab in CHEMISTRY_SABS:
        return "Compounds", "chemistry_SAB"
    if sab in CLINICAL_SABS and drug_name:
        return "Compounds", "clinical_SAB_name_union"
    if sab == "UNKNOWN" and drug_name:
        return "Compounds", "UNKNOWN_name_union"
    if sab == "HGNC":
        return "Genes (HGNC)", "HGNC"
    if sab == "MSIGDB":
        return "Pathways (MSigDB)", "MSIGDB"
    if sab == "GO":
        return "GO terms", "GO"
    if sab in CLINICAL_SABS:
        return "Clinical concepts", "clinical_SAB_remaining"
    return None, "excluded_SAB_or_name"


def quantile(values: list[float], probability: float) -> float:
    position = (len(values) - 1) * probability
    left = math.floor(position)
    right = math.ceil(position)
    return values[left] + (values[right] - values[left]) * (position - left)


def distribution(values: list[float]) -> dict:
    """Bounded aggregate distribution, prior to the plot's HGNC sampling."""
    if not values:
        return {"count": 0, "quantiles": {}, "histogram": None}
    values.sort()
    lo, hi = values[0], values[-1]
    bins = [0] * 64
    for value in values:
        index = min(63, int((value - lo) / (hi - lo) * 64)) if hi > lo else 0
        bins[index] += 1
    return {
        "count": len(values),
        "quantiles": {str(p): quantile(values, p) for p in (0, 0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 1)},
        "histogram": {"min": lo, "max": hi, "equal_width_bins": 64, "counts": bins,
                      "last_bin_includes_maximum": True},
    }


def display_name(name: str) -> str:
    for prefix, replacement in (("WP_", "WP:"), ("REACTOME_", "R:"), ("HALLMARK_", "H:"),
                                ("KEGG_", "K:"), ("PID_", "PID:"), ("BIOCARTA_", "BC:")):
        if name.startswith(prefix):
            name = replacement + name[len(prefix):]
    return name[:30] + "..." if len(name) > 32 else name


def keep_top(top: list[dict], row: dict, score: float, saved_z: float, rule: str, limit: int) -> None:
    # Called only for positive-score non-seed, non-HGNC nodes. Never retains gene rows.
    if saved_z <= 0:
        return
    candidate = {
        "node_id": row["node_id"], "node_name": row["node_name"], "node_sab": row["node_sab"],
        "display_name": display_name(row["node_name"]), "ppr_score_cond": score,
        "exported_z_global_nonseed": saved_z, "class_rule": rule,
    }
    # Compounds are deduplicated by trimmed lowercase display name after stable z sorting.
    if limit == 5:
        key = name_key(row["node_name"])
        for index, old in enumerate(top):
            if name_key(old["node_name"]) == key:
                if old["exported_z_global_nonseed"] >= saved_z:
                    return
                top.pop(index)
                break
    top.append(candidate)
    top.sort(key=lambda item: -item["exported_z_global_nonseed"])
    del top[limit:]


def audit_nodes(path: Path, gene_sabs: set[str]) -> dict:
    candidates = set()
    reference = []
    counts = Counter()
    previous_id = None
    ordered_unique = True
    for row, seed, score, saved_z in node_rows(path):
        counts["total_rows"] += 1
        counts["seed_rows"] += seed
        if previous_id is not None and row["node_id"] <= previous_id:
            ordered_unique = False
        previous_id = row["node_id"]
        name = row["node_name"]
        if name not in {"", "NA", "NULL"} and (
            row["node_sab"] in CHEMISTRY_SABS | CLINICAL_SABS or row["node_id"].startswith("CHEBI:")
        ):
            candidates.add(name)
        if score is not None and score > 0 and not seed:
            counts["subtitle_nonseed_positive_rows"] += 1
            if row["node_sab"] in gene_sabs:
                reference.append(score)
    candidates.difference_update(NON_DRUG_TERMS)  # R setdiff is case sensitive here.
    known_names = {name_key(name) for name in candidates}
    if not reference:
        raise ValueError("No positive-score non-seed gene reference is available")
    mean = math.fsum(reference) / len(reference)
    sd = math.sqrt(math.fsum((value - mean) ** 2 for value in reference) / len(reference))
    families = {family: [] for family in FAMILIES}
    tops = {family: [] for family in FAMILIES if family != "Genes (HGNC)"}
    sab_counts, rules, compound_sabs = Counter(), Counter(), Counter()
    checked = beyond_tolerance = 0
    squared_error = max_error = 0.0
    for row, seed, score, saved_z in node_rows(path):
        if seed or score is None or score <= 0:
            continue
        if saved_z is None:
            counts["positive_nonseed_rows_without_exported_z"] += 1
            continue
        counts["positive_nonseed_rows_with_exported_z"] += 1
        reconstructed = (score - mean) / sd if sd > 0 else 0.0
        error = abs(saved_z - reconstructed)
        checked += 1
        max_error = max(max_error, error)
        squared_error += error * error
        beyond_tolerance += error > 0.001
        sab_counts[row["node_sab"]] += 1
        family, rule = classify(row, known_names)
        rules[rule] += 1
        if family is None:
            counts["unmapped_valid_rows"] += 1
            continue
        families[family].append(saved_z)
        if family == "Compounds":
            compound_sabs[row["node_sab"]] += 1
        if family != "Genes (HGNC)":
            keep_top(tops[family], row, score, saved_z, rule, 5 if family == "Compounds" else 4)
    n_hgnc = len(families["Genes (HGNC)"])
    counts["class_mapped_rows_before_HGNC_sampling"] = sum(map(len, families.values()))
    counts["expected_points_after_original_HGNC_sampling"] = (
        counts["class_mapped_rows_before_HGNC_sampling"] - n_hgnc + (3200 if n_hgnc > 3500 else n_hgnc)
    )
    return {
        "counts": dict(counts),
        "matches_manuscript_subtitle_count_322158": counts["subtitle_nonseed_positive_rows"] == 322158,
        "node_ids_strictly_increasing_and_unique": ordered_unique,
        "exporter_standardization": {
            "saved_column": "z_global_nonseed",
            "definition": "(conditioned PPR - mean reference PPR) / population SD reference PPR",
            "reference": "positive-score non-seed nodes from the configured gene SABs",
            "gene_sabs": sorted(gene_sabs), "reference_count": len(reference), "ddof": 0,
            "reconstructed_mean_from_rounded_TSV": mean,
            "reconstructed_population_sd_from_rounded_TSV": sd,
            "score_export_format": ".8e", "z_export_format": ".4f",
        },
        "plot_standardization": {
            "uses_saved_column": "z_global_nonseed", "recomputes_z": False,
            "overwrites_saved_z": False,
        },
        "independent_z_check_from_rounded_TSV": {
            "rows_checked": checked, "maximum_absolute_difference": max_error,
            "root_mean_squared_difference": math.sqrt(squared_error / checked) if checked else None,
            "absolute_tolerance": 0.001, "rows_beyond_tolerance": beyond_tolerance,
            "scope": "positive-score non-seed rows with a finite saved z",
            "precision_note": "The TSV rounds PPR to .8e and saved z to .4f; original float64 inputs are not read.",
        },
        "class_rules": {
            "chemistry_sabs": sorted(CHEMISTRY_SABS), "clinical_sabs": sorted(CLINICAL_SABS),
            "name_union": "All names in chemistry or clinical SABs, plus all CHEBI-prefixed IDs, from the complete table",
            "exact_case_blacklist_before_lowercase_matching": sorted(NON_DRUG_TERMS),
            "candidate_name_count_before_lowercase_deduplication": len(candidates),
            "unique_normalized_name_count": len(known_names),
            "mapping": "Chemistry SABs are Compounds. Clinical/UNKNOWN nodes matching the name union are also Compounds. HGNC, MSIGDB and GO retain their families. Remaining clinical SAB terms are Clinical concepts. Other SABs are omitted.",
            "interpretation": "This reproduces the historical vocabulary/name rule. It is broader than a curated chemical-entity classification.",
        },
        "class_rule_counts": dict(sorted(rules.items())),
        "eligible_source_vocabulary_counts": dict(sorted(sab_counts.items())),
        "compound_source_vocabulary_counts": dict(sorted(compound_sabs.items())),
        "class_distributions_before_HGNC_sampling": {family: distribution(families[family]) for family in FAMILIES},
        "top_non_gene_entities": tops,
        "HGNC_plot_sampling": {
            "original_rule": "If HGNC count > 3500, keep top 200 by saved z and sample 3000 remaining node IDs using R set.seed(42)",
            "sampling_executed_by_helper": False, "HGNC_gene_names_and_ids_exported": False,
        },
    }


def allowed_json_fields(path: Path, fields: tuple[str, ...]) -> dict:
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    output = {}
    for dotted in fields:
        current = data
        for key in dotted.split("."):
            current = current.get(key) if isinstance(current, dict) else None
        if isinstance(current, (int, float)) and not isinstance(current, bool):
            if math.isfinite(current):
                output[dotted] = current
        elif dotted == "parameters.score_variant" and current in {"degree_norm", "sum", "mean"}:
            output[dotted] = current
        elif dotted == "parameters.null_type" and current in {"membership-rewiring", "seed-shuffle"}:
            output[dotted] = current
    return output


def allowed_command_parameters(path: Path) -> dict:
    if not path.is_file():
        return {}
    tokens = shlex.split(path.read_text(encoding="utf-8"))
    output = {}
    numeric = {"--min-members", "--max-members", "--n-permutations", "--n-cores",
               "--ppr-alpha", "--alpha", "--random-seed"}
    for index, token in enumerate(tokens[:-1]):
        if token in numeric and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", tokens[index + 1]):
            output[token] = float(tokens[index + 1]) if "." in tokens[index + 1] else int(tokens[index + 1])
        elif token == "--null-type" and tokens[index + 1] in {"membership-rewiring", "seed-shuffle"}:
            output[token] = tokens[index + 1]
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bifo-graph", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists; choose a new report path")
    root = args.bifo_graph.resolve()
    node_relative = "results/kf_chd/node_scores.tsv.gz"
    node_path = source_path(root, node_relative)
    config = source_path(root, "config/pipeline_config.yaml")
    if args.output.resolve().is_relative_to(root):
        raise ValueError("Write the review report outside the source analysis repository")
    gene_sabs = read_gene_sabs(config)
    sources = [node_relative, "config/pipeline_config.yaml", "pipeline/score_pathways.py",
               "figures/fig11_multi_entity_strips.R"]
    for cohort in PATHWAY_SHA256:
        sources.extend(f"results/{cohort}/{name}" for name in (
            "pathway_scores_standard.csv", "pathway_metrics_standard.json", "results.json",
            "RUN_PROVENANCE.md", "provenance.yaml", "last_command.txt",
        ))
    records = {relative: source_record(root, relative) for relative in sources}
    pathway_checks = {}
    summaries = {}
    for cohort, expected in PATHWAY_SHA256.items():
        relative = f"results/{cohort}/pathway_scores_standard.csv"
        record = records[relative]
        pathway_checks[cohort] = {**record, "expected_frozen_sha256": expected,
                                  "matches_frozen": record.get("sha256") == expected}
        summaries[cohort] = {
            "pathway_metrics": allowed_json_fields(source_path(root, f"results/{cohort}/pathway_metrics_standard.json"), METRIC_FIELDS),
            "results": allowed_json_fields(source_path(root, f"results/{cohort}/results.json"), RESULT_FIELDS),
            "command_parameters": allowed_command_parameters(source_path(root, f"results/{cohort}/last_command.txt")),
        }
    try:
        head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        head = None
    report = {
        "schema_version": 1, "created_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(), "helper_sha256": sha256(Path(__file__)),
        "scope": "Aggregate review of existing canonical KF-CHD node scores and CHD/NBL pathway source hashes",
        "analysis_repository_head": head,
        "source_definitions": {
            "frozen_commit": FROZEN_COMMIT, "figure_commit": FIGURE_COMMIT,
            "archived_figure_sha256": FIGURE_SHA256, "frozen_exporter_sha256": EXPORTER_SHA256,
            "hpc_figure_matches_archived": records["figures/fig11_multi_entity_strips.R"].get("sha256") == FIGURE_SHA256,
            "hpc_exporter_matches_frozen": records["pipeline/score_pathways.py"].get("sha256") == EXPORTER_SHA256,
        },
        "source_files": list(records.values()), "pathway_export_checks": pathway_checks,
        "all_pathway_exports_match_frozen": all(v["matches_frozen"] for v in pathway_checks.values()),
        "allowlisted_cohort_summaries": summaries,
        "figure11": audit_nodes(node_path, gene_sabs),
        "output_scope": {
            "full_node_table": False, "seed_flags": False, "contributing_seed_lists": False,
            "HGNC_gene_names_or_ids": False, "non_gene_named_top_records_maximum": 17,
            "exact_R_jitter_or_HGNC_sample_reproduced": False,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"Wrote aggregate review evidence to {args.output}")
    print(f"CHD non-seed positive-flow count: {report['figure11']['counts']['subtitle_nonseed_positive_rows']}")
    print(f"Both pathway exports match frozen SHA-256: {report['all_pathway_exports_match_frozen']}")


if __name__ == "__main__":
    main()
