"""Extract all frozen tabular and figure data for 24_J33_Repeater_Converse."""
from __future__ import annotations

import pathlib
import re
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd

PAPER = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
SRC = PAPER / "source_original_readonly"
OUT = PAPER / "experiments" / "results"
OUT.mkdir(parents=True, exist_ok=True)


def extract_table(label: str, text: str) -> list[list[str]]:
    m = re.search(rf"\\label\{{{re.escape(label)}\}}[\s\S]*?\\midrule([\s\S]*?)\\bottomrule", text)
    assert m, f"missing {label}"
    rows = []
    for ln in m.group(1).strip().splitlines():
        ln = ln.strip().rstrip("\\").strip()
        if not ln:
            continue
        rows.append([c.strip() for c in ln.split("&")])
    return rows


def main() -> None:
    tex = (SRC / "main.tex").read_text(encoding="utf-8")

    # Table 4: 28 confirmatory grid configurations
    r4 = extract_table("tab:fullgrid", tex)
    df4 = pd.DataFrame(
        r4,
        columns=["n", "p", "p_s", "c", "tau_opt", "tau_asap", "L_n", "ratio_tau_L", "Q_n"],
    )
    for col in df4.columns:
        df4[col] = pd.to_numeric(df4[col])
    # Compute exact advantage ratio tau_asap / tau_opt directly from frozen Table 4 values
    df4["advantage_asap_over_opt"] = df4["tau_asap"] / df4["tau_opt"]
    df4.to_csv(OUT / "grid_28_confirmatory.csv", index=False)

    # Table 6: 8 adjacent-length growth rows
    r6 = extract_table("tab:growth", tex)
    df6 = pd.DataFrame(r6, columns=["p", "p_s", "c", "length_pair", "G_time", "G_Q", "pct_diff"])
    for col in ["p", "p_s", "c", "G_time", "G_Q"]:
        df6[col] = pd.to_numeric(df6[col])
    df6["pct_diff"] = df6["pct_diff"].str.replace("\\%", "", regex=False).astype(float)
    df6.to_csv(OUT / "adjacent_growth_8.csv", index=False)

    # Table 7: 6 RL dev rows
    r7 = extract_table("tab:rl", tex)
    df7 = pd.DataFrame(r7, columns=["policy", "episodes", "true_ratio", "certified_ratio"])
    df7.to_csv(OUT / "rl_dev_examples.csv", index=False)

    # Table 8: 4 product composition dev rows
    r8 = extract_table("tab:productnegative", tex)
    df8 = pd.DataFrame(r8, columns=["setting", "segments", "ratio_tau_L", "method"])
    df8.to_csv(OUT / "product_dev_comparison.csv", index=False)

    print("Extracted 24_J33 CSVs:", len(df4), "grid rows;", len(df6), "growth rows;", len(df7), "RL rows;", len(df8), "product rows.")
    print("Max advantage from Table 4:", df4["advantage_asap_over_opt"].max())


if __name__ == "__main__":
    main()
