#!/usr/bin/env python3
"""Reproduce curated ST1-ST2 and cohort ST3-ST5 from completed outputs.

Run `python scripts/generate_supp_tables.py --update-supplement` from the
manuscript repository. First import accepts `--import-frozen /path/to/bifo-graph`.
The import retains numeric CSV strings and records source SHA-256 hashes.
It includes pathway aggregates and excludes contributing seed identifiers.
This script reads completed outputs. It does not run propagation/permutations.
The curated tables use the separately recovered historical 550-pathway run.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REPO = "TaylorResearchLab/bifo-graph"
SOURCE_COMMIT = "0d18047c67d764cde82f47e738f63838eb014f68"
COHORTS = {"kf_chd": "KF-CHD", "kf_nbl": "KF-NBL"}
FIELDS = ["concept_id", "name", "sab", "degree_norm", "member_gene_count",
          "degree_flag", "in_chd_set", "empirical_p", "empirical_q", "null_mean",
          "null_sd", "null_z", "null_calibrated", "signal_to_null_mean"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def truth(value):
    if value not in {"True", "False", "true", "false", "1", "0"}:
        raise ValueError(f"Unexpected Boolean value {value!r}")
    return value.lower() in {"true", "1"}


def import_frozen(source, destination):
    existing_manifest = destination / "manifest.json"
    if existing_manifest.exists():
        expected = json.loads(existing_manifest.read_text())
        if expected["source_commit"] != SOURCE_COMMIT:
            raise ValueError("Existing input manifest refers to another source commit")
        for entry in expected["files"]:
            if sha256(source / entry["source_path"]) != entry["source_sha256"]:
                raise ValueError(f"Original source hash mismatch: {entry['source_path']}")
    destination.mkdir(parents=True, exist_ok=True)
    manifest = {"source_repository": SOURCE_REPO, "source_commit": SOURCE_COMMIT,
                "description": "Pathway aggregates from completed 10,000-permutation analyses", "files": []}
    for cohort in COHORTS:
        score_rel = f"results/{cohort}/pathway_scores_standard.csv"
        metrics_rel = f"results/{cohort}/pathway_metrics_standard.json"
        short = cohort.removeprefix("kf_")
        ref_rel = f"data/cohorts/{short}/{cohort}_cilia_reference.txt"
        score_path = destination / f"{cohort}_pathways.csv"
        write_csv(score_path, FIELDS, [{f: r[f] for f in FIELDS} for r in read_csv(source / score_rel)])
        metrics_path = destination / f"{cohort}_metrics.json"
        original = json.loads((source / metrics_rel).read_text())
        metrics_path.write_text(json.dumps({k: original[k] for k in ("parameters", "metrics")},
                                          indent=2, sort_keys=True) + "\n")
        ref_path = destination / f"{cohort}_cilia_reference.txt"
        ref_path.write_bytes((source / ref_rel).read_bytes())
        for rel, output in [(score_rel, score_path), (metrics_rel, metrics_path), (ref_rel, ref_path)]:
            source_bytes = (source / rel).read_bytes()
            git_header = f"blob {len(source_bytes)}\0".encode()
            manifest["files"].append({"path": output.name, "sha256": sha256(output),
                "source_path": rel, "source_sha256": sha256(source / rel),
                "source_git_blob": hashlib.sha1(git_header + source_bytes).hexdigest(),
                "source_url": f"https://github.com/{SOURCE_REPO}/blob/{SOURCE_COMMIT}/{rel}"})
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


def minimum_ranks(rows, field):
    return {float(r[field]): i for i, r in reversed(list(enumerate(rows, 1)))}


def load_cohort(data, name):
    rows = read_csv(data / f"{name}_pathways.csv")
    meta = json.loads((data / f"{name}_metrics.json").read_text())
    refs = set((data / f"{name}_cilia_reference.txt").read_text().split())
    params, metrics = meta["parameters"], meta["metrics"]
    if params["n_permutations"] != 10000:
        raise ValueError(f"{name}: expected the 10,000-permutation export")
    if len(rows) != int(metrics["n_pathways_scored"]):
        raise ValueError(f"{name}: score/metrics row count mismatch")
    if len({r["concept_id"] for r in rows}) != len(rows):
        raise ValueError(f"{name}: duplicate pathway identifiers")
    if refs != {r["concept_id"] for r in rows if truth(r["in_chd_set"])}:
        raise ValueError(f"{name}: reference membership mismatch")
    if len(refs) != int(params["n_chd_reference"]):
        raise ValueError(f"{name}: reference count mismatch")
    rows.sort(key=lambda r: (-float(r["degree_norm"]), r["concept_id"]))
    cal = [r for r in rows if truth(r["null_calibrated"])]
    if len(cal) != int(metrics["n_null_calibrated"]):
        raise ValueError(f"{name}: calibration count mismatch")
    score_rank = minimum_ranks(rows, "degree_norm")
    cal_rank = minimum_ranks(cal, "degree_norm")
    z_order = sorted(cal, key=lambda r: (-float(r["null_z"]), r["concept_id"]))
    z_rank = minimum_ranks(z_order, "null_z")
    for r in rows:
        r["score_rank"] = score_rank[float(r["degree_norm"])]
        r["calibrated_score_rank"] = cal_rank[float(r["degree_norm"])] if truth(r["null_calibrated"]) else ""
        r["null_z_rank"] = z_rank[float(r["null_z"])] if truth(r["null_calibrated"]) else ""
    return {"label": COHORTS[name], "rows": rows, "calibrated": cal,
            "references": refs, "parameters": params, "metrics": metrics}


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    out.extend("| " + " | ".join(str(x) for x in row) + " |" for row in rows)
    return "\n".join(out)


def number(value, places=2):
    return f"{float(value):.{places}f}" if value and math.isfinite(float(value)) else "NA"


def probability(value):
    if not value or not math.isfinite(float(value)):
        return "NA"
    return f"{float(value):.3e}" if float(value) < .001 else f"{float(value):.5f}"


def render_benchmark_tables():
    data = ROOT / "data/recovered_20261128/benchmark"
    manifest = json.loads((data / "manifest.json").read_text())
    required = {f"cbb86aa_scores_{arm}.csv" for arm in ("full", "ablation", "mech")}
    required.add("cbb86aa_baseline_ranks.csv")
    recorded = {item["file"]: item for item in manifest["derived_files"]}
    for name in required:
        if sha256(data / name) != recorded[name]["sha256"]:
            raise ValueError("Recovered benchmark hash mismatch: " + name)
    lines = ["### ST1: Top-10 ranked pathways per propagation arm, curated CHD benchmark", "",
        "These tables reproduce the historical primary experiment at analysis commit "
        "`cbb86aa0ca84a805052301d3039423229f2840b6`. Its scoring universe contains 550 pathways "
        "and 18 eligible CHD references. Membership sizes range from 8 to 300. The separate "
        "563-pathway exhaustive analysis uses a broader membership filter. "
        "Scores are conditioned direct PPR divided by the square root of member count. "
        "Equal scores retain the source node order. A check mark identifies a reference pathway.", ""]
    for arm, label in (("full", "BIFO-PPR full arm"), ("ablation", "Raw-input ablation")):
        rows = read_csv(data / f"cbb86aa_scores_{arm}.csv")
        if len(rows) != 550 or sum(truth(row["in_chd_set"]) for row in rows) != 18:
            raise ValueError("Historical primary universe mismatch: " + arm)
        rows.sort(key=lambda row: (-float(row["degree_norm"]), int(row["source_order"])))
        rendered = [[rank, row["name"], row["sab"], f"{float(row['degree_norm']):.4e}",
                     row["member_gene_count"], "✓" if truth(row["in_chd_set"]) else ""]
                    for rank, row in enumerate(rows[:10], 1)]
        lines.extend([f"**{label}**", "", table(["Rank", "Pathway", "SAB", "degree_norm", "Members", "Ref."], rendered), ""])
    mech = read_csv(data / "cbb86aa_scores_mech.csv")
    if len(mech) != 550 or any(float(row["degree_norm"]) != 0 or float(row["direct"]) != 0 for row in mech):
        raise ValueError("Mechanistic zero-score result differs from the recovered export")
    lines.extend(["**Mechanistic arm**", "",
        "All 550 direct and degree-normalized pathway scores equal zero. Ranking metrics are unevaluable "
        "because every pathway is tied. The raw-input ablation retains 1,106 Pathway Contribution edges "
        "compared with 43,698 in the full arm.", "",
        "### ST2: Recovered primary benchmark method rankings", "",
        "The following top-20 rankings use the same 550-pathway historical universe with 18 eligible references. "
        "The score column contains the recorded degree-weighted overlap, preranked enrichment score or "
        "degree-normalized pathway score for the indicated method. Complete aggregate rankings and source "
        "hashes are in `data/recovered_20261128/benchmark`.", "",
        "The earlier standalone Fisher output uses an inconsistent query and background. Its previous tables "
        "are preserved in `archive/supplementary_benchmark_before_recovery_20261128.md`. A valid matched "
        "Fisher comparison requires a background that includes eligible query genes. Section SM3 describes "
        "the separately implemented resampling and external Fisher comparisons.", ""])
    baseline = read_csv(data / "cbb86aa_baseline_ranks.csv")
    for method, label in (("degree_overlap", "Degree-weighted seed overlap"),
                          ("raw_ppr_gsea", "Preranked enrichment of raw PPR gene scores"),
                          ("cond_ppr_gsea", "Preranked enrichment of conditioned PPR gene scores"),
                          ("bifo_full", "BIFO-PPR degree-normalized pathway score")):
        rows = sorted((row for row in baseline if row["method"] == method), key=lambda row: int(row["rank"]))
        if len(rows) != 550 or [int(row["rank"]) for row in rows] != list(range(1, 551)):
            raise ValueError("Incomplete historical baseline ordering: " + method)
        rendered = [[row["rank"], row["name"], row["sab"], f"{float(row['stat']):.6g}",
                     row["pathway_size"] or "NA", "✓" if truth(row["in_chd_set"]) else ""] for row in rows[:20]]
        lines.extend([f"**{label}**", "", table(["Rank", "Pathway", "SAB", "Recorded score", "Members", "Ref."], rendered), ""])
    return "\n".join(lines)


def render_st3(cohorts):
    lines = ["### ST3: Top 20 pathways by BIFO-PPR score in the KF cohorts", "",
        "Pathways are ordered by descending degree_norm in the complete scored universe. "
        "The calibration rank uses the same score ordering after applying the recorded null_calibrated flag. "
        "The rewiring null used 10,000 permutations. BH adjustment used the calibrated pathways within each cohort. "
        "The minimum empirical p-value is 1/10,001. Equal q-values retain their ties. "
        "A check mark identifies a member of the frozen 17-pathway cilia reference.", "",
        "Earlier enrichment-method tables are preserved in the repository archive. "
        "Their source reconciliation is described in ST5.", ""]
    for cohort in cohorts.values():
        lines.extend([f"**{cohort['label']}**", "",
            f"{len(cohort['rows']):,} pathways scored; {len(cohort['calibrated']):,} pathways calibrated.", ""])
        rows = [[r["score_rank"], r["name"], f"{float(r['degree_norm']):.3e}", number(r["null_z"]),
                 probability(r["empirical_q"]), r["calibrated_score_rank"] or "NA",
                 "✓" if truth(r["in_chd_set"]) else ""] for r in cohort["rows"][:20]]
        lines.extend([table(["Score rank", "Pathway", "degree_norm", "Null z", "BH q", "Calibration rank", "Cilia ref."], rows), ""])
        excluded = [r["name"] for r in cohort["rows"] if not truth(r["null_calibrated"])]
        lines.extend(["NA identifies " + ", ".join(excluded) +
            ". Its signal-to-null-mean ratio exceeds the recorded calibration threshold of 10.", ""])
    return "\n".join(lines)


def render_st4(cohorts):
    lines = ["### ST4: Cilia reference pathways in the frozen 10,000-permutation results", "",
        "All 17 reference pathways occur in both scored universes. Rows are ordered by KF-CHD null z. "
        "Score ranks refer to the complete scored universe. Negative z-values indicate scores below the rewiring-null mean. "
        "ST5 provides full precision scores, empirical p-values and BH-adjusted q-values.", ""]
    chd, nbl = cohorts["kf_chd"], cohorts["kf_nbl"]
    nbl_by_id = {r["concept_id"]: r for r in nbl["rows"]}
    ref_rows = sorted([r for r in chd["rows"] if r["concept_id"] in chd["references"]],
                      key=lambda r: (-float(r["null_z"]), r["concept_id"]))
    rows = []
    for r in ref_rows:
        n = nbl_by_id[r["concept_id"]]
        rows.append([r["name"], r["score_rank"], f"{float(r['degree_norm']):.3e}", number(r["null_z"]),
                     n["score_rank"], f"{float(n['degree_norm']):.3e}", number(n["null_z"])])
    lines.append(table(["Pathway", "CHD rank", "CHD score", "CHD null z", "NBL rank", "NBL score", "NBL null z"], rows))
    return "\n".join(lines) + "\n"


def render_st5():
    return "\n".join(["### ST5: Full cohort pathway scores and source reconciliation", "",
        "The complete BIFO-PPR pathway tables are supplied as "
        "`supplementary_data_ST5a_kf_chd_pathway_scores.csv` and "
        "`supplementary_data_ST5b_kf_nbl_pathway_scores.csv` in `data/frozen_10k/`. "
        "They contain the pathway identifier, source, membership count, score rank, calibration rank, null-z rank, "
        "degree_norm, null parameters, empirical p-value, BH-adjusted q-value and cilia reference flag.", "",
        "The associated `manifest.json` records the source commit and SHA-256 hashes for the source exports and aggregate inputs. "
        "The tables were generated by `scripts/generate_supp_tables.py` from analysis commit "
        f"`{SOURCE_COMMIT}`.", "", "**Comparison-source reconciliation**", "",
        "The frozen cohort `baseline_comparison.csv` files retain earlier Fisher ranks and an earlier pathway universe. "
        "The previous ST3 enrichment-method blocks and ST5 comparison descriptions are preserved in "
        "`archive/supplementary_prior_10k_reconciliation.md`. "
        "A current comparison requires a corrected Fisher export matched to the canonical pathway identifiers and seed universe. "
        "The ST5 files supplied with this revision contain the verified BIFO-PPR results.", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-directory", type=Path, default=ROOT / "data/frozen_10k")
    parser.add_argument("--import-frozen", type=Path, help="Pinned analysis checkout or verified downloaded file tree")
    parser.add_argument("--update-supplement", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "output/supp_tables_ST1_ST5.md")
    args = parser.parse_args()
    if args.import_frozen:
        import_frozen(args.import_frozen, args.data_directory)
    manifest = json.loads((args.data_directory / "manifest.json").read_text())
    if manifest["source_commit"] != SOURCE_COMMIT:
        raise ValueError("Input provenance differs from the pinned analysis commit")
    for entry in manifest["files"]:
        if sha256(args.data_directory / entry["path"]) != entry["sha256"]:
            raise ValueError(f"Input hash mismatch: {entry['path']}")
    cohorts = {c: load_cohort(args.data_directory, c) for c in COHORTS}
    content = "\n".join([render_benchmark_tables(), render_st3(cohorts), render_st4(cohorts), render_st5()])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="utf-8")
    for letter, (name, cohort) in zip("ab", cohorts.items()):
        fields = ["score_rank", "calibrated_score_rank", "null_z_rank"] + FIELDS
        destination = args.data_directory / f"supplementary_data_ST5{letter}_{name}_pathway_scores.csv"
        write_csv(destination, fields, cohort["rows"])
    if args.update_supplement:
        path = ROOT / "content/07.supplementary.md"
        original = path.read_text()
        start, end = original.index("### ST1:"), original.index("### ST6:")
        path.write_text(original[:start] + content + "\n" + original[end:], encoding="utf-8")
    for name, cohort in cohorts.items():
        print(f"{name}: {len(cohort['rows'])} scored, {len(cohort['calibrated'])} calibrated, "
              f"{len(cohort['references'])} reference pathways")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
