#!/usr/bin/env python3
"""Render Figures 3, 5 and 6 from recovered aggregate benchmark outputs.

Requires numpy and matplotlib. Reads completed analyses and their manifests.
Performs no propagation, enrichment tests, resampling or permutations.
"""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "data/recovered_20261128/benchmark"
CONTROLS = ROOT / "data/recovered_20261128/controls"
NAVY = "#1F3B5A"
BLUE = "#2E75B6"
ORANGE = "#D8752A"
TEAL = "#087F82"
GREY = "#A7B0B7"
RED = "#B53D45"
TEXT = "#4C5861"


def read_json(path):
    return json.loads(path.read_text())


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, label):
    require(math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=1e-11), label)


def truth(value):
    return str(value).lower() in {"true", "1"}


def check_manifest(folder):
    manifest = read_json(folder / "manifest.json")
    records = manifest.get("derived_files", manifest.get("files", []))
    for record in records:
        path = folder / record.get("file", record.get("path"))
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        require(digest == record["sha256"], "Input hash mismatch: " + str(path))
    return len(records)


def clean(ax, grid="y"):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#808B94")
    ax.tick_params(colors="#3F4B55", width=0.6)
    ax.set_axisbelow(True)
    if grid:
        ax.grid(axis=grid, color="#E7EBEE", linewidth=0.65)


def panel(ax, letter, title):
    ax.set_title(title, loc="left", fontsize=11, pad=13, color=NAVY)
    ax.text(-0.12, 1.07, letter, transform=ax.transAxes, fontsize=14,
            fontweight="bold", color=NAVY)


def save(fig, output, name, dpi):
    path = output / (name + ".png")
    fig.savefig(path, dpi=dpi, facecolor="white")
    plt.close(fig)
    print(name + ".png " + hashlib.sha256(path.read_bytes()).hexdigest())


def historical_arms():
    result = {}
    for arm in ("full", "ablation", "mech"):
        rows = read_csv(BENCHMARK / ("cbb86aa_scores_" + arm + ".csv"))
        metrics = read_json(BENCHMARK / ("cbb86aa_metrics_" + arm + ".json"))["metrics"]
        require(len(rows) == 550, arm + " pathway count")
        require(sum(truth(row["in_chd_set"]) for row in rows) == 18, arm + " reference count")
        ranked = sorted(rows, key=lambda row: (-float(row["degree_norm"]), int(row["source_order"])))
        raw = sorted(rows, key=lambda row: (-float(row["direct_raw"]), int(row["source_order"])))
        positive = sum(float(row["degree_norm"]) > 0 for row in rows)
        if arm != "mech":
            p10 = sum(truth(row["in_chd_set"]) for row in ranked[:10]) / 10
            mean_rank = statistics.mean(i for i, row in enumerate(ranked, 1) if truth(row["in_chd_set"]))
            mean_raw = statistics.mean(i for i, row in enumerate(raw, 1) if truth(row["in_chd_set"]))
            close(p10, metrics["top10_precision"], arm + " P@10")
            close(p10 / (18 / 550), metrics["top10_enrichment_ratio"], arm + " enrichment")
            close(mean_raw - mean_rank, metrics["rank_improvement_cond_vs_raw"], arm + " rank difference")
        else:
            require(positive == 0 and all(float(row["direct"]) == 0 for row in rows), "Mechanistic zero scores")
        result[arm] = {"metrics": metrics, "positive": positive}
    return result


def figure3(output, dpi):
    arms = historical_arms()
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 7.9))
    fig.subplots_adjust(left=.10, right=.97, top=.82, bottom=.14, hspace=.65, wspace=.35)
    fig.suptitle("Curated CHD pathway comparison", x=.055, y=.98, ha="left",
                 fontsize=16, fontweight="bold", color=NAVY)
    fig.text(.055, .932, "Historical primary experiment with 550 pathways, 18 reference pathways and 10 seed genes",
             fontsize=10.5, color=TEXT)
    labels = ["Full graph", "Raw-input\nablation"]
    x = np.arange(2)
    specifications = [
        (axes[0, 0], "A", "Precision at rank 10", "top10_precision", "P@10", .82, ".2f"),
        (axes[0, 1], "B", "Enrichment at rank 10", "top10_enrichment_ratio", "Fold over reference frequency", 25, ".1f"),
        (axes[1, 0], "C", "Change in mean reference rank", "rank_improvement_cond_vs_raw",
         "Raw direct rank minus conditioned\nnormalized rank", 150, ".1f"),
    ]
    for ax, letter, title, key, ylabel, upper, number_format in specifications:
        values = [arms[arm]["metrics"][key] for arm in ("full", "ablation")]
        ax.bar(x, values, color=[BLUE, ORANGE], width=.58)
        for position, value in zip(x, values):
            label = format(value, number_format) + ("×" if key == "top10_enrichment_ratio" else "")
            ax.text(position, value + upper * .025, label, ha="center", fontsize=11, fontweight="bold", color=NAVY)
        ax.set_xticks(x, labels)
        ax.set_ylim(0, upper)
        ax.set_ylabel(ylabel)
        panel(ax, letter, title)
        clean(ax)
    ax = axes[1, 1]
    counts = [arms[arm]["positive"] for arm in ("full", "ablation", "mech")]
    ax.bar(np.arange(3), counts, color=[BLUE, ORANGE, GREY], width=.6)
    for position, value in enumerate(counts):
        ax.text(position, value + 14, str(value) + "/550", ha="center", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.text(2, 145, "All scores tied\nRanking unevaluable", ha="center", va="center", fontsize=9, color=TEXT)
    ax.set_xticks(np.arange(3), ["Full\ngraph", "Raw-input\nablation", "Mechanistic\nclasses"])
    ax.set_ylim(0, 640)
    ax.set_ylabel("Pathways with positive scores")
    panel(ax, "D", "Signal at pathway nodes")
    clean(ax)
    fig.text(.10, .052, "Panels A–C describe the two arms with score variation. Panel D includes all three graph configurations.",
             fontsize=9, color=TEXT)
    fig.text(.10, .027, "The rank difference in panel C combines graph conditioning and membership normalization.",
             fontsize=9, color=TEXT)
    save(fig, output, "fig3_ablation", dpi)


def figure5(output, dpi):
    values = []
    for name, nref, source_name in [
        ("c4_notch", 11, "REACTOME_SIGNALING_BY_NOTCH"),
        ("c4_mapk", 10, "REACTOME_MAPK_FAMILY_SIGNALING_CASCADES"),
    ]:
        rows = read_csv(CONTROLS / (name + "_pathways.csv"))
        ranked = sorted(rows, key=lambda row: -float(row["degree_norm"]))
        metrics = read_json(CONTROLS / (name + "_metrics.json"))["metrics"]
        require(len(rows) == 550 and sum(truth(row["in_chd_set"]) for row in rows) == nref, name + " counts")
        require(ranked[0]["name"] == source_name, name + " source pathway rank")
        hits, ap = 0, 0.0
        for rank, row in enumerate(ranked, 1):
            if truth(row["in_chd_set"]):
                hits += 1
                ap += hits / rank
        ap /= nref
        p10 = sum(truth(row["in_chd_set"]) for row in ranked[:10]) / 10
        close(p10, metrics["top10_precision"], name + " P@10")
        values.append({"p10": p10, "ap": ap})
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.6))
    fig.subplots_adjust(left=.09, right=.97, top=.74, bottom=.20, wspace=.35)
    fig.suptitle("Reference recovery for Notch and MAPK", x=.055, y=.98, ha="left",
                 fontsize=15, fontweight="bold", color=NAVY)
    fig.text(.055, .90, "550 scored pathways in each control; 11 Notch references and 10 MAPK references",
             fontsize=10, color=TEXT)
    for ax, letter, key, title, upper, fmt in [
        (axes[0], "A", "p10", "Precision at rank 10", .60, ".2f"),
        (axes[1], "B", "ap", "Average precision", .55, ".3f"),
    ]:
        ys = [value[key] for value in values]
        ax.bar([0, 1], ys, width=.58, color=[BLUE, TEAL])
        for x, y in enumerate(ys):
            ax.text(x, y + upper * .025, format(y, fmt), ha="center", fontsize=11, fontweight="bold", color=NAVY)
        ax.set_xticks([0, 1], ["Notch", "MAPK"])
        ax.set_ylim(0, upper)
        ax.set_ylabel("P@10" if key == "p10" else "Average precision")
        panel(ax, letter, title)
        clean(ax)
    fig.text(.09, .065, "The source pathway ranks first in each control. Reference sets follow the respective pathway family.",
             fontsize=9, color=TEXT)
    save(fig, output, "fig5_c4_controls", dpi)


def figure6(output, dpi):
    rows = read_csv(BENCHMARK / "cbb86aa_resampling.csv")
    summary = read_json(BENCHMARK / "cbb86aa_resampling_summary.json")
    require(len(rows) == len({row["split_id"] for row in rows}) == 3003, "Resampling partition count")
    require(summary["pathway_universe"] == 563 and summary["chd_reference"] == 18, "Resampling universe")
    originals = [row for row in rows if truth(row["is_original"])]
    require(len(originals) == 1, "Unique original partition")
    primary = originals[0]
    for metric in ("bifo_p10", "bifo_ap", "sf_ap", "rank_improvement"):
        close(primary[metric], summary["original_split"][metric], "Primary " + metric)
        close(statistics.mean(float(row[metric]) for row in rows), summary["metrics"][metric]["mean"], "Distribution mean " + metric)
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 8.1))
    fig.subplots_adjust(left=.09, right=.97, top=.82, bottom=.17, hspace=.62, wspace=.31)
    fig.suptitle("Exhaustive partitioning of 15 CHD genes", x=.045, y=.98, ha="left",
                 fontsize=16, fontweight="bold", color=NAVY)
    fig.text(.045, .932, "3,003 partitions of 10 seed and 5 heldout genes; 563 pathways and 18 reference pathways",
             fontsize=10.5, color=TEXT)
    specs = [
        (axes[0, 0], "A", "bifo_p10", "Precision at rank 10", "P@10", BLUE, (-.06, .8)),
        (axes[0, 1], "B", "bifo_ap", "BIFO-PPR average precision", "Average precision", BLUE, (.1, .56)),
        (axes[1, 0], "C", "sf_ap", "Seed Fisher average precision", "Average precision", ORANGE, (.1, .56)),
        (axes[1, 1], "D", "rank_improvement", "Change in mean reference rank",
         "Raw direct rank minus conditioned\nnormalized rank", TEAL, (45, 175)),
    ]
    for ax, letter, metric, title, xlabel, color, limits in specs:
        values = np.array([float(row[metric]) for row in rows])
        if metric == "bifo_p10":
            x = np.arange(8) / 10
            counts = [int(np.isclose(values, value, rtol=0, atol=1e-12).sum()) for value in x]
            ax.bar(x, counts, width=.074, color=color, alpha=.88)
            ax.set_xticks(np.arange(0, .81, .2))
        else:
            bins = np.linspace(.1, .56, 29) if metric in ("bifo_ap", "sf_ap") else np.linspace(45, 175, 27)
            ax.hist(values, bins=bins, color=color, alpha=.88, edgecolor="white", linewidth=.45)
        primary_value = float(primary[metric])
        ax.axvline(primary_value, color=RED, linestyle="--", linewidth=1.8, zorder=5)
        fmt = ".1f" if metric == "rank_improvement" else (".2f" if metric == "bifo_p10" else ".3f")
        ax.text(.97, .95, "Primary " + format(primary_value, fmt), transform=ax.transAxes,
                ha="right", va="top", fontsize=10, color=RED, zorder=6,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 2, "alpha": 1})
        ax.set_xlim(limits)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.16)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Number of partitions")
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
        panel(ax, letter, title)
        clean(ax)
    fig.legend([Line2D([0], [0], color=RED, linestyle="--", linewidth=1.8)], ["Primary partition"],
               loc="lower center", bbox_to_anchor=(.50, .082), frameon=False, fontsize=10)
    wins = sum(float(row["bifo_ap"]) > float(row["sf_ap"]) for row in rows)
    positives = sum(float(row["rank_improvement"]) > 0 for row in rows)
    require(wins == summary["robustness"]["bifo_beats_sf_ap"], "AP comparison count")
    require(positives == 3003, "Positive rank-difference count")
    fig.text(.09, .049, "BIFO-PPR AP exceeds seed Fisher AP in %s/%s partitions (%.1f%%)." % (f"{wins:,}", f"{len(rows):,}", 100 * wins / len(rows)),
             fontsize=9, color=TEXT)
    fig.text(.09, .025, "Panel D combines conditioning and membership normalization. The difference is positive in all 3,003 partitions.",
             fontsize=9, color=TEXT)
    save(fig, output, "fig6_resampling", dpi)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "content/images")
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--figures", nargs="+", choices=["3", "5", "6"], default=["3", "5", "6"])
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.titlesize": 11, "axes.labelsize": 10,
                         "xtick.labelsize": 9.5, "ytick.labelsize": 9,
                         "figure.facecolor": "white", "savefig.facecolor": "white"})
    checked = check_manifest(BENCHMARK) + check_manifest(CONTROLS)
    print("Verified %d aggregate input hashes" % checked)
    for number in args.figures:
        globals()["figure" + number](args.output_dir, args.dpi)


if __name__ == "__main__":
    main()
