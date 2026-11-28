#!/usr/bin/env python3
"""Verify archived CHD sensitivity aggregates without rerunning analyses.

Uses the Python standard library. Checks source hashes, all 20 stored cells,
CSV/JSON agreement and the canonical cell against frozen CHD aggregates.
"""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/recovered_20261128/sensitivity"
FROZEN = ROOT / "data/frozen_10k"
COMMIT = "e36bf7d18e4dcd00ed3d73b7a9ca4b8e7294285c"
EXPECTED = {
    "sweep_summary.json": (
        "8ec39a51dc32d14c8c938fb0b7b724f2caa42fd6",
        "60b702e0187bafad957036a12fd1827821cb8878968aada73ccdab05baa38444",
        4178,
    ),
    "sweep_summary.csv": (
        "26b56004a4cc3aad21a4381af80d994c8308bb21",
        "e9491b7686a30e6776c6db17aafe9aa2341b03c2f0006b6a19dc78a81c6b5d4e",
        3072,
    ),
}
COUNTS = {1: (1729, 1725), 2: (1916, 1915), 3: (1988, 1987), 4: (2014, 2013)}
MATRIX_COLUMNS = {
    "rank": "wp_cilio_rank",
    "nullz": "wp_cilio_null_z",
    "spearman": "top50_spearman",
    "q": "wp_cilio_q",
    "median_rank_shift_calibrated": "median_rank_shift_calibrated",
    "q05_jaccard": "q05_jaccard",
    "mean_cilia_ref_rank": "mean_cilia_ref_rank",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def verify():
    manifest = json.loads((DATA / "manifest.json").read_text())
    require(manifest["source_repository"] == "TaylorResearchLab/bifo-graph", "Source repository")
    require(manifest["source_commit"] == COMMIT, "Source commit")
    records = {record["path"]: record for record in manifest["files"]}
    for name, (git_blob, digest, size) in EXPECTED.items():
        raw = (DATA / name).read_bytes()
        actual_blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        require(len(raw) == size, name + " byte count")
        require(hashlib.sha256(raw).hexdigest() == digest, name + " SHA256")
        require(actual_blob == git_blob, name + " Git blob")
        require(records[name]["sha256"] == digest, name + " manifest SHA256")
        require(records[name]["git_blob"] == git_blob, name + " manifest Git blob")
        require(records[name]["source_path"] == "figures/sensitivity/" + name, name + " source path")
        require(records[name]["hpc_observation"]["bytes"] == size, name + " observed HPC byte count")
    json_observation = records["sweep_summary.json"]["hpc_observation"]
    csv_observation = records["sweep_summary.csv"]["hpc_observation"]
    require(json_observation["sha256"] == EXPECTED["sweep_summary.json"][1], "Observed HPC JSON hash")
    require(json_observation["content_status"] == "hashed", "HPC JSON content status")
    require("sha256" not in csv_observation, "HPC CSV has only observed metadata")
    require(csv_observation["content_status"] == "metadata_only_total_read_limit", "HPC CSV content status")

    summary = json.loads((DATA / "sweep_summary.json").read_text())
    rows = read_csv(DATA / "sweep_summary.csv")
    require(summary["n_cells_present"] == summary["n_cells_total"] == 20, "Summary cell count")
    require(summary["n_cells_missing"] == 0 and summary["missing_cells"] == [], "Missing cells")
    require(summary["maf_tiers"] == [1e-5, 1e-4, 1e-3, 1e-2], "MAF thresholds")
    require(summary["alpha_vals"] == [0.15, 0.3, 0.5, 0.7, 0.85], "Restart probabilities")
    require(summary["canonical_cell"] == {"m_idx": 3, "a_idx": 3}, "Canonical cell")
    require(summary["n_cilia_ref_cuis"] == 17, "Reference count")
    expected_cells = {"M%d_A%d" % (m, a) for m in range(1, 5) for a in range(1, 6)}
    require(len(rows) == 20 and {row["cell"] for row in rows} == expected_cells, "Unique CSV grid cells")
    for matrix in MATRIX_COLUMNS:
        values = summary["matrices"][matrix]
        require(len(values) == 4 and all(len(row) == 5 for row in values), matrix + " dimensions")
    for row in rows:
        m, a = int(row["m_idx"]), int(row["a_idx"])
        require(row["cell"] == "M%d_A%d" % (m, a), "Cell indices")
        require(float(row["maf"]) == summary["maf_tiers"][m - 1], "Cell MAF")
        require(float(row["alpha"]) == summary["alpha_vals"][a - 1], "Cell restart probability")
        for matrix, column in MATRIX_COLUMNS.items():
            value = float(row[column])
            require(math.isfinite(value), row["cell"] + " finite " + column)
            require(value == summary["matrices"][matrix][m - 1][a - 1], row["cell"] + " CSV/JSON " + column)
        require(int(row["wp_cilio_rank"]) == 1, row["cell"] + " stored ciliopathy rank")
        require(0 <= float(row["wp_cilio_q"]) <= 1, row["cell"] + " q range")
        require(int(row["n_cilia_ref_present"]) == 17, row["cell"] + " reference count")
        require((int(row["n_pathways_in_cell"]), int(row["n_calibrated"])) == COUNTS[m], row["cell"] + " pathway counts")

    frozen_manifest = json.loads((FROZEN / "manifest.json").read_text())
    frozen_records = {record["path"]: record for record in frozen_manifest["files"]}
    for name in ("kf_chd_metrics.json", "kf_chd_pathways.csv"):
        require(sha256(FROZEN / name) == frozen_records[name]["sha256"], name + " aggregate SHA256")
    frozen = json.loads((FROZEN / "kf_chd_metrics.json").read_text())
    pathways = read_csv(FROZEN / "kf_chd_pathways.csv")
    cilia = [row for row in pathways if row["name"] == "WP_CILIOPATHIES"]
    require(len(cilia) == 1, "Unique canonical ciliopathy row")
    cilia = cilia[0]
    score_rank = 1 + sum(float(row["degree_norm"]) > float(cilia["degree_norm"]) for row in pathways)
    canonical = next(row for row in rows if row["cell"] == "M3_A3")
    metrics, parameters = frozen["metrics"], frozen["parameters"]
    canonical_pairs = {
        "restart_probability": (float(canonical["alpha"]), parameters["ppr_alpha"]),
        "scored_pathways": (int(canonical["n_pathways_in_cell"]), metrics["n_pathways_scored"]),
        "calibrated_pathways": (int(canonical["n_calibrated"]), metrics["n_null_calibrated"]),
        "eligible_reference_pathways": (int(canonical["n_cilia_ref_present"]), metrics["n_chd_in_reference"]),
        "mean_cilia_reference_rank": (float(canonical["mean_cilia_ref_rank"]), metrics["mean_rank_chd_cond"]),
        "ciliopathy_score_rank": (int(canonical["wp_cilio_rank"]), score_rank),
        "ciliopathy_null_z": (float(canonical["wp_cilio_null_z"]), float(cilia["null_z"])),
        "ciliopathy_q": (float(canonical["wp_cilio_q"]), float(cilia["empirical_q"])),
    }
    comparisons = {}
    for name, (stored, reference) in canonical_pairs.items():
        require(math.isclose(stored, reference, rel_tol=0, abs_tol=1e-12), "Canonical " + name)
        comparisons[name] = {"summary": stored, "frozen_chd": reference, "absolute_difference": abs(stored - reference)}
    require(len(pathways) == int(metrics["n_pathways_scored"]), "Frozen CSV/JSON scored count")
    require(sum(row["null_calibrated"] == "True" for row in pathways) == int(metrics["n_null_calibrated"]), "Frozen CSV/JSON filter count")
    require(parameters["n_permutations"] == metrics["n_permutations_run"] == 10000, "Frozen canonical permutations")

    by_maf = []
    for m in range(1, 5):
        group = [row for row in rows if int(row["m_idx"]) == m]
        zs = [float(row["wp_cilio_null_z"]) for row in group]
        qs = [float(row["wp_cilio_q"]) for row in group]
        by_maf.append({
            "maf_tier": "M%d" % m, "maf_maximum": summary["maf_tiers"][m - 1],
            "n_cells": len(group), "scored_pathways": COUNTS[m][0],
            "calibrated_pathways": COUNTS[m][1], "eligible_references": 17,
            "ciliopathy_rank_values": sorted({int(row["wp_cilio_rank"]) for row in group}),
            "null_z_min": min(zs), "null_z_max": max(zs), "null_z_range": max(zs) - min(zs),
            "q_min": min(qs), "q_max": max(qs),
        })
    all_z = [float(row["wp_cilio_null_z"]) for row in rows]
    return {
        "status": "passed", "scope": "Archived aggregate consistency and canonical CHD comparison",
        "source_repository": manifest["source_repository"], "source_commit": COMMIT,
        "input_sha256": {name: EXPECTED[name][1] for name in EXPECTED},
        "manifest_sha256": sha256(DATA / "manifest.json"), "script_sha256": sha256(Path(__file__)),
        "frozen_chd_aggregate_sha256": {name: frozen_records[name]["sha256"] for name in ("kf_chd_metrics.json", "kf_chd_pathways.csv")},
        "hpc_inventory_sha256": manifest["hpc_inventory"]["sha256"],
        "hpc_json_comparison": "exact_sha256_match", "hpc_csv_comparison": "file_size_match_only",
        "n_unique_cells": len(rows), "all_stored_ciliopathy_ranks_equal_one": True,
        "all_shared_csv_json_values_equal": True, "null_z_min": min(all_z), "null_z_max": max(all_z),
        "by_maf": by_maf, "canonical_absolute_tolerance": 1e-12, "canonical_comparisons": comparisons,
        "remaining_source_requirements": [
            "Per-cell pathway exports for independent reranking and BH verification",
            "Per-cell seed counts, input hashes, configuration and run commands",
            "Per-cell permutation counts, random seed and null-model provenance",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "reviews/20261128/sensitivity_audit.json")
    args = parser.parse_args()
    result = verify()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print("PASS: 20 archived sensitivity cells, CSV/JSON agreement and canonical CHD comparison")
    print(args.output)


if __name__ == "__main__":
    main()
