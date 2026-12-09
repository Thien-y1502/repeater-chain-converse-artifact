import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd

sys.path.insert(0, r"<LOCAL_WORKSPACE_REDACTED>")
from q1_figure_kit import OI, apply_style, export_figure, place_top_legend, style_axes

DATA_CSV = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OUT_BASE = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OVERLEAF = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")

apply_style(preset="springer_snjnl", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=8.5)

df = pd.read_csv(DATA_CSV)
sub = df[df["p"] == 0.35].copy()

configs = [
    (0.50, 2, r"$p_s = 0.50, c = 2$", OI["blue"], "o"),
    (0.50, 3, r"$p_s = 0.50, c = 3$", OI["orange"], "s"),
    (0.75, 2, r"$p_s = 0.75, c = 2$", OI["green"], "^"),
    (0.75, 3, r"$p_s = 0.75, c = 3$", OI["purple"], "D"),
]

fig, ax = plt.subplots(figsize=(6.35, 3.25))
for ps, cval, lbl, col, mk in configs:
    grp = sub[(sub.p_s == ps) & (sub.c == cval)].sort_values("n")
    ax.plot(grp.n, grp.tau_opt, color=col, ls="-", lw=1.8, marker=mk, markersize=4.8,
            markeredgecolor="white", markeredgewidth=0.55, label=lbl, zorder=4)
    ax.plot(grp.n, grp.L_n, color=col, ls="--", lw=1.5, marker=mk, markersize=6.4,
            markerfacecolor="white", markeredgewidth=1.35, zorder=3)

cfg_handles = [
    Line2D([], [], color=col, ls="-", lw=1.8, marker=mk, markersize=5.0, label=lbl)
    for _, _, lbl, col, mk in configs
] + [
    Line2D([], [], color=OI["slate"], ls="-", lw=1.8, marker="o", markersize=4.8, label=r"Exact optimum $\tau_n^*$"),
    Line2D([], [], color=OI["slate"], ls="--", lw=1.5, marker="o", markersize=6.2, markerfacecolor="white", markeredgewidth=1.35, label=r"LP converse $L_n$"),
]

ax.set_yscale("log")
ax.set_xticks([3, 4, 5, 6])
ax.set_xlim(2.86, 6.14)
ax.set_ylim(6.5, 580.0)
ax.set_xlabel(r"Number of elementary segments $n$ ($p = 0.35$)")
ax.set_ylabel("Expected rounds / lower bound (log scale)")
style_axes(ax, grid="major")
fig.tight_layout()
place_top_legend(fig, handles=cfg_handles, labels=[h.get_label() for h in cfg_handles], ncol=3, y=1.01, fontsize=8.5, columnspacing=0.8)

export_figure(fig, OUT_BASE / "fig3", "fig3", overleaf_pdf=OVERLEAF / "fig3.pdf", source_csvs=[DATA_CSV], preset="springer_snjnl", dpi=600)
