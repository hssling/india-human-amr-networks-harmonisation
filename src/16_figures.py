"""Figures 2 and 3 (plan section 8). Okabe-Ito colours (colour-blind safe); markers carry identity too.

Run: python -I src/16_figures.py -> outputs/figures/fig2_agreement.(png|pdf), fig3_sdg.(png|pdf)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from hnet import REPO_ROOT  # noqa: E402

OUT = REPO_ROOT / "outputs"
FIG = OUT / "figures"
BLUE, ORANGE, GREY, INK = "#0072B2", "#D55E00", "#7F7F7F", "#222222"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#666666", "axes.labelcolor": INK})


def fig2() -> None:
    m = pd.read_csv(OUT / "g2_cells.csv")
    m = m[m["glass"]]  # primary analysis: GLASS 2023 pathogen-antimicrobial combinations (DEV-10)
    m["r_mid"] = (m["r_lo"] + m["r_hi"]) / 2
    m["mean"] = (m["r_mid"] + m["ns"]) / 2
    fig, ax = plt.subplots(figsize=(6.3, 4.6))
    for lvl, y, ls in ((0, 0, "-"), (5, 5, ":"), (-5, -5, ":"), (10, 10, "--"), (-10, -10, "--")):
        ax.axhline(y, color="#BBBBBB" if lvl else "#888888", lw=0.8, ls=ls, zorder=0)
    for pt, colour, marker, label in (("constructed", GREY, "o", "Constructed pair (genus or pooled specimens)"),
                                      ("direct", BLUE, "D", "Direct pair (same species and specimen)")):
        s = m[m["pair_type"] == pt]
        ax.scatter(s["mean"], s["diff_pp"], s=16 if pt == "direct" else 12, c=colour, marker=marker,
                   edgecolors="white", linewidths=0.4, label=f"{label} (n = {len(s)})", zorder=2 if pt == "direct" else 1)
    ax.set_xlabel("Mean of NARS-Net %R and AMRSN %non-susceptible (%)")
    ax.set_ylabel("AMRSN %NS minus NARS-Net %R (percentage points)")
    ax.text(101, 5, "±5", va="center", fontsize=7, color="#888888")
    ax.text(101, 10, "±10", va="center", fontsize=7, color="#888888")
    ax.set_xlim(0, 105)
    ax.legend(frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"fig2_agreement.{ext}", dpi=300)
    plt.close(fig)


def fig3() -> None:
    g = pd.read_csv(OUT / "g3.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 4.2), sharey=False)
    panels = (("AMR_INFECT_ECOLI", "A  E. coli, blood: 3rd-generation cephalosporin"),
              ("AMR_INFECT_MRSA", "B  S. aureus, blood: MRSA"))
    for ax, (ind, title) in zip(axes, panels):
        s = g[g["indicator"] == ind]
        sdg = s.drop_duplicates("year")[["year", "sdg"]].sort_values("year")
        ax.plot(sdg["year"], sdg["sdg"], color=INK, marker="s", ms=4, lw=1.2, label="India SDG 3.d.2 (WHO GHO)",
                zorder=3)
        offsets = {"ceftriaxone": -0.12, "cefotaxime": 0.12, "cefoxitin": 0.0, "oxacillin": 0.12}
        n = s[s["candidate"] == "NARS-Net"]
        for abx, part in n.groupby("antibiotic"):
            x = part["year"] + offsets.get(abx, 0)
            ax.errorbar(x, (part["lo"] + part["hi"]) / 2, yerr=(part["hi"] - part["lo"]) / 2, capsize=2.5, fmt="o", ms=4,
                        color=BLUE, mfc=BLUE if abx in ("ceftriaxone", "cefoxitin") else "white", lw=1,
                        label=f"NARS-Net %R ({abx})")
        a = s[s["candidate"].str.startswith("AMRSN")]
        for abx, part in a.groupby("antibiotic"):
            ax.scatter(part["year"] + 0.25, part["hi"], marker="v", s=26, color=ORANGE,
                       facecolors=ORANGE if abx in ("ceftriaxone", "cefoxitin") else "white",
                       label=f"AMRSN upper bound, 100−%S ({abx})")
        ax.set_title(title, fontsize=8.5, loc="left")
        ax.set_xticks(range(2017, 2024))
        ax.set_xlim(2016.5, 2023.6)
        ax.set_ylabel("Per cent")
    h, lab = [], []
    for ax in axes:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in lab:
                h.append(hh)
                lab.append(ll)
    fig.legend(h, lab, loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0.01, 0.2, 0.99, 1))
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"fig3_sdg.{ext}", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    fig2()
    fig3()
    print("ok")


def fig1() -> None:
    """Named sites per report year in each network (lower panel) and the events that frame India's GLASS reporting
    (upper strip)."""
    s = pd.read_csv(OUT / "site_overlap.csv")
    sdg = pd.read_csv(REPO_ROOT / "data" / "sdg_values.csv")
    fig, (top, ax) = plt.subplots(2, 1, figsize=(7.0, 4.6), sharex=True, gridspec_kw={"height_ratios": [1, 3.2]})
    w = 0.38
    n = s.dropna(subset=["narsnet_named_sites"])
    a = s.dropna(subset=["amrsn_named_sites"])
    ax.bar(n["year"] - w / 2, n["narsnet_named_sites"], width=w, color=BLUE, label="NARS-Net (NCDC)")
    ax.bar(a["year"] + w / 2, a["amrsn_named_sites"], width=w, color=ORANGE, label="AMRSN (ICMR)")
    for y, v in zip(n["year"], n["narsnet_named_sites"]):
        ax.text(y - w / 2, v + 0.8, "list as\nimage" if v == 0 else f"{int(v)}", ha="center", fontsize=6.5, color=INK)
    for y, v in zip(a["year"], a["amrsn_named_sites"]):
        ax.text(y + w / 2, v + 0.8, f"{int(v)}", ha="center", fontsize=6.5, color=INK)
    ax.set_ylim(0, 66)
    ax.set_ylabel("Named participating sites")
    ax.set_xlabel("Report year")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", title="Shared institutions in any year: none",
              title_fontsize=7.5, alignment="left")
    y0, y1 = int(sdg["year"].min()), int(sdg["year"].max())
    top.plot([y0 - 0.4, y1 + 0.4], [0.3, 0.3], color=INK, lw=4, solid_capstyle="butt")
    top.text(y0 - 0.4, 0.55, f"India SDG 3.d.2 values in the WHO Global Health Observatory ({y0}-{y1})", fontsize=7,
             color=INK)
    for x, lab in ((2017.25, "Apr-Jul 2017: NAP-AMR;\nNCDC named GLASS coordinating centre"),
                   (2025.85, "Nov 2025:\nNAP-AMR 2.0")):
        top.plot([x], [0.95], marker="v", color=INK, ms=6)
        top.text(x + 0.12, 0.95, lab, fontsize=6.5, color=INK, va="center")
    top.set_ylim(0, 1.3)
    top.axis("off")
    ax.set_xlim(2016.4, 2026.9)
    ax.set_xticks(range(2017, 2026))
    fig.tight_layout(h_pad=0.2)
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"fig1_timeline.{ext}", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
