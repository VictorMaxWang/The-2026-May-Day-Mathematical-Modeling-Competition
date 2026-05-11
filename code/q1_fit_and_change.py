from __future__ import annotations

import numpy as np
import pandas as pd


ENGINEERING_FLOOR = 150.0


def fit_K(group: pd.DataFrame) -> dict:
    d = float(group["d"].iloc[0])
    P = group["P"].to_numpy(float)
    T = group["T"].to_numpy(float)
    K = np.sum(P * T) / (d * np.sum(P**2))
    pred = K * d * P
    resid = T - pred
    centered_r2 = 1 - np.sum(resid**2) / np.sum((T - T.mean()) ** 2)
    uncentered_r2 = 1 - np.sum(resid**2) / np.sum(T**2)
    rmse = float(np.sqrt(np.mean(resid**2)))
    mae = float(np.mean(np.abs(resid)))
    # Intercept model is diagnostic only; it does not replace T = K P d.
    X = np.column_stack([np.ones_like(P), P])
    a, beta = np.linalg.lstsq(X, T, rcond=None)[0]
    pred_int = a + beta * P
    r2_int = 1 - np.sum((T - pred_int) ** 2) / np.sum((T - T.mean()) ** 2)
    return {
        "d": int(d),
        "K": K,
        "centered_R2": centered_r2,
        "uncentered_R2": uncentered_r2,
        "RMSE": rmse,
        "MAE": mae,
        "intercept": a,
        "K_intercept": beta / d,
        "R2_intercept": r2_int,
        "max_residual": float(np.max(np.abs(resid))),
    }


def segmented_bic(field_df: pd.DataFrame) -> pd.DataFrame:
    T = field_df["T"].to_numpy(float)
    Pbar = (
        field_df[[c for c in field_df.columns if c.startswith("P")]]
        .mean(axis=1)
        .to_numpy(float)
    )
    rows = []
    for Tc in T[2:-2]:
        X = np.column_stack([np.ones_like(T), T, np.maximum(T - Tc, 0.0)])
        beta = np.linalg.lstsq(X, Pbar, rcond=None)[0]
        pred = X @ beta
        sse = float(np.sum((Pbar - pred) ** 2))
        n, k = len(T), 3
        bic = n * np.log(sse / n) + k * np.log(n)
        rows.append({"Tc": Tc, "BIC": bic, "SSE": sse, "b1": beta[1], "b2": beta[2]})
    return pd.DataFrame(rows)


def tail_stats(field_df: pd.DataFrame, candidates=(125, 150, 175, 200)) -> pd.DataFrame:
    T = field_df["T"].to_numpy(float)
    Pmat = field_df[[c for c in field_df.columns if c.startswith("P")]].to_numpy(float)
    Pbar = Pmat.mean(axis=1)
    rows = []
    for Tc in candidates:
        mask = T >= Tc
        tt, yy = T[mask], Pbar[mask]
        X = np.column_stack([np.ones_like(tt), tt])
        a, b = np.linalg.lstsq(X, yy, rcond=None)[0]
        pred = a + b * tt
        r2 = 1 - np.sum((yy - pred) ** 2) / np.sum((yy - yy.mean()) ** 2)
        rmse = float(np.sqrt(np.mean((yy - pred) ** 2)))
        slopes = np.diff(yy) / np.diff(tt)
        slope_cv = (
            float(np.std(slopes, ddof=1) / np.mean(slopes) * 100)
            if len(slopes) > 1
            else np.nan
        )
        point_cv = float(
            np.mean([np.std(row, ddof=1) / np.mean(row) * 100 for row in Pmat[mask]])
        )
        rows.append(
            {
                "Tc": Tc,
                "n_tail": len(tt),
                "R2": r2,
                "RMSE": rmse,
                "slope": b,
                "slope_CV": slope_cv,
                "point_CV": point_cv,
            }
        )
    return pd.DataFrame(rows)


def select_T_stable(case_name: str, bic_table: pd.DataFrame, stats_table: pd.DataFrame) -> dict:
    """Return statistical change point, stable threshold, and unified construction floor."""
    T_bic = float(bic_table.loc[bic_table.BIC.idxmin(), "Tc"])
    cand = stats_table[stats_table.Tc >= ENGINEERING_FLOOR].copy()
    cand["pass_basic"] = (cand.R2 >= 0.995) & (cand.RMSE <= 1.0)
    if case_name == "rock":
        valid = cand[cand.pass_basic]
        T_stable = float(valid.sort_values("Tc").iloc[0].Tc)
    elif case_name == "coal":
        valid = cand[(cand.pass_basic) & (cand.slope_CV <= 15.0)]
        T_stable = float(valid.sort_values("Tc").iloc[0].Tc)
    else:
        raise ValueError(case_name)
    return {"T_BIC": T_bic, "T_stable": T_stable, "T_unified": 175.0}
