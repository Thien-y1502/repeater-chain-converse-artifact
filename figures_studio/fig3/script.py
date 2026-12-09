import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

sys.path.insert(0, r"<LOCAL_WORKSPACE_REDACTED>")
from q1_figure_kit import OI, apply_style, export_figure, ortho_callout, place_top_legend, style_axes

DATA_CSV = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OUT_BASE = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OVERLEAF = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")

apply_style(preset="springer_snjnl")
plt.rcParams.update({
    "font.size": 10.8,
    "axes.titlesize": 11.0,
    "axes.labelsize": 10.8,
    "xtick.labelsize": 10.2,
    "ytick.labelsize": 10.2,
    "legend.fontsize": 9.6,
})

df = pd.read_csv(DATA_CSV)
sub = df[df["p"] == 0.35].copy()

configs = [
    (0.50, 2, r"$p_s = 0.50, c = 2$", OI["blue"], "o"),
    (0.50, 3, r"$p_s = 0.50, c = 3$", OI["orange"], "s"),
    (0.75, 2, r"$p_s = 0.75, c = 2$", OI["green"], "^"),
    (0.75, 3, r"$p_s = 0.75, c = 3$", OI["purple"], "D"),
]

fig, ax = plt.subplots(figsize=(7.6, 4.3))
for ps, cval, lbl, col, mk in configs:
    grp = sub[(sub.p_s == ps) & (sub.c == cval)].sort_values("n")
    ax.plot(grp.n, grp.tau_opt, color=col, ls="-", lw=2.0, marker=mk, markersize=6.2,
            markeredgecolor="white", markeredgewidth=0.6, label=lbl, zorder=4)
    ax.plot(grp.n, grp.L_n, color=col, ls="--", lw=1.7, marker=mk, markersize=5.8,
            markerfacecolor="white", markeredgewidth=1.4, zorder=3)

# Style legend entries + config handles
cfg_handles = [
    Line2D([], [], color=col, ls="-", lw=2.0, marker=mk, markersize=5.8, label=lbl)
    for _, _, lbl, col, mk in configs
] + [
    Line2D([], [], color=OI["slate"], ls="-", lw=2.0, marker="o", markersize=5.5, label=r"Exact optimum $\tau_n^*$"),
    Line2D([], [], color=OI["slate"], ls="--", lw=1.7, marker="o", markersize=5.5, markerfacecolor="white", label=r"LP converse $L_n$"),
]

ax.set_yscale("log")
ax.set_xticks([3, 4, 5, 6])
ax.set_xlim(2.88, 6.12)
ax.set_ylim(6.5, 580.0)
ax.set_xlabel("Number of elementary segments $n$")
ax.set_ylabel("Expected rounds / lower bound (log scale)")
style_axes(ax, grid="major")
fig.tight_layout()
place_top_legend(fig, handles=cfg_handles, labels=[h.get_label() for h in cfg_handles], ncol=3, y=0.93, top_margin=0.84)

export_figure(fig, OUT_BASE / "fig3", "fig3", overleaf_pdf=OVERLEAF / "fig3.pdf", source_csvs=[DATA_CSV], preset="springer_snjnl", dpi=600)
