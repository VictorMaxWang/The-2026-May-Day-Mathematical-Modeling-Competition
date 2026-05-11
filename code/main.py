from pathlib import Path

import numpy as np
import pandas as pd

from plot_all import plot_bic, plot_phase_diagram, plot_steel_threshold
from q1_fit_and_change import fit_K, segmented_bic, select_T_stable, tail_stats
from q2_base_limits import SupportCase, base_limits, steel_threshold
from q3_eccentric_vm import VMParam, T_VM, solve_ecrit, T_allow_e
from q4_window_recommend import P4Param, T_allow, T_rec, solve_f_switch
from read_data import load_all_data
from validate import validate_results


BASE_DIR = Path(__file__).resolve().parent
OUT = BASE_DIR / "outputs"
(OUT / "tables").mkdir(parents=True, exist_ok=True)
(OUT / "figures").mkdir(parents=True, exist_ok=True)
(OUT / "fig_data").mkdir(parents=True, exist_ok=True)


def main():
    data = load_all_data(BASE_DIR / "A-附件.xlsx")

    # Problem 1
    table_K = pd.DataFrame([fit_K(g) for _, g in data.standard.groupby("d")])
    table_K.to_csv(OUT / "tables/table_K.csv", index=False)
    K18 = float(table_K.loc[table_K.d == 18, "K"].iloc[0])
    K20 = float(table_K.loc[table_K.d == 20, "K"].iloc[0])
    K22 = float(table_K.loc[table_K.d == 22, "K"].iloc[0])

    bic_rock, bic_coal = segmented_bic(data.rock), segmented_bic(data.coal)
    stats_rock, stats_coal = tail_stats(data.rock), tail_stats(data.coal)
    decision = pd.DataFrame(
        [
            {"case": "rock", **select_T_stable("rock", bic_rock, stats_rock)},
            {"case": "coal", **select_T_stable("coal", bic_coal, stats_coal)},
        ]
    )
    bic_rock.to_csv(OUT / "tables/table_bic_rock.csv", index=False)
    bic_coal.to_csv(OUT / "tables/table_bic_coal.csv", index=False)
    stats_rock.to_csv(OUT / "tables/table_tail_stats_rock.csv", index=False)
    stats_coal.to_csv(OUT / "tables/table_tail_stats_coal.csv", index=False)
    decision.to_csv(OUT / "tables/table_T_stable_decision.csv", index=False)
    plot_bic(bic_rock, bic_coal, OUT / "figures/fig_bic.png")

    # Problem 2
    A = SupportCase("A", 20, K20, 170, 28, 800, 15, 0.25, 150, 1.0, 900)
    B = SupportCase("B", 22, K22, 205, 30, 1200, 2, 0.35, 180, 1.5, 900)
    lim_A, lim_B = base_limits(A), base_limits(B)
    th_B = steel_threshold(B, lim_B)
    pd.DataFrame([lim_A.__dict__, lim_B.__dict__]).to_csv(
        OUT / "tables/table_base_limits.csv", index=False
    )
    pd.DataFrame([th_B]).to_csv(OUT / "tables/table_steel_threshold.csv", index=False)

    q_grid = np.linspace(1.0, max(2.0, th_B["q_threshold"] * 1.15), 160)
    T_ind_grid = B.K * B.d * lim_B.Pind * q_grid
    pd.DataFrame({"q": q_grid, "T_ind": T_ind_grid}).to_csv(
        OUT / "fig_data/fig_steel_threshold.csv", index=False
    )
    plot_steel_threshold(
        q_grid,
        T_ind_grid,
        lim_B.Tbond,
        th_B["q_threshold"],
        th_B["b_eff"],
        OUT / "figures/fig_steel_threshold.png",
    )

    # Problem 3
    vm = VMParam(d=20, K=K20)
    ecrit_175 = solve_ecrit(175, vm)
    ecrit_150 = solve_ecrit(150, vm)
    tvm_rows = []
    allow_rows = []
    for e in [0, 1, 2, 3, 5, 10, 15, 20, 25, 30]:
        tvm = T_VM(e, vm)
        tvm_rows.append(
            {
                "e": e,
                "T_VM": tvm,
                "feasible_175": tvm >= 175,
                "feasible_150": tvm >= 150,
            }
        )
        allow_rows.append({"e": e, **T_allow_e(A, lim_A, e, vm)})
    pd.DataFrame(tvm_rows).to_csv(OUT / "tables/table_TVM.csv", index=False)
    pd.DataFrame(allow_rows).to_csv(OUT / "tables/table_T_allow_e.csv", index=False)

    # Problem 4
    p4 = P4Param(K=K20)
    f_switch = solve_f_switch(p4, lambda e: T_VM(e, vm))
    rec_rows = []
    for f in [1, 1.5, 2, 2.5, 2.94, 3, 4, 5, 6, 8, 10]:
        rec_rows.append({"f": f, **T_rec(f, 0, p4, lambda e: T_VM(e, vm))})
    pd.DataFrame(rec_rows).to_csv(OUT / "tables/table_T_rec.csv", index=False)

    f_grid = np.linspace(1, 10, 91)
    e_grid = np.linspace(0, 20, 41)
    control_code = {"锚杆屈服": 0, "锚固剪切": 1, "围岩压陷": 2, "螺纹复合应力": 3}

    def classify(f, e):
        return control_code[T_allow(f, e, p4, lambda ecc: T_VM(ecc, vm))["control"]]

    plot_phase_diagram(f_grid, e_grid, classify, OUT / "figures/fig_phase_diagram.png")

    validate_results(
        {
            "K18": K18,
            "K20": K20,
            "K22": K22,
            "T_max_A": lim_A.Tbase,
            "T_max_B": lim_B.Tbase,
            "b_eff": th_B["b_eff"],
            "ecrit_175": ecrit_175,
            "f_switch": f_switch,
        },
        OUT,
    )

    summary = pd.DataFrame(
        [
            {"metric": "ecrit_175", "value": ecrit_175},
            {"metric": "ecrit_150", "value": ecrit_150},
            {"metric": "f_switch", "value": f_switch},
        ]
    )
    summary.to_csv(OUT / "tables/table_summary.csv", index=False)


if __name__ == "__main__":
    main()
