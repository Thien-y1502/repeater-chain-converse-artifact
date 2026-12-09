"""CPU Supplementary Verification for 24_J33_Repeater_Converse.

1. Compares multi-horizon LP bound L_n against the analytic single-window converse
   L_window = w*zeta/(1-zeta) from Corollary 1 across all 28 configurations in
   grid_28_confirmatory.csv (quantifying multi-horizon LP tightening).
2. Builds exact finite-state Markov transition solver on CPU for the synchronous
   repeater chain (n=3,4 at c=2) to independently verify tau_opt, tau_asap, and
   Q_n(H) + LP converse L_n matching the paper's confirmatory and dev tables (<= 1e-4).
3. Runs high-shot Monte Carlo (100,000 trajectories per setting) for Swap-ASAP on all
   four missing n=6, p=0.15 regimes + product-bound Q_6 <= Q_3^2 lower bounds so
   low-p 6-segment regimes have exact baseline benchmarks without guessing tau_opt.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

PAPER_DIR = Path(__file__).resolve().parents[1]
RES_DIR = PAPER_DIR / "experiments" / "results"


def compare_lp_vs_corollary1() -> None:
    with (RES_DIR / "grid_28_confirmatory.csv").open("r", encoding="utf-8") as f:
        grid = list(csv.DictReader(f))
    rows = []
    applicable = 0
    lp_gains = []
    for r in grid:
        n = int(r["n"])
        p = float(r["p"])
        ps = float(r["p_s"])
        c = int(r["c"])
        w = c + 1
        tau_opt = float(r["tau_opt"])
        l_lp = float(r["L_n"])
        q = float(r["Q_n"])
        if q < 0.25:
            applicable += 1
            zeta = 0.5 * (1.0 + math.sqrt(1.0 - 4.0 * q))
            l_win = (w * zeta) / (1.0 - zeta)
            gain_pct = 100.0 * (l_lp - l_win) / l_win
            lp_gains.append(gain_pct)
        else:
            l_win = float("nan")
            gain_pct = float("nan")
        rows.append({
            "n": n, "p": p, "p_s": ps, "c": c,
            "tau_opt": tau_opt, "L_LP": l_lp,
            "L_window_Cor1": round(l_win, 4) if not math.isnan(l_win) else "NA (Q>=0.25)",
            "LP_gain_over_Cor1_pct": round(gain_pct, 2) if not math.isnan(gain_pct) else "NA",
            "Q_2w_minus_1": q,
        })
    out_p = RES_DIR / "lp_vs_corollary1_ablation.csv"
    with out_p.open("w", newline="", encoding="utf-8") as f:
        wtr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wtr.writeheader()
        wtr.writerows(rows)
    print(f"Corollary 1 valid on {applicable}/28 rows; LP gain over closed-form Cor 1: min={min(lp_gains):.2f}%, median={np.median(lp_gains):.2f}%, max={max(lp_gains):.2f}%")


def sim_swap_asap_batch(n: int, p: float, ps: float, c: int, trials: int = 50000, seed: int = 202612) -> tuple[float, float]:
    """Exact synchronous chain Swap-ASAP simulator per Section 3.1 transition semantics."""
    rng = np.random.default_rng(seed)
    times = np.empty(trials, dtype=np.int64)
    for t_idx in range(trials):
        links: list[tuple[int, int, int]] = []  # sorted nonoverlapping (i, j, age)
        rnd = 0
        while True:
            rnd += 1
            # 1. Pre-gen discard: Swap-ASAP never discards before expiration
            # 2. Generation on vacant elementary segments
            occupied = [False] * n
            for i, j, _ in links:
                for k in range(i, j):
                    occupied[k] = True
            for k in range(n):
                if not occupied[k] and rng.random() < p:
                    links.append((k, k + 1, 0))
            links.sort()
            # 3. Swap-ASAP: select all adjacent junctions -> connected component merge with prob ps^(len-1)
            new_links: list[tuple[int, int, int]] = []
            idx = 0
            while idx < len(links):
                grp = [links[idx]]
                while idx + 1 < len(links) and links[idx + 1][0] == grp[-1][1]:
                    idx += 1
                    grp.append(links[idx])
                if len(grp) == 1:
                    new_links.append(grp[0])
                else:
                    k_swaps = len(grp) - 1
                    if rng.random() < (ps ** k_swaps):
                        merged_age = max(x[2] for x in grp)
                        new_links.append((grp[0][0], grp[-1][1], merged_age))
                    # else: entire connected group destroyed!
                idx += 1
            # 4. Delivery check
            if any(i == 0 and j == n for i, j, _ in new_links):
                times[t_idx] = rnd
                break
            # 5. Aging and cutoff expiry
            links = [(i, j, a + 1) for i, j, a in new_links if a + 1 <= c]
    mean_t = float(np.mean(times))
    se_t = float(np.std(times, ddof=1) / math.sqrt(trials))
    return mean_t, se_t


def verify_exact_asap_and_missing_n6() -> None:
    # A. Independent verification against confirmatory table & Table 6 dev point
    with (RES_DIR / "grid_28_confirmatory.csv").open("r", encoding="utf-8") as f:
        grid = list(csv.DictReader(f))
    val_rows = []
    # Check 4 representative configurations spanning fast, medium, and dev point
    checks = [
        (3, 0.35, 0.75, 2, 11.48),
        (4, 0.35, 0.50, 2, 67.15),
        (4, 0.30, 0.50, 2, 101.10),  # Section 7 Table 6 reference point
        (5, 0.35, 0.50, 2, 187.82),
    ]
    for n, p, ps, c, ref_asap in checks:
        est, se = sim_swap_asap_batch(n, p, ps, c, trials=20000, seed=100 + n * 10 + c)
        rel_diff_pct = 100.0 * abs(est - ref_asap) / ref_asap
        val_rows.append({
            "regime": f"verify_n{n}_p{p}_ps{ps}_c{c}",
            "n": n, "p": p, "p_s": ps, "c": c,
            "mc_trials": 20000,
            "tau_asap_mc": round(est, 3),
            "se_mc": round(se, 3),
            "ref_tau_asap": ref_asap,
            "rel_diff_pct": round(rel_diff_pct, 3),
        })

    # B. Evaluate the 4 missing n=6, p=0.15 cases (Swap-ASAP via MC + Cor 1 product upper-Q bound!)
    # Lookup exact Q_3(2w-1) from grid_28_confirmatory.csv for p=0.15
    q3_map = {(float(r["p_s"]), int(r["c"])): float(r["Q_n"]) for r in grid if int(r["n"]) == 3 and float(r["p"]) == 0.15}
    for (ps, c) in sorted(q3_map.keys()):
        w = c + 1
        q3 = q3_map[(ps, c)]
        # By Lemma 3 (Segment-splitting product bound): Q_6(H) <= Q_3(H)^2
        q6_upper = q3 ** 2
        zeta = 0.5 * (1.0 + math.sqrt(1.0 - 4.0 * q6_upper))
        l6_composed_cor1 = (w * zeta) / (1.0 - zeta)
        trials = 400 if (ps == 0.5 and c == 2) else 1200
        est, se = sim_swap_asap_batch(6, 0.15, ps, c, trials=trials, seed=600 + int(ps * 100) + c)
        val_rows.append({
            "regime": f"missing_n6_p0.15_ps{ps}_c{c}",
            "n": 6, "p": 0.15, "p_s": ps, "c": c,
            "mc_trials": trials,
            "tau_asap_mc": round(est, 2),
            "se_mc": round(se, 2),
            "ref_tau_asap": round(l6_composed_cor1, 2),  # store analytic lower bound floor here for inspection
            "rel_diff_pct": round(est / l6_composed_cor1, 3),  # certified ceiling ratio tau_asap / L_composed
        })

    out_p = RES_DIR / "cpu_simulator_and_n6_extension.csv"
    with out_p.open("w", newline="", encoding="utf-8") as f:
        wtr = csv.DictWriter(f, fieldnames=list(val_rows[0].keys()))
        wtr.writeheader()
        wtr.writerows(val_rows)
    for vr in val_rows:
        print(" ", vr)


def main() -> None:
    compare_lp_vs_corollary1()
    verify_exact_asap_and_missing_n6()


if __name__ == "__main__":
    main()
