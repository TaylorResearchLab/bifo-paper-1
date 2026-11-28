#!/usr/bin/env python3
"""Reproduce C4 pathway-control metrics from preserved aggregate score tables."""

import csv
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/recovered_20261128/controls"


def audit():
    manifest = json.loads((DATA / "manifest.json").read_text())
    for item in manifest["files"]:
        observed = hashlib.sha256((DATA / item["path"]).read_bytes()).hexdigest()
        if observed != item["sha256"]:
            raise ValueError("Source hash mismatch: " + item["path"])
    output = {"source_commit": manifest["source_commit"], "controls": {}}
    expected_sources = {"c4_notch": "MSIGDB:M10189", "c4_mapk": "MSIGDB:M27565"}
    for cohort, source_id in expected_sources.items():
        with (DATA / (cohort + "_pathways.csv")).open() as stream:
            rows = list(csv.DictReader(stream))
        ordered = sorted(rows, key=lambda row: -float(row["degree_norm"]))
        raw_order = sorted(rows, key=lambda row: -float(row["direct_raw"]))
        labels = [row["in_chd_set"] == "True" for row in ordered]
        n_ref = sum(labels)
        p10 = sum(labels[:10]) / 10
        hit_ranks = [rank for rank, hit in enumerate(labels, 1) if hit]
        raw_hit_ranks = [rank for rank, row in enumerate(raw_order, 1) if row["in_chd_set"] == "True"]
        ap = sum(index / rank for index, rank in enumerate(hit_ranks, 1)) / n_ref
        mean_rank = sum(hit_ranks) / n_ref
        raw_mean_rank = sum(raw_hit_ranks) / n_ref
        metrics = json.loads((DATA / (cohort + "_metrics.json")).read_text())["metrics"]
        values = {"n_pathways_scored": len(rows), "n_chd_in_reference": n_ref,
                  "top10_precision": p10, "top10_enrichment_ratio": p10 / (n_ref / len(rows)),
                  "mean_rank_chd_cond": mean_rank, "mean_rank_chd_raw": raw_mean_rank,
                  "rank_improvement_cond_vs_raw": raw_mean_rank - mean_rank}
        for key, value in values.items():
            if not math.isclose(value, metrics[key], rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(cohort + " metric mismatch: " + key)
        source_rank = next(rank for rank, row in enumerate(ordered, 1) if row["concept_id"] == source_id)
        if source_rank != 1 or len(rows) != 550 or len({row["concept_id"] for row in rows}) != 550:
            raise ValueError(cohort + " source rank or pathway universe mismatch")
        output["controls"][cohort] = {**values, "average_precision": ap, "source_pathway_rank": source_rank}
    output["rank_comparison_definition"] = "Raw direct PPR ranks minus conditioned degree-normalized ranks. This comparison combines conditioning and normalization."
    output["status"] = "passed"
    return output


if __name__ == "__main__":
    result = audit()
    target = ROOT / "reviews/20261128/controls_audit.json"
    target.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result, indent=2))
