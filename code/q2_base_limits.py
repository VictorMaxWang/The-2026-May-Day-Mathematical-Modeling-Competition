from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class SupportCase:
    name: str
    d: float
    K: float
    Py: float
    D0: float
    La: float
    E: float
    nu: float
    b: float
    delta_max: float
    h0: float


@dataclass
class BaseLimitResult:
    tau: float
    Fbond: float
    Pind: float
    Pmax: float
    Tbase: float
    control: str
    Tyield: float
    Tbond: float
    Tind: float


def base_limits(c: SupportCase) -> BaseLimitResult:
    # E is entered as GPa, tau is returned as MPa.
    tau = 0.25 * c.E + 1.0
    Fbond = math.pi * c.D0 * c.La * tau * 1e-3
    Pind = c.delta_max * c.E * c.b * c.b / ((1 - c.nu**2) * c.h0)
    values = {"锚杆屈服": c.Py, "锚固剪切": Fbond, "围岩压陷": Pind}
    control = min(values, key=values.get)
    Pmax = values[control]
    return BaseLimitResult(
        tau=tau,
        Fbond=Fbond,
        Pind=Pind,
        Pmax=Pmax,
        Tbase=c.K * c.d * Pmax,
        control=control,
        Tyield=c.K * c.d * c.Py,
        Tbond=c.K * c.d * Fbond,
        Tind=c.K * c.d * Pind,
    )


def steel_threshold(case: SupportCase, result: BaseLimitResult) -> dict:
    """Equivalent bearing-area threshold for changing B from indentation to bond control."""
    q = result.Fbond / result.Pind
    b_eff = case.b * math.sqrt(q)
    T_condition = case.K * case.d * result.Fbond
    return {"q_threshold": q, "b_eff": b_eff, "T_condition": T_condition}


def need_strap_for_target(
    case: SupportCase, target_T: float, result: BaseLimitResult
) -> bool:
    P_req = target_T / (case.K * case.d)
    return P_req > result.Pind
