#!/usr/bin/env python3
"""Audit published pathway aggregates from the completed 10K analyses.

Uses the Python standard library. No graph propagation or permutation is run.
Run from any directory with:
    python scripts/verify_10k_results.py

Optional --source-root verifies the original private exports and checks that
every published CSV value is copied exactly from its corresponding source row.
Only aggregate findings and hashes are written to the report.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REPOSITORY = "TaylorResearchLab/bifo-graph"
SOURCE_COMMIT = "0d18047c67d764cde82f47e738f63838eb014f68"
CILIA_ID = "MSIGDB:M39880"
EXCLUDED_ID = "MSIGDB:M27006"
EXPECTED = {
    "kf_chd": {"scored": 1988, "calibrated": 1987, "q05": 92, "q01": 40,
               "minimum_p_ties": 33, "minimum_q_ties": 33},
    "kf_nbl": {"scored": 2056, "calibrated": 2055, "q05": 60, "q01": 0,
               "minimum_p_ties": 8, "minimum_q_ties": 8},
}
SOURCE_SHA256 = {
    "results/kf_chd/pathway_scores_standard.csv":
        "523a4e0d5ff4fd5987fa6e590e69ac83bdc69ac9d551ecdad49dbe99c6ebbe4b",
    "results/kf_nbl/pathway_scores_standard.csv":
        "f61d1ea3438c98e4bbb76606280048584111dbb8f2fb564d9c6ddcbe0454efca",
    "results/kf_chd/pathway_metrics_standard.json":
        "a231b38d16b005f847fa508a415d44b1c280337c034a44803d660a8ee88b8d7e",
    "results/kf_nbl/pathway_metrics_standard.json":
        "08b6d0be92320d7e96bde7fc576957c3970ca9bc6cd0a571529f4460f086bd20",
    "data/cohorts/chd/kf_chd_cilia_reference.txt":
        "edbd3219af6c43e958888ae69ffe96eefa4405df96462bfd09f63b57cf158de7",
    "data/cohorts/nbl/kf_nbl_cilia_reference.txt":
        "edbd3219af6c43e958888ae69ffe96eefa4405df96462bfd09f63b57cf158de7",
}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def truth(value):
    require(value in {"True", "False", "true", "false", "1", "0"},
            f"Unexpected Boolean value {value!r}")
    return value.lower() in {"true", "1"}


def finite(value):
    if value in {"", "nan", "NaN", "NA"}:
        return None
    number = float(value)
    require(math.isfinite(number), f"Nonfinite numeric value {value!r}")
    return number


def close(left, right):
    return math.isclose(left, right, rel_tol=1e-11, abs_tol=1e-13)


def bh_adjust(pvalues):
    """Benjamini-Hochberg adjustment with monotonicity in sorted p order."""
    count = len(pvalues)
    order = sorted(range(count), key=lambda i: pvalues[i])
    adjusted = [0.0] * count
    running = 1.0
    for rank_index in range(count - 1, -1, -1):
        original_index = order[rank_index]
        running = min(running, pvalues[original_index] * count / (rank_index + 1))
        adjusted[original_index] = running
    return adjusted


def verify_sources(directory, manifest, source_root):
    require(manifest["source_repository"] == SOURCE_REPOSITORY,
            "Unexpected source repository")
    require(manifest["source_commit"] == SOURCE_COMMIT, "Unexpected source commit")
    require({r["source_path"] for r in manifest["files"]} == set(SOURCE_SHA256),
            "Source manifest does not contain the six pinned aggregate inputs")
    evidence = []
    for entry in manifest["files"]:
        public_file = directory / entry["path"]
        expected_hash = SOURCE_SHA256[entry["source_path"]]
        require(entry["source_sha256"] == expected_hash,
                f"Source hash differs from frozen record: {entry['source_path']}")
        require(sha256(public_file) == entry["sha256"],
                f"Aggregate hash mismatch: {entry['path']}")
        if source_root is not None:
            original = source_root / entry["source_path"]
            require(sha256(original) == expected_hash,
                    f"Original file hash mismatch: {entry['source_path']}")
            raw = original.read_bytes()
            git_blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            require(git_blob == entry["source_git_blob"],
                    f"Original Git blob mismatch: {entry['source_path']}")
            if public_file.suffix == ".csv":
                originals = {r["concept_id"]: r for r in read_csv(original)}
                public_rows = read_csv(public_file)
                require(len(public_rows) == len(originals), "Aggregate row count changed")
                for row in public_rows:
                    source = originals[row["concept_id"]]
                    require(all(value == source[field] for field, value in row.items()),
                            f"Aggregate value changed for {row['concept_id']}")
            elif public_file.suffix == ".json":
                source = json.loads(original.read_text())
                require(json.loads(public_file.read_text()) ==
                        {key: source[key] for key in ("parameters", "metrics")},
                        f"Aggregate metrics changed: {entry['path']}")
            else:
                require(public_file.read_bytes() == original.read_bytes(),
                        f"Reference file changed: {entry['path']}")
        evidence.append({**entry, "aggregate_hash_verified": True,
                         "original_bytes_verified": source_root is not None})
    return evidence


def verify_cohort(directory, cohort):
    rows = read_csv(directory / f"{cohort}_pathways.csv")
    metadata = json.loads((directory / f"{cohort}_metrics.json").read_text())
    parameters, metrics = metadata["parameters"], metadata["metrics"]
    references = set((directory / f"{cohort}_cilia_reference.txt").read_text().split())
    expected = EXPECTED[cohort]
    require(parameters["n_permutations"] == 10000, f"{cohort}: permutation count")
    require(parameters["null_type"] == "membership-rewiring", f"{cohort}: null type")
    require(parameters["ppr_alpha"] == 0.5 and parameters["random_seed"] == 42,
            f"{cohort}: null parameters")
    require(len(rows) == len({r["concept_id"] for r in rows}),
            f"{cohort}: duplicate pathway identifiers")
    require(len(rows) == expected["scored"] == int(metrics["n_pathways_scored"]),
            f"{cohort}: scored denominator")
    require(references == {r["concept_id"] for r in rows if truth(r["in_chd_set"])},
            f"{cohort}: reference identity mismatch")
    require(len(references) == 17 == int(parameters["n_chd_reference"]),
            f"{cohort}: reference denominator")
    calibrated = []
    exclusions = []
    z_errors = []
    floor = 1 / (parameters["n_permutations"] + 1)
    for row in rows:
        score, mean, sd = (finite(row[k]) for k in ("degree_norm", "null_mean", "null_sd"))
        require(score is not None and mean is not None and sd is not None,
                f"{cohort}: missing score or null moments")
        require(mean > 0 and sd > 0, f"{cohort}: nonpositive null mean or SD")
        ratio = score / mean
        require(close(ratio, finite(row["signal_to_null_mean"])),
                f"{cohort}: inconsistent score-to-null ratio")
        calibration = truth(row["null_calibrated"])
        require(calibration == (ratio <= 10), f"{cohort}: calibration filter mismatch")
        p, q, z = (finite(row[k]) for k in ("empirical_p", "empirical_q", "null_z"))
        if calibration:
            require(p is not None and q is not None and z is not None,
                    f"{cohort}: incomplete calibrated inference")
            require(floor <= p <= 1 and 0 <= q <= 1, f"{cohort}: probability bounds")
            exceedances = p / floor - 1
            require(abs(exceedances - round(exceedances)) < 1e-8,
                    f"{cohort}: p-value off the 10K permutation grid")
            z_errors.append(abs(z - (score - mean) / sd))
            require(close(z, (score - mean) / sd), f"{cohort}: inconsistent null z")
            calibrated.append((row, p, q, z))
        else:
            require(p is None and q is None and z is None,
                    f"{cohort}: inference present for an excluded row")
            exclusions.append({"concept_id": row["concept_id"], "name": row["name"],
                               "member_gene_count": int(row["member_gene_count"]),
                               "score_to_null_mean": ratio})
    require(len(calibrated) == expected["calibrated"] == int(metrics["n_null_calibrated"]),
            f"{cohort}: calibrated denominator")
    require([r["concept_id"] for r in exclusions] == [EXCLUDED_ID],
            f"{cohort}: unexpected calibration exclusion")
    pvalues, qvalues = [r[1] for r in calibrated], [r[2] for r in calibrated]
    recomputed = bh_adjust(pvalues)
    bh_error = max(abs(left - right) for left, right in zip(qvalues, recomputed))
    require(bh_error <= 1e-12, f"{cohort}: BH adjustment mismatch")
    counts = {"q05": sum(q < .05 for q in qvalues), "q01": sum(q < .01 for q in qvalues),
              "minimum_p_ties": pvalues.count(min(pvalues)),
              "minimum_q_ties": qvalues.count(min(qvalues))}
    require(all(counts[key] == expected[key] for key in counts),
            f"{cohort}: threshold or tie counts differ from frozen record")
    require(counts["q05"] == int(metrics["n_significant_q05"]),
            f"{cohort}: significant count differs from metadata")
    cilia = next(r for r in rows if r["concept_id"] == CILIA_ID)
    score, z, p, q = (finite(cilia[key]) for key in
                      ("degree_norm", "null_z", "empirical_p", "empirical_q"))
    score_rank = 1 + sum(finite(r["degree_norm"]) > score for r in rows)
    z_rank = 1 + sum(r[3] > z for r in calibrated)
    require(score_rank == z_rank == 1, f"{cohort}: cilia rank")
    require(p == min(pvalues) == floor and q == min(qvalues), f"{cohort}: cilia p/q")
    return {
        "status": "pass", "parameters": parameters, "scored": len(rows),
        "calibrated": len(calibrated), "reference_pathways": len(references),
        "empirical_p_floor": floor, "empirical_p_floor_fraction": "1/10001",
        "q_below_0_05": counts["q05"], "q_below_0_01": counts["q01"],
        "minimum_p_ties": counts["minimum_p_ties"],
        "minimum_q_ties": counts["minimum_q_ties"],
        "maximum_absolute_bh_error": bh_error, "maximum_absolute_z_error": max(z_errors),
        "calibration_exclusions": exclusions,
        "ciliopathies": {"concept_id": CILIA_ID, "degree_norm": score,
                         "score_rank": score_rank, "null_z": z, "null_z_rank": z_rank,
                         "empirical_p": p, "empirical_q": q},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-directory", type=Path, default=ROOT / "data/frozen_10k")
    parser.add_argument("--source-root", type=Path,
                        help="Optional root containing the pinned original source exports")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "reviews/20261128/10k_numeric_audit.json")
    args = parser.parse_args()
    manifest = json.loads((args.data_directory / "manifest.json").read_text())
    sources = verify_sources(args.data_directory, manifest, args.source_root)
    results = {name: verify_cohort(args.data_directory, name) for name in EXPECTED}
    report = {
        "status": "pass", "source_repository": SOURCE_REPOSITORY,
        "source_commit": SOURCE_COMMIT, "script": "scripts/verify_10k_results.py",
        "script_sha256": sha256(Path(__file__)), "source_files": sources,
        "cohorts": results,
        "scope": "Aggregate arithmetic, provenance and copied values; existing propagation and permutations reused",
        "rank_definition": "One plus the count of strictly greater values; ties retain the minimum rank",
        "calibration_rule": "Observed degree_norm divided by the null mean is at most 10",
        "bh_family": "Finite empirical p-values on rows with null_calibrated=True",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    for name, result in results.items():
        print(f"{name}: PASS; {result['scored']} scored / {result['calibrated']} calibrated; "
              f"cilia score/z ranks 1/1; minimum p/q ties {result['minimum_p_ties']}; "
              f"maximum BH error {result['maximum_absolute_bh_error']:.3g}")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
