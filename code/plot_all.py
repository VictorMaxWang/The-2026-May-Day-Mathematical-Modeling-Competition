from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _ensure_parent(path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def plot_bic(bic_rock, bic_coal, out="outputs/figures/fig_bic.png"):
    _ensure_parent(out)
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=220)
    ax.plot(bic_rock.Tc, bic_rock.BIC, marker="o", label="rock")
    ax.plot(bic_coal.Tc, bic_coal.BIC, marker="s", label="coal")
    ax.axvline(bic_rock.loc[bic_rock.BIC.idxmin(), "Tc"], ls="--", c="0.25")
    ax.axvline(bic_coal.loc[bic_coal.BIC.idxmin(), "Tc"], ls=":", c="0.25")
    ax.set_xlabel("candidate change point / N m")
    ax.set_ylabel("BIC")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def plot_steel_threshold(q_grid, T_ind_grid, T_bond, q0, b_eff, out):
    _ensure_parent(out)
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=220)
    ax.plot(q_grid, T_ind_grid, label="indentation limit")
    ax.axhline(T_bond, ls="--", c="black", label="bond limit")
    ax.axvline(q0, ls=":", c="black")
    ax.text(q0 + 0.02, T_bond - 70, f"q={q0:.3f}\nb_eff={b_eff:.1f} mm")
    ax.set_xlabel("area amplification factor q")
    ax.set_ylabel("torque limit / N m")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def plot_phase_diagram(f_grid, e_grid, classify, out):
    out = Path(out)
    _ensure_parent(out)
    Z = np.zeros((len(e_grid), len(f_grid)), dtype=int)
    for i, e in enumerate(e_grid):
        for j, f in enumerate(f_grid):
            Z[i, j] = classify(float(f), float(e))
    fig, ax = plt.subplots(figsize=(7, 4.6), dpi=220)
    ax.imshow(
        Z,
        origin="lower",
        extent=[f_grid.min(), f_grid.max(), e_grid.min(), e_grid.max()],
        aspect="auto",
    )
    ax.set_xlabel("f")
    ax.set_ylabel("e / mm")
    ax.set_title("control mode phase diagram")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    csv_out = out.parent.parent / "fig_data" / out.with_suffix(".csv").name
    _ensure_parent(csv_out)
    pd.DataFrame(Z, index=e_grid, columns=f_grid).to_csv(csv_out)
