"""Publication figures (600 dpi LZW TIFF, serif).

Titles and legend boxes are deliberately left out: the manuscript captions carry
them. Figure numbers follow the manuscript.
"""
from __future__ import annotations
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

NAVY, RUST, GREY = "#1f3a5f", "#b5493a", "#8a8a8a"

plt.rcParams.update({
    "font.family": "serif", "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#333333",
    "figure.dpi": 100, "savefig.dpi": 600, "savefig.bbox": "tight",
})


def save_tiff(fig, path):
    fig.savefig(path, format="tiff", pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    with Image.open(path) as im:  # journals expect RGB, not RGBA
        rgb = im.convert("RGB")
    rgb.save(path, compression="tiff_lzw", dpi=(600, 600))


def forest_country_slopes(meta_df, meta, path):
    """Figure 5: country-specific cognitive-activation slopes with pooled estimate."""
    cn = meta_df["country"].tolist()
    b = meta_df["b"].to_numpy()
    se = meta_df["se"].to_numpy()
    y = np.arange(len(cn))
    fig, ax = plt.subplots(figsize=(6.3, 5.4))
    ax.axvline(0, color=GREY, lw=1, ls="--")
    ax.axvspan(meta["pooled_lo"], meta["pooled_hi"], color=RUST, alpha=0.12)
    ax.axvline(meta["pooled"], color=RUST, lw=1.5)
    ax.errorbar(b, y, xerr=1.96 * se, fmt="o", color=NAVY, ecolor=NAVY,
                ms=5, capsize=2, lw=1)
    ax.set_yticks(y); ax.set_yticklabels(cn); ax.set_ylim(-0.7, len(cn) - 0.3)
    ax.set_xlabel("Adjusted association of cognitive activation with\n"
                  "math achievement (points per SD)")
    save_tiff(fig, path)


def coefficient_plot(m3, path):
    """Figure 4: Model 3 coefficients with 95% intervals."""
    spec = [("z_EFMAT", "Math self-efficacy (student)"), ("z_ISECF", "Student SES"),
            ("z_SES_sch", "School mean SES"), ("z_AAEMA", "Support for learning (student)"),
            ("z_ORGMA", "Class organization (student)"), ("z_DISMA", "Disruption, math (student)"),
            ("z_DISPR", "Disruption (teacher)"), ("z_ACCPP", "Cognitive activation (teacher)"),
            ("C(REPC)[T.1.0]", "Repeated a grade"), ("C(PREE)[T.1.0]", "Attended preschool"),
            ("C(SEX)[T.1.0]", "Female"), ("z_clsize", "Class size"),
            ("z_t_exp", "Teacher experience"), ("t_degree", "Teacher has qualification")]
    spec = [(k, l) for k, l in spec if k in m3]
    bs = [m3[k]["b"] for k, _ in spec]
    order = np.argsort(bs)
    labs = [spec[i][1] for i in order]
    bs = [m3[spec[i][0]]["b"] for i in order]
    los = [m3[spec[i][0]]["lo"] for i in order]
    his = [m3[spec[i][0]]["hi"] for i in order]
    y = np.arange(len(labs))
    cols = [RUST if "Cognitive activation" in l else (NAVY if bs[i] >= 0 else "#c77")
            for i, l in enumerate(labs)]
    fig, ax = plt.subplots(figsize=(6.3, 5.0))
    ax.axvline(0, color=GREY, lw=1, ls="--")
    for i in range(len(labs)):
        ax.plot([los[i], his[i]], [y[i], y[i]], color=cols[i], lw=1.4)
        ax.plot(bs[i], y[i], "o", color=cols[i], ms=5)
    ax.set_yticks(y); ax.set_yticklabels(labs, fontsize=9)
    ax.set_xlabel("Adjusted association with math achievement (points per SD)")
    save_tiff(fig, path)


def interaction_plot(m4, path):
    """Figure 6: self-efficacy slope at three levels of cognitive activation."""
    b_e = m4["z_EFMAT"]["b"]; b_a = m4["z_ACCPP"]["b"]
    b_i = m4["z_ACCPP:z_EFMAT"]["b"]
    intercept = m4["_ref_intercept"]  # prediction with covariates at their means
    xe = np.linspace(-2, 2, 50)
    fig, ax = plt.subplots(figsize=(5.6, 4.4))
    for act, c, ls, lbl in [(-1, NAVY, "-", "Low activation (-1 SD)"),
                            (0, GREY, "--", "Mean activation"),
                            (1, RUST, "-", "High activation (+1 SD)")]:
        ax.plot(xe, intercept + b_e * xe + b_a * act + b_i * act * xe,
                color=c, ls=ls, lw=1.8)
        ax.annotate(lbl, (xe[-1], intercept + b_e * xe[-1] + b_a * act + b_i * act * xe[-1]),
                    xytext=(5, 0), textcoords="offset points", va="center",
                    fontsize=8.3, color=c)
    ax.set_xlabel("Student mathematics self-efficacy (SD)")
    ax.set_ylabel("Predicted math achievement")
    save_tiff(fig, path)


def ecological_scatter(table1, path):
    """Figure 2: country means of cognitive activation against achievement."""
    t = table1[table1["Country"] != "Pooled"]
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.scatter(t["ACCPP"], t["MAT"], color=NAVY, s=30, zorder=3)
    for _, r in t.iterrows():
        left = r["Country"] == "MEX"  # MEX and PER nearly coincide
        ax.annotate(r["Country"], (r["ACCPP"], r["MAT"]), fontsize=7.5,
                    xytext=(-4 if left else 4, 2), textcoords="offset points",
                    ha="right" if left else "left")
    z = np.polyfit(t["ACCPP"], t["MAT"], 1)
    xx = np.linspace(t["ACCPP"].min(), t["ACCPP"].max(), 10)
    ax.plot(xx, np.polyval(z, xx), color=RUST, lw=1.4, ls="--")
    r = np.corrcoef(t["ACCPP"], t["MAT"])[0, 1]
    ax.text(0.03, 0.05, f"r = {r:.2f}", transform=ax.transAxes, color=RUST, fontsize=9)
    ax.set_xlabel("Country mean teacher cognitive activation (SD)")
    ax.set_ylabel("Country mean math achievement")
    save_tiff(fig, path)


def variance_bar(icc, path):
    """Figure 3: three-level variance decomposition."""
    parts = [("Between\ncountries", icc["icc_country"], RUST),
             ("Between schools\n(within country)", icc["icc_school"], NAVY),
             ("Within schools\n(students)", 1 - icc["icc_between"], GREY)]
    fig, ax = plt.subplots(figsize=(5.2, 1.9))
    left = 0
    for _, v, c in parts:
        ax.barh(0, v, left=left, color=c, edgecolor="white")
        ax.text(left + v / 2, 0, f"{v*100:.0f}%", ha="center", va="center",
                color="white", fontsize=9, fontweight="bold")
        left += v
    left = 0
    for name, v, c in parts:
        ax.text(left + v / 2, -0.52, name, ha="center", va="top", fontsize=8, color="#222222")
        left += v
    ax.set_xlim(0, 1); ax.set_ylim(-1.1, 0.45); ax.axis("off")
    save_tiff(fig, path)
