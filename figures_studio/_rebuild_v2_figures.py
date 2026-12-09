"""Rebuild all 5 V2 publication figures for 24_J33_Repeater_Converse."""
from __future__ import annotations

import pathlib
import subprocess
import sys

from PIL import Image, ImageDraw

STUDIO_V2 = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
sys.path.insert(0, str(STUDIO_V2))
from compile_tikz import compile_tikz  # noqa: E402

PAPER = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
FIG_STUDIO = PAPER / "figures_studio"
OVERLEAF = PAPER / "overleaf_package"


def build_tikz_diagrams() -> None:
    fig1_tex = r"""\documentclass[border=6pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,calc}
\definecolor{oiBlue}{HTML}{0072B2}
\definecolor{oiOrange}{HTML}{D55E00}
\definecolor{oiGreen}{HTML}{009E73}
\definecolor{oiSlate}{HTML}{334155}
\begin{document}
\begin{tikzpicture}[
  x=1cm, y=1cm, >=Latex, font=\normalsize,
  nd/.style={circle, draw=oiBlue, fill=oiBlue!8, line width=0.95pt, minimum size=7.2mm, inner sep=0pt},
  bx/.style={draw=#1, fill=#1!8, rounded corners=2pt, line width=0.95pt, align=center, inner sep=5pt},
  arr/.style={-{Latex[length=2.2mm]}, line width=0.95pt, color=oiSlate}
]
% Top physical model banner
\node[draw=oiSlate!65, fill=oiSlate!4, rounded corners=2pt, line width=0.8pt, inner sep=4pt, anchor=center]
  (banner) at (4.5, 2.55) {Elementary generation $p$ on empty segments;\quad swap $p_s$ at eligible nodes};

% Six elementary segments (nodes 0..6)
\node[anchor=east, font=\small, text=oiSlate] at (-0.35, 1.30) {Chain ($n=6$)};
\foreach \k in {0,1,2,3,4,5,6} {
  \node[nd] (n\k) at (1.5*\k, 1.30) {\k};
}
\foreach \a/\b in {0/1,1/2,2/3,3/4,4/5,5/6} {
  \draw[line width=1.8pt, color=oiBlue] (n\a) -- (n\b);
}

% Bottom control blocks connected orthogonally
\node[bx=oiGreen, minimum width=36mm, minimum height=12mm] (store) at (1.8, -0.55)
  {Stored link state\\$(i,j,a),\; a \le c$};
\node[bx=oiOrange, minimum width=36mm, minimum height=12mm] (ctrl) at (7.4, -0.55)
  {Controller\\discard / swap};

% Orthogonal connections
\draw[arr, dashed] (n1.south) -- ++(0,-0.45) -| (store.north);
\draw[arr] (store.east) -- (ctrl.west) node[midway, above=2pt, font=\small] {observations};
\draw[arr] (ctrl.north) -- (7.4, 0.90) node[midway, right=3pt, font=\small] {actions};
\end{tikzpicture}
\end{document}
"""

    fig2_tex = r"""\documentclass[border=6pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta}
\definecolor{oiBlue}{HTML}{0072B2}
\definecolor{oiGreen}{HTML}{009E73}
\definecolor{oiSlate}{HTML}{334155}
\definecolor{oiGrey}{HTML}{64748B}
\begin{document}
\begin{tikzpicture}[x=1.0cm, y=0.95cm, >=Latex, font=\normalsize]
% Round axis
\draw[-{Latex[length=2.3mm]}, line width=0.95pt, color=oiSlate] (0.5, 0) -- (12.2, 0) node[right=3pt] {Round};

% Ticks
\draw[line width=0.9pt] (2.2, 0.14) -- (2.2, -0.14) node[below=3pt] {$t_0$};
\draw[line width=0.9pt] (4.8, 0.14) -- (4.8, -0.14) node[below=3pt] {$t_0 + w - 1$};
\draw[line width=0.9pt] (6.8, 0.14) -- (6.8, -0.14) node[below=3pt] {$t_0 + w$};
\draw[line width=0.9pt] (11.2, 0.14) -- (11.2, -0.14) node[below=3pt] {$t_0 + H$};

% Vertical guide dashed lines
\draw[dashed, color=oiGrey, line width=0.85pt] (2.2, 0.14) -- (2.2, 2.35);
\draw[dashed, color=oiGrey, line width=0.85pt] (6.8, 0.14) -- (6.8, 2.35);

% Old-memory influence interval [t_0, t_0+w-1]
\draw[line width=6pt, color=oiBlue!65] (2.2, 0.95) -- (4.8, 0.95);
\node[anchor=east, text=oiBlue!90!black] at (2.00, 0.95) {Old-memory window};

% Certified event interval [t_0+w, t_0+H]
\draw[line width=6pt, color=oiGreen] (6.8, 1.50) -- (11.2, 1.50);
\node[anchor=south, text=oiGreen!85!black] at (9.00, 1.72) {Certified delivery event};

% Callout box cleanly separated above Certified delivery event
\node[draw=oiGreen!75!black, fill=oiGreen!7, rounded corners=2pt, line width=0.8pt, inner sep=4pt, align=center, font=\small]
  at (9.05, 2.88) {Every contributing elementary link\\was generated strictly after $t_0$};
\end{tikzpicture}
\end{document}
"""

    for name, code in [("fig1", fig1_tex), ("fig2", fig2_tex)]:
        d = FIG_STUDIO / name
        d.mkdir(parents=True, exist_ok=True)
        tex_path = d / f"{name}.tex"
        tex_path.write_text(code, encoding="utf-8")
        res = compile_tikz(tex_path, d, stem=name, overleaf_pdf=OVERLEAF / f"{name}.pdf", dpi=600)
        print(f"[TikZ] {name}:", res["outputs"]["pdf"]["file"])


COMMON_HEADER = '''import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\\AI_WORK\\Fix_paper\\Q1_UPGRADE_202612\\_SHARED_Q1_STUDIO_V2")
from q1_figure_kit import OI, add_clean_lateral_callout, apply_style, export_figure, ortho_callout, place_top_legend, style_axes

DATA_CSV = pathlib.Path(r"D:\\AI_WORK\\Fix_paper\\Q1_UPGRADE_202612\\24_J33_Repeater_Converse\\experiments\\results\\grid_28_confirmatory.csv")
OUT_BASE = pathlib.Path(r"D:\\AI_WORK\\Fix_paper\\Q1_UPGRADE_202612\\24_J33_Repeater_Converse\\figures_studio")
OVERLEAF = pathlib.Path(r"D:\\AI_WORK\\Fix_paper\\Q1_UPGRADE_202612\\24_J33_Repeater_Converse\\overleaf_package")
'''

FIG_SCRIPTS = {
    "fig3": COMMON_HEADER + r'''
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
''',
    "fig4": COMMON_HEADER + r'''
apply_style(preset="springer_snjnl")
plt.rcParams.update({
    "font.size": 10.8,
    "axes.titlesize": 11.0,
    "axes.labelsize": 10.8,
    "xtick.labelsize": 10.2,
    "ytick.labelsize": 10.2,
    "legend.fontsize": 9.4,
})

df = pd.read_csv(DATA_CSV)
pairs = [
    (0.15, 0.50, r"$p = 0.15, p_s = 0.50$", OI["blue"], "o"),
    (0.15, 0.75, r"$p = 0.15, p_s = 0.75$", OI["orange"], "s"),
    (0.35, 0.50, r"$p = 0.35, p_s = 0.50$", OI["green"], "^"),
    (0.35, 0.75, r"$p = 0.35, p_s = 0.75$", OI["purple"], "D"),
]

fig, ax = plt.subplots(figsize=(7.6, 4.3))
ax.axhline(1.00, color=OI["slate"], lw=1.1, ls="-", zorder=1)
ax.axhline(1.10, color=OI["grey"], lw=1.2, ls=":", zorder=1)

for pval, ps, lbl, col, mk in pairs:
    for cval, ls in [(2, "-"), (3, "--")]:
        grp = df[(df.p == pval) & (df.p_s == ps) & (df.c == cval)].sort_values("n")
        ax.plot(grp.n, grp.ratio_tau_L, color=col, ls=ls, lw=1.9, marker=mk, markersize=5.8,
                markeredgecolor="white", markeredgewidth=0.5, zorder=3)

ortho_callout(ax, r"Rare-delivery criterion ($1.10$)", (3.50, 1.10), (3.68, 1.124), color=OI["slate"], fontsize=9.0)

handles = [
    Line2D([], [], color=col, ls="-", lw=1.9, marker=mk, markersize=5.6, label=lbl)
    for _, _, lbl, col, mk in pairs
] + [
    Line2D([], [], color=OI["slate"], ls="-", lw=1.8, label=r"Cutoff $c=2$"),
    Line2D([], [], color=OI["slate"], ls="--", lw=1.8, label=r"Cutoff $c=3$"),
]

ax.set_xticks([3, 4, 5, 6])
ax.set_xlim(2.88, 6.12)
ax.set_ylim(0.992, 1.188)
ax.set_xlabel("Number of elementary segments $n$")
ax.set_ylabel(r"Tightness ratio $\tau_n^* / L_n$")
style_axes(ax, grid="major")
fig.tight_layout()
place_top_legend(fig, handles=handles, labels=[h.get_label() for h in handles], ncol=3, y=0.93, top_margin=0.84)

export_figure(fig, OUT_BASE / "fig4", "fig4", overleaf_pdf=OVERLEAF / "fig4.pdf", source_csvs=[DATA_CSV], preset="springer_snjnl", dpi=600)
''',
    "fig5": COMMON_HEADER + r'''
apply_style(preset="springer_snjnl")
plt.rcParams.update({
    "font.size": 10.8,
    "axes.titlesize": 11.0,
    "axes.labelsize": 10.8,
    "xtick.labelsize": 10.2,
    "ytick.labelsize": 10.2,
    "legend.fontsize": 9.5,
})

df = pd.read_csv(DATA_CSV)
pairs = [
    (0.15, 0.50, r"$p = 0.15, p_s = 0.50$", OI["blue"], "o"),
    (0.15, 0.75, r"$p = 0.15, p_s = 0.75$", OI["orange"], "s"),
    (0.35, 0.50, r"$p = 0.35, p_s = 0.50$", OI["green"], "^"),
    (0.35, 0.75, r"$p = 0.35, p_s = 0.75$", OI["purple"], "D"),
]

fig, ax = plt.subplots(figsize=(7.6, 4.3))
for pval, ps, lbl, col, mk in pairs:
    for cval, ls in [(2, "-"), (3, "--")]:
        grp = df[(df.p == pval) & (df.p_s == ps) & (df.c == cval)].sort_values("n")
        ax.plot(grp.n, grp.advantage_asap_over_opt, color=col, ls=ls, lw=1.9, marker=mk, markersize=5.8,
                markeredgecolor="white", markeredgewidth=0.5, zorder=3)

add_clean_lateral_callout(ax, (6.0, 1.4215), (5.55, 1.4215), r"Peak observed ratio $1.422$ ($n=6$)", color=OI["green"], side="left", shrinkB=5, fontsize=9.0, arrowprops=dict(arrowstyle="-|>", color=OI["green"], lw=1.2, shrinkA=2.0, shrinkB=5.0))

handles = [
    Line2D([], [], color=col, ls="-", lw=1.9, marker=mk, markersize=5.6, label=lbl)
    for _, _, lbl, col, mk in pairs
] + [
    Line2D([], [], color=OI["slate"], ls="-", lw=1.8, label=r"Cutoff $c=2$"),
    Line2D([], [], color=OI["slate"], ls="--", lw=1.8, label=r"Cutoff $c=3$"),
]

ax.set_xticks([3, 4, 5, 6])
ax.set_xlim(2.88, 6.12)
ax.set_ylim(0.985, 1.500)
ax.set_xlabel("Number of elementary segments $n$")
ax.set_ylabel(r"Policy advantage $\tau_n^{\mathrm{asap}} / \tau_n^*$")
style_axes(ax, grid="major")
fig.tight_layout()
place_top_legend(fig, handles=handles, labels=[h.get_label() for h in handles], ncol=3, y=0.93, top_margin=0.84)

export_figure(fig, OUT_BASE / "fig5", "fig5", overleaf_pdf=OVERLEAF / "fig5.pdf", source_csvs=[DATA_CSV], preset="springer_snjnl", dpi=600)
''',
}


def build_contact_sheet() -> None:
    pngs = [FIG_STUDIO / f"fig{i}" / f"fig{i}.png" for i in range(1, 6)]
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    tw, th = 760, 480
    cols = 3
    rows = (len(imgs) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    for idx, im in enumerate(imgs):
        r, c = divmod(idx, cols)
        scale = min((tw - 30) / im.width, (th - 45) / im.height)
        nw, nh = int(im.width * scale), int(im.height * scale)
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = c * tw + (tw - nw) // 2
        y0 = r * th + 28 + (th - 35 - nh) // 2
        canvas.paste(resized, (x0, y0))
        draw.text((c * tw + 12, r * th + 8), f"fig{idx + 1}", fill=(20, 20, 20))
    canvas.save(FIG_STUDIO / "visual_v2_contact_sheet.png", quality=90)


def main() -> None:
    build_tikz_diagrams()
    for name, code in FIG_SCRIPTS.items():
        d = FIG_STUDIO / name
        d.mkdir(parents=True, exist_ok=True)
        sp = d / "script.py"
        sp.write_text(code, encoding="utf-8")
        subprocess.run([sys.executable, str(sp)], check=True)
        print(f"[Matplotlib] {name} built via script.py")
    build_contact_sheet()
    print("24_J33 V2 figure suite complete (5 figures).")


if __name__ == "__main__":
    main()
