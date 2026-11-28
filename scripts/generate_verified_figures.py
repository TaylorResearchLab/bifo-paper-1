#!/usr/bin/env python3
"""Render reconciled manuscript figures from the committed aggregate exports.

Run from any directory with Python, numpy, pandas, matplotlib, and scipy installed.
The default output is content/images. Source provenance and metric definitions
are in data/reconciliation_20261128/manifest.json and data/frozen_10k/manifest.json.
This script reads completed analyses. It performs no graph propagation, seed
subsampling, enrichment tests, or permutations.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/reconciliation_20261128"
FROZEN = ROOT / "data/frozen_10k"
NAVY = "#1F3B5A"
BLUE = "#2E75B6"
ORANGE = "#D8752A"
TEAL = "#087F82"
GREY = "#A7B0B7"
LIGHT_GREY = "#DDE2E6"
COHORTS = {"kf_chd": "KF-CHD", "kf_nbl": "KF-NBL"}
SHORT_NAMES = {
    "WP_CILIOPATHIES": "WP Ciliopathies",
    "WP_JOUBERT_SYNDROME": "WP Joubert syndrome",
    "WP_GENES_RELATED_TO_PRIMARY_CILIUM_DEVELOPMENT_BASED_ON_CRISPR":
        "WP Primary cilium development (CRISPR)",
    "REACTOME_CILIUM_ASSEMBLY": "Reactome Cilium assembly",
    "REACTOME_CARGO_TRAFFICKING_TO_THE_PERICILIARY_MEMBRANE":
        "Reactome Cargo to periciliary membrane",
    "REACTOME_SIGNALING_BY_HEDGEHOG": "Reactome Hedgehog signaling",
    "WP_CILIARY_LANDSCAPE": "WP Ciliary landscape",
    "REACTOME_BBSOME_MEDIATED_CARGO_TARGETING_TO_CILIUM":
        "Reactome BBSome cargo to cilium",
    "WP_HEDGEHOG_SIGNALING_PATHWAY": "WP Hedgehog signaling",
    "REACTOME_HEDGEHOG_OFF_STATE": "Reactome Hedgehog off state",
    "REACTOME_HEDGEHOG_ON_STATE": "Reactome Hedgehog on state",
    "PID_HEDGEHOG_GLI_PATHWAY": "PID Hedgehog GLI",
    "PID_HEDGEHOG_2PATHWAY": "PID Hedgehog 2",
    "WP_HEDGEHOG_SIGNALING_PATHWAY_NETPATH": "WP Hedgehog signaling (NetPath)",
    "REACTOME_VXPX_CARGO_TARGETING_TO_CILIUM": "Reactome VxPx cargo to cilium",
    "REACTOME_HEDGEHOG_LIGAND_BIOGENESIS": "Reactome Hedgehog ligand biogenesis",
    "HALLMARK_HEDGEHOG_SIGNALING": "Hallmark Hedgehog signaling",
}


def load_json(path: Path):
    return json.loads(path.read_text())


def validate_sources():
    """Check the committed inputs against their recorded byte hashes."""
    for folder in (DATA, FROZEN):
        for record in load_json(folder / "manifest.json")["files"]:
            path = folder / record["path"]
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != record["sha256"]:
                raise ValueError(f"Input hash mismatch: {path}")


def pathways(cohort):
    df = pd.read_csv(FROZEN / f"{cohort}_pathways.csv")
    # Use all scored pathways for the rank denominator, including the single
    # pathway whose null is degenerate. Only calibrated rows have a null z.
    df = df.sort_values(
        ["degree_norm", "null_z", "name"],
        ascending=[False, False, True], kind="stable",
    ).reset_index(drop=True)
    df["score_rank"] = np.arange(1, len(df) + 1)
    ref_ids = set((FROZEN / f"{cohort}_cilia_reference.txt").read_text().split())
    df["reference"] = df.concept_id.isin(ref_ids)
    assert df.reference.sum() == 17
    assert df.loc[0, "name"] == "WP_CILIOPATHIES"
    return df


def subsampling(cohort):
    df = pd.read_csv(DATA / f"{cohort}_seed_subsampling.csv")
    assert len(df[df.boot_id == -1]) == 1
    assert df[df.boot_id >= 0].groupby("seed_size").size().to_dict() == {
        10: 500, 20: 500, 30: 500,
    }
    return df, load_json(DATA / f"{cohort}_subsampling_metadata.json")


def clean_axes(ax, grid="y"):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#808B94")
    ax.tick_params(colors="#3F4B55", width=0.6)
    if grid:
        ax.grid(axis=grid, color="#E7EBEE", linewidth=0.6)
    ax.set_axisbelow(True)


def panel(ax, letter, title):
    ax.set_title(title, loc="left", fontsize=10.5, pad=12, color=NAVY)
    ax.text(-0.10, 1.06, letter, transform=ax.transAxes,
            fontsize=13, fontweight="bold", color=NAVY)


def rank_axes(ax, both=True, reverse=True, upper=2200):
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1000]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{int(x):,}"))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlim((upper, 0.75) if reverse else (0.75, upper))
    if both:
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(FixedLocator([1, 10, 100, 1000]))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{int(x):,}"))
        ax.yaxis.set_minor_locator(NullLocator())
        ax.set_ylim(upper, 0.75)
    clean_axes(ax, "both")


def save(fig, outdir, stem, dpi):
    fig.savefig(outdir / f"{stem}.png", dpi=dpi, facecolor="white")
    print(f"Rendered {stem}.png  {fig.get_figwidth():g} x {fig.get_figheight():g} in")
    plt.close(fig)


def figure2(outdir, dpi):
    configs = [("full", "Full graph"), ("ablation", "Raw-input ablation"),
               ("mech", "Mechanistic classes")]
    arms = ["raw", "metadata_filtered", "conditioned", "random_sparsification_control"]
    colors = ["#A7A7A7", "#C2A382", BLUE, "#D7D7D7"]
    labels = ["Raw", "Metadata", "BIFO", "Random"]
    metrics = [
        ("auroc", "A", "AUROC", (0.97, 1.006), ".4f"),
        ("auprc", "B", "Average precision", (0, 0.27), ".3f"),
        ("localization", "C", "Heldout probability mass", (0, 0.028), ".4f"),
        ("entropy", "D", "PPR entropy (nats)", (0, 6.8), ".2f"),
    ]
    fig, axes = plt.subplots(4, 3, figsize=(10.2, 10.8))
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.07, top=0.88,
                        hspace=0.68, wspace=0.16)
    fig.suptitle("Gene recovery in the curated CHD experiment", x=0.06,
                 y=0.98, ha="left", color=NAVY, fontsize=15, fontweight="bold")
    fig.text(0.06, 0.948, "Ten seed genes and five heldout genes in each graph configuration",
             fontsize=10, color="#4C5861")
    ablation = load_json(DATA / "curated_gene_recovery_ablation.json")
    retained = ablation["graph_stats"]["flow_class_distribution"]["Pathway Contribution"]
    fig.text(0.06, 0.920,
             f"Raw-input ablation omits the added membership export. Its conditioned graph retains {retained:,} Pathway Contribution edges.",
             fontsize=8.4, color="#4C5861")
    for col, (config, label) in enumerate(configs):
        data = load_json(DATA / f"curated_gene_recovery_{config}.json")
        for row, (metric, letter, ylabel, ylim, fmt) in enumerate(metrics):
            ax = axes[row, col]
            vals = [data[arm][metric] for arm in arms]
            if metric == "auroc":
                # A visible, explicitly labelled truncated scale shows the
                # small AUROC differences without implying a zero baseline.
                ax.bar(range(4), np.array(vals) - ylim[0], bottom=ylim[0], color=colors, width=0.64)
            else:
                ax.bar(range(4), vals, color=colors, width=0.64)
            ax.set_ylim(ylim)
            ax.set_xticks(range(4), labels, fontsize=8)
            for i, val in enumerate(vals):
                ax.text(i, val + (ylim[1] - ylim[0]) * .025, format(val, fmt),
                        ha="center", va="bottom", fontsize=8, fontweight="bold")
            clean_axes(ax)
            if col == 0:
                ax.set_ylabel(ylabel, fontsize=9)
                ax.text(-0.23, 1.08, letter, transform=ax.transAxes,
                        fontweight="bold", fontsize=13, color=NAVY)
            else:
                ax.tick_params(labelleft=False)
            if row == 0:
                ax.set_title(label, fontsize=11, fontweight="bold", pad=13, color=NAVY)
    fig.text(0.09, 0.032, "Arms use raw edges, metadata filtering, BIFO conditioning, or random sparsification.",
             fontsize=8.5, color="#4C5861")
    fig.text(0.09, 0.016, "Panel A uses an expanded AUROC scale. Panel C sums PPR probability over the five heldout genes.",
             fontsize=8.5, color="#4C5861")
    save(fig, outdir, "fig2_gene_recovery", dpi)


def figure4(outdir, dpi):
    primary = {c: subsampling(c)[0].query("boot_id == -1").iloc[0] for c in COHORTS}
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.4))
    fig.subplots_adjust(left=.08, right=.97, top=.76, bottom=.23, wspace=.29)
    fig.suptitle("Cilia reference retrieval in the full cohort runs", x=.05,
                 ha="left", y=.97, fontsize=15, color=NAVY, fontweight="bold")
    fig.text(.05, .89, "17 reference pathways in each cohort", fontsize=10, color="#4C5861")
    xpos = np.arange(2)
    for ax, metric, title, limit, fmt, letter in [
        (axes[0], "p10", "Precision at rank 10", .36, ".2f", "A"),
        (axes[1], "ap", "Average precision", .205, ".3f", "B"),
    ]:
        for shift, method, label, color in [(-.18, "bifo", "BIFO-PPR", BLUE), (.18, "sf", "Seed Fisher", ORANGE)]:
            vals = [primary[c][f"{method}_{metric}"] for c in COHORTS]
            ax.bar(xpos + shift, vals, .32, color=color, label=label)
            for x, val in zip(xpos + shift, vals):
                ax.text(x, val + limit * .025, format(val, fmt), ha="center", fontsize=10)
        ax.set_xticks(xpos, list(COHORTS.values()))
        ax.set_ylim(0, limit)
        ax.set_ylabel("P@10" if metric == "p10" else "Average precision")
        panel(ax, letter, title)
        clean_axes(ax)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2,
               frameon=False, bbox_to_anchor=(.5, .08), fontsize=10)
    denominator_labels = []
    for cohort in COHORTS:
        _, metadata = subsampling(cohort)
        denominator_labels.append(
            f"{COHORTS[cohort]}   {int(primary[cohort].seed_size):,} seeds / {metadata['pathway_universe']:,} pathways"
        )
    fig.text(.5, .018, "          ".join(denominator_labels),
             ha="center", fontsize=8.8, color="#4C5861")
    save(fig, outdir, "fig4_baseline_heatmap", dpi)


def figure7(outdir, dpi):
    fig, ax = plt.subplots(figsize=(10.4, 6.1))
    fig.subplots_adjust(left=.025, right=.975, bottom=.035, top=.90)
    ax.set(xlim=(0, 10), ylim=(0, 5.4)); ax.axis("off")
    fig.suptitle("Conceptual graph structure for pathway scoring", x=.05,
                 ha="left", y=.97, fontsize=15, color=NAVY, fontweight="bold")
    for xy, width, height, color, label in [
        ((.3, 3.0), 9.3, 2.15, "#EDF4FA", "Gene and molecular entities"),
        ((.3, .85), 9.3, 1.55, "#FCF3EB", "Pathway entities"),
    ]:
        ax.add_patch(FancyBboxPatch(xy, width, height, boxstyle="round,pad=.04",
                                   fc=color, ec="#B9C5CE", lw=1.0))
        ax.text(xy[0]+.2, xy[1]+height-.3, label, color=NAVY, fontsize=11, fontweight="bold")
    genes = [(1.4, 3.85, "Seed A", True), (3.5, 3.85, "Gene B", False),
             (5.8, 3.85, "Seed C", True), (8.2, 3.85, "Gene D", False)]
    for x, y, name, seed in genes:
        ax.add_patch(Circle((x, y), .38, fc=BLUE if seed else "white", ec=BLUE, lw=1.8))
        ax.text(x, y, name, ha="center", va="center", fontsize=9, color="white" if seed else NAVY)
    for start, end in [((1.8, 3.85), (3.1, 3.85)), ((3.9, 3.85), (5.4, 3.85)), ((6.2, 3.85), (7.8, 3.85))]:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=14, color=NAVY, lw=1.6))
    ax.text(4.9, 4.45, "Admissible relations carry PPR probability", ha="center", fontsize=9, color=NAVY)
    paths = [(2.4, 1.48, "Pathway 1"), (5.2, 1.48, "Pathway 2"), (8.0, 1.48, "Pathway 3")]
    for x, y, label in paths:
        ax.add_patch(FancyBboxPatch((x-.85, y-.3), 1.7, .6, boxstyle="round,pad=.04",
                                   fc="white", ec=ORANGE, lw=1.6))
        ax.text(x, y, label, ha="center", va="center", fontsize=10, color=NAVY)
    for sx, ex in [(1.4, 2.1), (3.5, 2.7), (3.5, 4.9), (5.8, 5.5), (8.2, 8.0)]:
        ax.add_patch(FancyArrowPatch((sx, 3.43), (ex, 1.84), arrowstyle="-|>",
                                    mutation_scale=13, color=ORANGE, lw=1.5,
                                    linestyle=(0, (5, 3))))
    ax.text(7.65, 2.62, "Pathway Contribution\n(membership relation)", ha="center", fontsize=9, color=ORANGE,
            bbox={"fc":"white", "ec":"none", "alpha":.94, "pad":3})
    ax.text(5, .36, "Pathway-node PPR scores are divided by the square root of pathway membership size.",
            ha="center", fontsize=10, color=NAVY)
    fig.text(.5, .017, "Generic nodes and relations illustrate the scoring architecture.",
             ha="center", fontsize=8.5, color="#4C5861")
    save(fig, outdir, "fig7_schematic", dpi)


def figure8(outdir, dpi):
    chd, nbl = [pathways(c) for c in COHORTS]
    joined = chd[["concept_id", "name", "reference", "score_rank"]].merge(
        nbl[["concept_id", "score_rank"]], on="concept_id", suffixes=("_chd", "_nbl"))
    refs = joined[joined.reference].sort_values("score_rank_chd")
    fig = plt.figure(figsize=(12.2, 9.7))
    fig.suptitle("Pathway ranks and seed subsampling across the two cohorts", x=.055,
                 ha="left", y=.98, fontsize=15, color=NAVY, fontweight="bold")
    fig.text(.055, .946, "BIFO-PPR ranks use degree-normalized scores from the frozen 10,000-permutation runs",
             fontsize=10, color="#4C5861")
    axa = fig.add_axes([.085, .61, .34, .245])
    axb = fig.add_axes([.58, .59, .36, .295])
    axc = fig.add_axes([.29, .11, .30, .37])
    axd = fig.add_axes([.72, .15, .235, .29])
    # The one uncalibrated pathway per cohort is explicitly labelled because
    # its segment is too narrow to compare visually on the count scale.
    for y, df, label in [(1, chd, "KF-CHD"), (0, nbl, "KF-NBL")]:
        ncal = int(df.null_calibrated.sum())
        axa.barh(y, ncal, height=.42, color=BLUE)
        axa.barh(y, len(df)-ncal, left=ncal, height=.42, color=GREY)
        axa.text(35, y, f"{ncal:,} calibrated", va="center", fontsize=10, color="white")
        axa.text(len(df)+45, y, f"{len(df):,} scored", va="center", fontsize=9)
    axa.set_yticks([1, 0], ["KF-CHD", "KF-NBL"])
    axa.set_xlim(0, 2650); axa.set_ylim(-.65, 1.65)
    axa.set_xlabel("Number of pathways")
    axa.set_xticks([0, 1000, 2000], ["0", "1,000", "2,000"])
    axa.text(.0, -.34, "One degenerate null per cohort", transform=axa.transAxes,
             fontsize=8.5, color="#4C5861")
    panel(axa, "A", "Scored pathways and null calibration")
    clean_axes(axa, "x")
    axb.scatter(joined.score_rank_chd, joined.score_rank_nbl, s=9, c=GREY, alpha=.35, linewidths=0)
    axb.scatter(refs.score_rank_chd, refs.score_rank_nbl, s=23, c=TEAL, edgecolors="white", linewidths=.3, zorder=3)
    focal = refs[refs.name == "WP_CILIOPATHIES"].iloc[0]
    axb.scatter([focal.score_rank_chd], [focal.score_rank_nbl], s=65, color=ORANGE, edgecolor="white", zorder=4)
    axb.plot([1, 2200], [1, 2200], "--", color="#75838D", lw=.8)
    rank_axes(axb)
    axb.set_xlabel("KF-CHD score rank")
    axb.set_ylabel("KF-NBL score rank")
    axb.text(.98, .88, "WP_CILIOPATHIES\nrank 1 in both", transform=axb.transAxes,
             ha="right", va="top", fontsize=8.5, color=ORANGE,
             bbox={"fc":"white", "ec":"none", "alpha":.9, "pad":2})
    axb.text(.03, .95, f"{len(joined):,} shared pathways\n17 cilia references in teal",
             transform=axb.transAxes, va="top", fontsize=8.5, color="#4C5861")
    panel(axb, "B", "Ranks among pathways shared by both cohorts")
    for y, (_, row) in enumerate(refs.iterrows()):
        axc.plot([row.score_rank_chd, row.score_rank_nbl], [y,y], color="#B7C2CB", lw=1)
        axc.scatter(row.score_rank_chd, y, c=BLUE, s=22, zorder=3)
        axc.scatter(row.score_rank_nbl, y, c=ORANGE, s=22, zorder=3)
    axc.set_yticks(range(len(refs)), [SHORT_NAMES[n] for n in refs.name], fontsize=7.6)
    axc.set_ylim(len(refs)-.3, -.8)
    rank_axes(axc, both=False, reverse=False)
    axc.set_xlabel("Degree-normalized score rank (1 is best)", fontsize=9)
    axc.text(-.75, 1.06, "C", transform=axc.transAxes, fontsize=13, fontweight="bold", color=NAVY)
    axc.set_title("The 17 cilia reference pathways", loc="left", fontsize=10.5, pad=12, color=NAVY)
    axc.legend(handles=[Line2D([],[],marker="o",color=BLUE,ls="",label="KF-CHD"),
                         Line2D([],[],marker="o",color=ORANGE,ls="",label="KF-NBL")],
               loc="lower center", bbox_to_anchor=(.5,-.23), frameon=False, ncol=2, fontsize=8)
    for cohort, color in [("kf_chd", BLUE), ("kf_nbl", ORANGE)]:
        df, _ = subsampling(cohort)
        means = df[df.boot_id >= 0].groupby("seed_size")[["bifo_p10", "sf_p10"]].mean()
        for method, ls, marker in [("bifo", "-", "o"), ("sf", "--", "s")]:
            axd.plot(means.index, means[f"{method}_p10"], ls=ls, marker=marker, color=color,
                     ms=4.5, lw=1.4, label=f"{COHORTS[cohort]} {'BIFO' if method=='bifo' else 'Fisher'}")
    axd.set(xlim=(8,32), ylim=(0,.064), xticks=[10,20,30], xlabel="Number of sampled seeds", ylabel="Mean P@10")
    axd.text(.02, .97, "500 draws per seed size", transform=axd.transAxes, va="top", fontsize=8.2)
    panel(axd, "D", "Seed subsampling")
    clean_axes(axd)
    axd.legend(loc="upper center", bbox_to_anchor=(.5,-.25), frameon=False, fontsize=8, ncol=2,
               columnspacing=.8, handlelength=2)
    save(fig, outdir, "fig8_crosscohort", dpi)


def figure9(outdir, dpi):
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.7), sharey=True)
    fig.subplots_adjust(left=.075, right=.985, top=.79, bottom=.23, wspace=.15)
    fig.suptitle("Pathway score rank and rewiring-null z", x=.045, y=.98,
                 ha="left", fontsize=15, color=NAVY, fontweight="bold")
    fig.text(.045, .91, "10,000 membership permutations in each cohort", fontsize=10, color="#4C5861")
    for ax, cohort, letter in zip(axes, COHORTS, ["A", "B"]):
        df = pathways(cohort)
        cal = df[df.null_calibrated & np.isfinite(df.null_z)]
        sig = cal[cal.empirical_q < .05]
        focal = cal[cal.name == "WP_CILIOPATHIES"].iloc[0]
        ax.scatter(cal.score_rank, cal.null_z, color=GREY, s=9, alpha=.4, linewidths=0)
        ax.scatter(sig.score_rank, sig.null_z, color=BLUE, s=15, alpha=.8, linewidths=0)
        ax.scatter([focal.score_rank], [focal.null_z], color=ORANGE, s=55, edgecolor="white", lw=.7, zorder=4)
        ax.axhline(0, color="#77848D", lw=.8, ls="--")
        rank_axes(ax, both=False)
        ax.set_ylim(-4.1, 14.8)
        ax.set_yticks([-4, 0, 4, 8, 12])
        ax.set_xlabel("Degree-normalized score rank (1 is best)", fontsize=9)
        ax.text(.03, .96, f"WP_CILIOPATHIES\nz = {focal.null_z:.2f}\nBH q = {focal.empirical_q:.5f}",
                transform=ax.transAxes, va="top", fontsize=9, color=ORANGE,
                bbox={"fc":"white", "ec":"none", "alpha":.92, "pad":3})
        ax.text(.03, .05, f"{len(sig)} pathways at BH q < 0.05", transform=ax.transAxes, fontsize=8.5, color=BLUE)
        panel(ax, letter, f"{COHORTS[cohort]}   {len(cal):,} calibrated / {len(df):,} scored")
    axes[0].set_ylabel("Rewiring-null z")
    fig.legend(handles=[
        Line2D([],[],marker="o",ls="",color=GREY,label="Other calibrated pathways"),
        Line2D([],[],marker="o",ls="",color=BLUE,label="BH q < 0.05"),
        Line2D([],[],marker="o",ls="",color=ORANGE,label="WP_CILIOPATHIES")],
        loc="lower center", bbox_to_anchor=(.5,.055), ncol=3, frameon=False, fontsize=9)
    fig.text(.5, .017, "WP_CILIOPATHIES is first by score and null z in each cohort. Its empirical p is 1/10,001 in both.",
             ha="center", fontsize=8.8, color="#4C5861")
    save(fig, outdir, "fig9_rank_vs_nullz", dpi)


def figure10(outdir, dpi):
    df = pd.read_csv(DATA / "kf_chd_fisher_m3_comparison.csv")
    summary = load_json(DATA / "kf_chd_fisher_m3_comparison_summary.json")
    refs = set((FROZEN / "kf_chd_cilia_reference.txt").read_text().split())
    rho = df.bifo_rank.corr(df.fisher_rank, method="spearman")
    assert np.isclose(rho, summary["spearman_rho_full_intersection"])
    jaccard = {}
    for n in (10, 100):
        a = set(df.nsmallest(n,"bifo_rank").pathway_id)
        b = set(df.nsmallest(n,"fisher_rank").pathway_id)
        jaccard[n] = len(a & b) / len(a | b)
        assert np.isclose(jaccard[n], summary["topn_jaccard"][f"top_{n}"])
    colors = {"HALLMARK":"#B94B40", "REACTOME":BLUE, "WP":TEAL,
              "KEGG":"#DF9230", "BIOCARTA":"#8866B7", "PID":"#937058"}
    fig, ax = plt.subplots(figsize=(8.6, 7.4))
    fig.subplots_adjust(left=.11, right=.81, bottom=.11, top=.78)
    fig.suptitle("KF-CHD comparison with Fisher enrichment", x=.07, y=.98,
                 ha="left", fontsize=15, color=NAVY, fontweight="bold")
    fig.text(.07, .932, "MSigDB v7.4 canonical pathways   |   canonical M3 analysis", fontsize=9.5, color="#4C5861")
    fig.text(.07, .89, f"{len(df):,} shared pathways   |   Spearman ρ = {rho:.2f}", fontsize=10.5, color=NAVY)
    fig.text(.07, .849, f"Jaccard overlap   top 10 = {jaccard[10]:.2f}   |   top 100 = {jaccard[100]:.2f}",
             fontsize=10, color="#4C5861")
    for prefix, color in colors.items():
        sel = df[df.pathway_id.str.startswith(prefix + "_")]
        ax.scatter(sel.bifo_rank, sel.fisher_rank, c=color, s=10, alpha=.48, linewidths=0, label=prefix)
    ref = df[df.concept_id.isin(refs)]
    ax.scatter(ref.bifo_rank, ref.fisher_rank, s=38, facecolors="none", edgecolors=NAVY, lw=.8, zorder=3)
    ax.plot([1, 2200], [1, 2200], color="#8E9AA3", lw=.8, ls="--")
    annotations = [
        ("WP_CILIOPATHIES", (.98,.94), "right", "WP_CILIOPATHIES\nrank 1 in both"),
        ("REACTOME_DISEASES_OF_METABOLISM", (.63,.79), "left", "Diseases of metabolism\nrank 2 in both"),
        ("WP_JOUBERT_SYNDROME", (.32,.69), "left", "Joubert syndrome\nBIFO 13 / Fisher 3"),
        ("REACTOME_CILIUM_ASSEMBLY", (.28,.49), "left", "Cilium assembly\nBIFO 33 / Fisher 36"),
    ]
    for name, pos, align, label in annotations:
        row = df[df.pathway_id == name].iloc[0]
        ax.scatter(row.bifo_rank, row.fisher_rank, s=50, c=colors[name.split("_")[0]], ec="white", lw=.5, zorder=4)
        ax.annotate(label, (row.bifo_rank, row.fisher_rank), xytext=pos, textcoords="axes fraction",
                    ha=align, va="top", fontsize=8.3, color=NAVY,
                    bbox={"boxstyle":"round,pad=.3","fc":"white","ec":"#BBC5CC","lw":.6},
                    arrowprops={"arrowstyle":"-","color":"#6F7F8A","lw":.6}, zorder=5)
    rank_axes(ax)
    ax.set_xlabel("BIFO-PPR rank within the shared pathways", fontsize=10)
    ax.set_ylabel("Fisher rank within the shared pathways", fontsize=10)
    ax.legend(loc="center left", bbox_to_anchor=(1.01,.54), title="Pathway source",
               frameon=False, markerscale=1.8, fontsize=8.5, title_fontsize=9)
    fig.text(.825, .25, "Open rings mark\nthe 17 cilia\nreference pathways.\n\nRank 1 appears\nat the upper right.",
             fontsize=8.3, color="#4C5861", linespacing=1.5)
    fig.text(.5, .023, "Ranks are recomputed within the intersection of 1,988 BIFO pathways and 2,619 Fisher pathways.",
             ha="center", fontsize=8.1, color="#4C5861")
    save(fig, outdir, "fig10_fisher_vs_bifo_scatter", dpi)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "content/images")
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--figures", nargs="+", choices=["2","4","7","8","9","10"],
                        default=["2","4","7","8","9","10"])
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":9,
                         "axes.titlesize":11, "axes.labelsize":10,
                         "xtick.labelsize":8.5, "ytick.labelsize":8.5,
                         "figure.facecolor":"white", "savefig.facecolor":"white"})
    validate_sources()
    for number in args.figures:
        globals()[f"figure{number}"](args.output_dir, args.dpi)


if __name__ == "__main__":
    main()
