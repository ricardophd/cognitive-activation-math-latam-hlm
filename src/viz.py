"""Publication-quality figures (300 dpi, serif, APA-consistent)."""
from __future__ import annotations
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY, RUST, GREY = "#1f3a5f", "#b5493a", "#8a8a8a"

plt.rcParams.update({
    "font.family": "serif", "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#333333",
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
})


def forest_country_slopes(meta_df, meta, path):
    """Figure 1: country-specific cognitive-activation slopes with pooled estimate."""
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
    ax.text(0.02, 0.02,
            f"Random-effects pooled: {meta['pooled']:.1f} "
            f"[{meta['pooled_lo']:.1f}, {meta['pooled_hi']:.1f}]\n"
            f"$I^2$ = {meta['I2']:.0f}%   (k = {meta['k']})",
            transform=ax.transAxes, color=RUST, fontsize=8.5, va="bottom",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=RUST, alpha=0.9))
    fig.suptitle("Figure 1. Country-specific associations of cognitive activation "
                 "with achievement", fontsize=10.5, fontweight="bold",
                 x=0.02, ha="left", y=1.02)
    fig.savefig(path); plt.close(fig)


def coefficient_plot(m3, path):
    """Figure 2: Model 3 coefficients with 95% intervals."""
    spec = [("z_EFMAT", "Math self-efficacy (student)"), ("z_ISECF", "Student SES"),
            ("z_SES_sch", "School mean SES"), ("z_AAEMA", "Support for learning (student)"),
            ("z_ORGMA", "Class organization (student)"), ("z_DISMA", "Disruption, math (student)"),
            ("z_DISPR", "Disruption (teacher)"), ("z_ACCPP", "Cognitive activation (teacher)"),
            ("C(REPC)[T.1.0]", "Repeated a grade"), ("C(PREE)[T.1.0]", "Attended preschool"),
            ("C(SEX)[T.1.0]", "Female"), ("z_clsize", "Class size"),
            ("z_t_exp", "Teacher experience"), ("t_degree", "Teacher has degree")]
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
    ax.set_title("Figure 2\nMultilevel predictors of sixth-grade math achievement (Model 3)",
                 fontsize=10.5, loc="left", fontweight="bold")
    fig.savefig(path); plt.close(fig)


def interaction_plot(m4, path, intercept=700.0):
    """Figure 3: self-efficacy slope at three levels of cognitive activation."""
    b_e = m4["z_EFMAT"]["b"]; b_a = m4["z_ACCPP"]["b"]
    b_i = m4["z_ACCPP:z_EFMAT"]["b"]
    xe = np.linspace(-2, 2, 50)
    fig, ax = plt.subplots(figsize=(5.6, 4.4))
    for act, c, ls, lbl in [(-1, NAVY, "-", "Low activation (-1 SD)"),
                            (0, GREY, "--", "Mean activation"),
                            (1, RUST, "-", "High activation (+1 SD)")]:
        ax.plot(xe, intercept + b_e * xe + b_a * act + b_i * act * xe,
                color=c, ls=ls, lw=1.8, label=lbl)
    ax.set_xlabel("Student mathematics self-efficacy (SD)")
    ax.set_ylabel("Predicted math achievement")
    ax.legend(fontsize=8.3, frameon=False, loc="upper left")
    ax.set_title("Figure 3\nCognitive activation dampens the self-efficacy-achievement slope",
                 fontsize=10.5, loc="left", fontweight="bold")
    fig.savefig(path); plt.close(fig)


def ecological_scatter(table1, path):
    """Figure 4: country means of cognitive activation against achievement."""
    t = table1[table1["Country"] != "Pooled"]
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.scatter(t["ACCPP"], t["MAT"], color=NAVY, s=30, zorder=3)
    for _, r in t.iterrows():
        ax.annotate(r["Country"], (r["ACCPP"], r["MAT"]), fontsize=7.5,
                    xytext=(3, 2), textcoords="offset points")
    z = np.polyfit(t["ACCPP"], t["MAT"], 1)
    xx = np.linspace(t["ACCPP"].min(), t["ACCPP"].max(), 10)
    ax.plot(xx, np.polyval(z, xx), color=RUST, lw=1.4, ls="--")
    r = np.corrcoef(t["ACCPP"], t["MAT"])[0, 1]
    ax.text(0.03, 0.05, f"r = {r:.2f}", transform=ax.transAxes, color=RUST, fontsize=9)
    ax.set_xlabel("Country mean teacher cognitive activation (SD)")
    ax.set_ylabel("Country mean math achievement")
    ax.set_title("Figure 4\nAt the country level, cognitive activation is unrelated to achievement",
                 fontsize=10.5, loc="left", fontweight="bold")
    fig.savefig(path); plt.close(fig)


def variance_bar(icc, path):
    """Figure 5: three-level variance decomposition."""
    parts = [("Between countries", icc["icc_country"], RUST),
             ("Between schools\n(within country)", icc["icc_school"], NAVY),
             ("Within schools\n(students)", 1 - icc["icc_between"], GREY)]
    fig, ax = plt.subplots(figsize=(5.2, 1.9))
    left = 0
    for _, v, c in parts:
        ax.barh(0, v, left=left, color=c, edgecolor="white")
        ax.text(left + v / 2, 0, f"{v*100:.0f}%", ha="center", va="center",
                color="white", fontsize=9, fontweight="bold")
        left += v
    ax.set_xlim(0, 1); ax.set_ylim(-0.5, 0.6); ax.axis("off")
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in parts],
              [p[0] for p in parts], ncol=3, fontsize=7.5, frameon=False,
              loc="upper center", bbox_to_anchor=(0.5, -0.05))
    ax.set_title("Figure 5. Variance decomposition of math achievement",
                 fontsize=10, loc="left", fontweight="bold")
    fig.savefig(path); plt.close(fig)
