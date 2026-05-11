from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class VMParam:
    d: float = 20.0
    K: float = 0.1831
    Ks: float = 0.09
    sigma_allow: float = 500.0


def section_property(d: float) -> dict:
    de = 0.85 * d
    Ae = math.pi * de**2 / 4
    Wb = math.pi * de**3 / 32
    Wt = math.pi * de**3 / 16
    return {"de": de, "Ae": Ae, "Wb": Wb, "Wt": Wt}


def T_VM(e: float, p: VMParam) -> float:
    # Use T_mm = 1000*T_Nm during stress calculation, then convert back to N*m.
    prop = section_property(p.d)
    Ae, Wb, Wt = prop["Ae"], prop["Wb"], prop["Wt"]
    coeff = (1 / (p.K * p.d * Ae) + e / (p.K * p.d * Wb)) ** 2 + 3 * (
        p.Ks / Wt
    ) ** 2
    T_mm = p.sigma_allow / math.sqrt(coeff)
    return T_mm * 1e-3


def solve_ecrit(T_stable: float, p: VMParam) -> float:
    lo, hi = 0.0, 50.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if T_VM(mid, p) > T_stable:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def Pind_eccentric(Pind0: float, e: float, b: float) -> float:
    # First-order rigid plate eccentricity correction for e < b/6.
    return Pind0 / (1 + 6 * e / b)


def T_allow_e(case, base_result, e: float, vm_param: VMParam) -> dict:
    Ty = base_result.Tyield
    Tb = base_result.Tbond
    Ti = case.K * case.d * Pind_eccentric(base_result.Pind, e, case.b)
    Tv = T_VM(e, vm_param)
    caps = {"锚杆屈服": Ty, "锚固剪切": Tb, "围岩压陷": Ti, "螺纹复合应力": Tv}
    ctrl = min(caps, key=caps.get)
    return {"T_allow": caps[ctrl], "control": ctrl, **caps}
