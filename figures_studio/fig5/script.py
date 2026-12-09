import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd

sys.path.insert(0, r"<LOCAL_WORKSPACE_REDACTED>")
from q1_figure_kit import OI, add_clean_lateral_callout, apply_style, export_figure, place_top_legend, style_axes

DATA_CSV = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OUT_BASE = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OVERLEAF = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")

apply_style(preset="springer_snjnl", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=8.5)

df = pd.read_csv(DATA_CSV)
pairs = [
    (0.15, 0.50, r"$p = 0.15, p_s = 0.50$", OI["blue"], "o"),
    (0.15, 0.75, r"$p = 0.15, p_s = 0.75$", OI["orange"], "s"),
    (0.35, 0.50, r"$p = 0.35, p_s = 0.50$", OI["green"], "^"),
    (0.35, 0.75, r"$p = 0.35, p_s = 0.75$", OI["purple"], "D"),
]

fig, ax = plt.subplots(figsize=(6.35, 3.25))
dodge = {2: -0.028, 3: 0.028}
for pval, ps, lbl, col, mk in pairs:
    for cval, ls in [(2, "-"), (3, "--")]:
        grp = df[(df.p == pval) & (df.p_s == ps) & (df.c == cval)].sort_values("n")
        ax.plot(grp.n + dodge[cval], grp.advantage_asap_over_opt, color=col, ls=ls, lw=1.7, marker=mk, markersize=4.8,
                markeredgecolor="white", markeredgewidth=0.55, zorder=3)

add_clean_lateral_callout(ax, (6.0 + dodge[2], 1.4215), (5.38, 1.4215), r"Peak ratio $1.422$ ($n=6$)", color=OI["green"], side="left", shrinkB=5, fontsize=8.5)

handles = [
    Line2D([], [], color=col, ls="-", lw=1.8, marker=mk, markersize=5.0, label=lbl)
    for _, _, lbl, col, mk in pairs
] + [
    Line2D([], [], color=OI["slate"], ls="-", lw=1.7, label=r"Cutoff $c=2$"),
    Line2D([], [], color=OI["slate"], ls="--", lw=1.7, label=r"Cutoff $c=3$"),
]

ax.set_xticks([3, 4, 5, 6])
ax.set_xlim(2.84, 6.16)
ax.set_ylim(0.985, 1.495)
ax.set_xlabel("Number of elementary segments $n$")
ax.set_ylabel(r"Policy advantage $\tau_n^{\mathrm{asap}} / \tau_n^*$")
style_axes(ax, grid="major")
fig.tight_layout()
place_top_legend(fig, handles=handles, labels=[h.get_label() for h in handles], ncol=3, y=1.01, fontsize=8.5, columnspacing=0.8)

export_figure(fig, OUT_BASE / "fig5", "fig5", overleaf_pdf=OVERLEAF / "fig5.pdf", source_csvs=[DATA_CSV], preset="springer_snjnl", dpi=600)
