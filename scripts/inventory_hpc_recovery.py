#!/usr/bin/env python3
"""Locate completed BIFO analyses and summarize selected aggregate fields.

Uses Python 3.8+ and the standard library. Source files are read in place.
The only write is the requested new JSON report. No analysis is executed.
"""

import argparse
import csv
import fnmatch
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import re
import subprocess
from datetime import datetime, timezone


DEFAULT_ROOT = "/mnt/isilon/taylor_lab/data/projects/BIFO_2026"
SKIP_DIRS = {
    ".git", ".cache", ".venv", "venv", "envs", "node_modules", "__pycache__",
    "site-packages", ".snakemake", "patients", "patient_runs", "per_patient",
    "individual_genomes", "single_patient", "single_patients",
}
PATTERNS = {
    "pathway_scores*.csv", "pathway_scores*.json", "pathway_metrics*.json",
    "results.json", "results_full.json", "results_ablation.json", "results_mech.json",
    "*resampling*summary*.json", "*resampling*results*.csv",
    "*baseline*comparison*.csv", "*baseline*comparison*.json",
    "*fisher*summary*.json", "*fisher*.csv", "method_comparison*.csv",
    "method_comparison*.json", "sweep_summary.*", "substrate_status.txt",
    "node_scores.tsv.gz", "*extended*context*.csv", "*extended*context*.tsv",
    "*gene*overlap*.json", "*gene*overlap*.csv", "*shared*gene*.json",
    "run_provenance.md", "last_command.txt", "*provenance*.json",
    "*provenance*.yaml", "*provenance*.yml", "*manifest*.json",
    "*manifest*.yaml", "*manifest*.yml", "pipeline_config*.yaml",
    "pipeline_config*.yml", "bifo_mapping*.yaml", "*score_pathways*.log",
    "*nodes_extended.csv", "*edges_all.csv", "*seed_cuis.txt",
    "*cilia_reference.txt", "*reference_pathways*.txt",
    "*environment*.yml", "*requirements*.txt", "conda_explicit*.txt",
    "*curated_nodes.csv", "*edges_raw.csv", "*pathway_membership_edges.csv",
    "edges_merged*.csv", "*kept_edges.csv", "*pathway_reference.txt",
    "*seed_nodes.txt", "*heldout_nodes.txt", "results*_scores_*.npy",
    "results*_node_index.json",
}
CONTAINERS = {
    "parameters", "metrics", "counts", "summary", "graph", "full_graph",
    "primary_run", "original_split", "full_cohort", "bifo", "seed_fisher",
    "fisher", "pathway_metrics", "gene_recovery", "results", "reference_metrics",
    "graph_stats",
}
NUMERIC_FIELDS = {
    "ppr_alpha", "alpha", "restart_probability", "random_seed", "n_permutations",
    "n_permutations_run", "n_seeds_provided", "n_seeds_effective", "n_effective_seeds",
    "n_chd_reference", "n_chd_in_reference", "n_pathways_scored", "n_pathways",
    "n_null_calibrated", "n_null_degenerate", "null_universe_size", "n_nodes", "n_edges",
    "n_seeds", "n_heldout", "n_reference", "n_reference_pathways", "n_splits",
    "n_bootstraps", "n_repeats", "n_runs", "seed_size", "n_total_genes",
    "n_background", "background_size", "n_input_symbols", "n_eligible_symbols",
    "n_tested_pathways", "n_significant_q05", "n_significant_q10", "min_pathway_size",
    "max_pathway_size", "min_members", "max_members", "background_chd_rate",
    "top10_precision", "top10_enrichment_ratio", "top20_precision",
    "top20_enrichment_ratio", "top50_precision", "top50_enrichment_ratio",
    "mean_rank_chd_cond", "mean_rank_chd_raw", "rank_improvement_cond_vs_raw",
    "precision_at_10", "precision_at_20", "p10", "ap", "auprc", "average_precision",
    "pathway_universe", "reference_size", "chd_reference", "n_boots", "n_splits_total",
    "n_splits_run", "background_rate", "bifo_p10", "bifo_p20", "bifo_ap", "sf_p10",
    "sf_ap", "bifo_enrich10", "bifo_ndcg10", "bifo_mean_rank", "rank_improvement",
    "gene_auprc", "n_background_genes", "n_pathways_tested", "n_seeds_input",
    "n_seeds_used", "n_seeds_dropped_no_pathway", "min_size", "max_size",
    "n_q_lt_001", "n_q_lt_01", "n_q_lt_05", "wp_ciliopathies_n_pathway",
    "wp_ciliopathies_n_seeds_in_pathway", "wp_ciliopathies_odds_ratio",
    "wp_ciliopathies_p_value", "wp_ciliopathies_q_value", "wp_ciliopathies_rank",
    "raw_concept_edges", "conditioned_propagating_edges",
}
ENUM_FIELDS = {
    "null_type": {"membership-rewiring", "degree-rewiring", "seed-permutation", "none"},
    "score_variant": {"degree_norm", "direct", "raw", "member_mean"},
    "cohort": {"kf_chd", "kf_nbl", "chd", "nbl", "CHD", "NBL", "KF-CHD", "KF-NBL"},
    "maf_tier": {"M1", "M2", "M3", "M4"},
}
CSV_FIELDS = NUMERIC_FIELDS | {
    "concept_id", "pathway_id", "name", "sab", "degree_norm", "member_gene_count",
    "in_chd_set", "null_calibrated", "empirical_p", "empirical_q", "null_z",
    "null_mean", "null_sd", "p_value", "q_value", "odds_ratio", "n", "N", "k", "K",
    "n_seeds_in_pathway", "n_pathway", "bifo_rank", "fisher_rank", "maf", "cell_id",
    "seed_size", "boot_id", "bifo_p10", "sf_p10", "bifo_ap", "sf_ap",
}


def utc_time(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat()


def within(path, parent):
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def candidate(name):
    lower = name.lower()
    return any(fnmatch.fnmatchcase(lower, p) for p in PATTERNS) or (
        lower.endswith((".zip", ".tar", ".tgz", ".tar.gz"))
        and any(x in lower for x in ("bifo", "benchmark", "chd", "nbl", "sweep", "results"))
    )


def topics(path):
    value = str(path).lower()
    found = []
    for topic, terms in (
        ("benchmark", ("benchmark",)),
        ("fisher", ("fisher", "baseline_comparison", "method_comparison")),
        ("sensitivity", ("sweep", "sensitivity", "cell_m", "substrate_m")),
        ("extended_context", ("node_scores", "extended_context")),
        ("kf_chd", ("kf_chd", "kf-chd")),
        ("kf_nbl", ("kf_nbl", "kf-nbl", "neuroblastoma")),
    ):
        if any(term in value for term in terms):
            found.append(topic)
    return found


def scalars(document, prefix="", depth=0):
    selected = {}
    if not isinstance(document, dict) or depth > 5:
        return selected
    for key, value in document.items():
        field = prefix + key
        if key in NUMERIC_FIELDS and isinstance(value, (int, float)) and not isinstance(value, bool):
            if math.isfinite(value):
                selected[field] = value
        elif key in ENUM_FIELDS and isinstance(value, str) and value in ENUM_FIELDS[key]:
            selected[field] = value
        elif key in CONTAINERS and isinstance(value, dict):
            selected.update(scalars(value, field + ".", depth + 1))
    return selected


def inspect_small_file(path, raw):
    details = {}
    if path.suffix.lower() == ".json":
        fields = scalars(json.loads(raw))
        if fields:
            details["aggregate_fields"] = fields
        count = fields.get("metrics.n_pathways_scored")
        reference = fields.get("metrics.n_chd_in_reference")
        if count is not None and reference is not None:
            details["scored_and_eligible_reference_counts"] = [count, reference]
    elif path.suffix.lower() in {".csv", ".tsv"} and path.name.lower().startswith(
        ("pathway_scores", "baseline_comparison", "method_comparison", "sweep_summary",
         "resampling_results", "chd_resampling_results")
    ):
        stream = io.StringIO(raw.decode("utf-8-sig"), newline="")
        reader = csv.DictReader(stream, delimiter="\t" if path.suffix.lower() == ".tsv" else ",")
        header = reader.fieldnames or []
        known = [name for name in header if name in CSV_FIELDS]
        if known:
            row_count = reference_count = calibrated_count = 0
            for row in reader:
                row_count += 1
                reference_count += str(row.get("in_chd_set", "")).lower() in {"true", "1"}
                calibrated_count += str(row.get("null_calibrated", "")).lower() in {"true", "1"}
            details["recognized_columns"] = known
            details["data_rows"] = row_count
            if "in_chd_set" in header:
                details["eligible_reference_rows"] = reference_count
            if "null_calibrated" in header:
                details["null_filter_passing_rows"] = calibrated_count
    return details


def git_head(path):
    try:
        run = subprocess.run(["git", "-C", str(path), "rev-parse", "--verify", "HEAD"],
                             capture_output=True, text=True, timeout=5,
                             env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
        value = run.stdout.strip()
        return value if run.returncode == 0 and re.fullmatch(r"[0-9a-f]{40,64}", value) else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, nargs="+", default=[Path(DEFAULT_ROOT)])
    parser.add_argument("--output", type=Path, required=True, help="New JSON report path")
    parser.add_argument("--max-depth", type=int, default=10)
    parser.add_argument("--max-directories", type=int, default=10000)
    parser.add_argument("--max-files", type=int, default=200000)
    parser.add_argument("--max-candidates", type=int, default=3000)
    parser.add_argument("--max-file-mib", type=int, default=8)
    parser.add_argument("--max-read-mib", type=int, default=128)
    args = parser.parse_args()
    if any(getattr(args, name) < 1 for name in (
        "max_depth", "max_directories", "max_files", "max_candidates", "max_file_mib", "max_read_mib"
    )):
        parser.error("Search and read limits must be positive")
    output = args.output.expanduser().absolute()
    if output.exists():
        parser.error("Choose a new output path; this report already exists")
    roots = list(dict.fromkeys(path.expanduser().resolve() for path in args.root))
    if not any(root.is_dir() for root in roots):
        parser.error("None of the supplied root directories exists")
    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python_version": platform.python_version(),
        "scope": "File discovery and selected aggregate fields; source files remain in place",
        "roots": [{"path": str(root), "exists": root.is_dir()} for root in roots],
        "limits": {key: value for key, value in vars(args).items() if key.startswith("max_")},
        "repositories": [], "directory_symlinks": [], "files": [], "errors": [],
        "limits_reached": [], "directories_visited": 0, "files_examined": 0,
    }

    def error(path, exception):
        if len(report["errors"]) < 100:
            report["errors"].append({"path": str(path), "error_type": type(exception).__name__})

    stop = False
    seen = set()
    for root in roots:
        if not root.is_dir() or stop:
            continue
        for current, dirs, files in os.walk(root, followlinks=False,
                                            onerror=lambda e: error(e.filename, e)):
            parent = Path(current)
            if parent in seen:
                dirs[:] = []
                continue
            seen.add(parent)
            report["directories_visited"] += 1
            if report["directories_visited"] > args.max_directories:
                report["limits_reached"].append("max_directories")
                stop = True
                break
            if ".git" in dirs or ".git" in files:
                report["repositories"].append({"path": str(parent), "head": git_head(parent)})
            children = []
            for name in sorted(dirs):
                path = parent / name
                if name.lower() in SKIP_DIRS or name.startswith("recovery_inventory."):
                    continue
                if path.is_symlink():
                    try:
                        report["directory_symlinks"].append({"path": str(path), "target": os.readlink(path)})
                    except OSError as exc:
                        error(path, exc)
                elif len(path.relative_to(root).parts) <= args.max_depth:
                    children.append(name)
                else:
                    if "max_depth" not in report["limits_reached"]:
                        report["limits_reached"].append("max_depth")
            priority = {"bifo-graph": 0, "results": 1, "runs": 2}
            dirs[:] = sorted(children, key=lambda name: (priority.get(name, 3), name))
            for name in sorted(files):
                report["files_examined"] += 1
                if report["files_examined"] > args.max_files:
                    report["limits_reached"].append("max_files")
                    stop = True
                    break
                path = parent / name
                if path == output or not candidate(name):
                    continue
                if len(report["files"]) >= args.max_candidates:
                    report["limits_reached"].append("max_candidates")
                    stop = True
                    break
                try:
                    stat = path.lstat()
                    item = {"path": str(path), "bytes": stat.st_size,
                            "mtime_utc": utc_time(stat.st_mtime), "topics": topics(path)}
                    if path.is_symlink():
                        item["symlink_target"] = os.readlink(path)
                    report["files"].append(item)
                except OSError as exc:
                    error(path, exc)
            if stop:
                break

    read_bytes = 0
    # Small JSON summaries are read first so large score exports cannot exhaust their budget.
    for item in sorted(report["files"], key=lambda row: (not row["path"].endswith(".json"), row["path"])):
        path = Path(item["path"])
        try:
            resolved = path.resolve()
            if not any(within(resolved, root) for root in roots):
                item["content_status"] = "symlink_outside_roots"
                continue
            before = path.stat()
            if not path.is_file():
                item["content_status"] = "not_regular_file"
                continue
            item["target_bytes"] = before.st_size
            if before.st_size > args.max_file_mib * 1024**2:
                item["content_status"] = "metadata_only_file_limit"
                continue
            if read_bytes + before.st_size + 1 > args.max_read_mib * 1024**2:
                item["content_status"] = "metadata_only_total_read_limit"
                continue
            with path.open("rb") as stream:
                raw = stream.read(before.st_size + 1)
            read_bytes += len(raw)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns, before.st_ino) != (
                after.st_size, after.st_mtime_ns, after.st_ino
            ) or len(raw) != before.st_size:
                item["content_status"] = "changed_during_read"
                continue
            item["sha256"] = hashlib.sha256(raw).hexdigest()
            item["content_status"] = "hashed"
            try:
                item.update(inspect_small_file(path, raw))
            except (ValueError, UnicodeError, csv.Error, RecursionError) as exc:
                item["summary_status"] = type(exc).__name__
        except (OSError, RuntimeError) as exc:
            item["content_status"] = type(exc).__name__
            error(path, exc)
    report["bytes_read"] = read_bytes
    report["files"].sort(key=lambda row: row["path"])
    report["search_complete_within_scope"] = (
        not report["limits_reached"] and not report["errors"]
        and all(item["exists"] for item in report["roots"])
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print("Candidate files: {}".format(len(report["files"])))
    print("Directories inspected: {}".format(report["directories_visited"]))
    print("Report: {}".format(output))
    print("Upload this JSON report for comparison with the manuscript recovery record.")
    if report["limits_reached"] or report["errors"]:
        print("The report records search limits or unreadable paths for a targeted follow-up.")


if __name__ == "__main__":
    main()
