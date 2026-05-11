from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class P4Param:
    d: float = 20.0
    K: float = 0.1831
    Py: float = 170.0
    D0: float = 28.0
    La: float = 800.0
    b: float = 150.0
    h0: float = 900.0
    delta_max: float = 1.0
    T_stable: float = 175.0
    eta: float = 0.85


def E_of_f(f: float, fs=2.0, Es=2.0, fh=6.0, Eh=15.0) -> float:
    alpha = math.log(Eh / Es) / math.log(fh / fs)
    c = Es / (fs**alpha)
    return c * (f**alpha)


def nu_of_f(f: float) -> float:
    return min(0.38, max(0.20, 0.40 - 0.025 * f))


def component_caps(f: float, e: float, p: P4Param, Tvm_func) -> dict:
    E = E_of_f(f)
    nu = nu_of_f(f)
    Fbond = math.pi * p.D0 * p.La * (0.25 * E + 1.0) * 1e-3
    Pind = p.delta_max * E * p.b * p.b / ((1 - nu**2) * p.h0) / (1 + 6 * e / p.b)
    return {
        "锚杆屈服": p.K * p.d * p.Py,
        "锚固剪切": p.K * p.d * Fbond,
        "围岩压陷": p.K * p.d * Pind,
        "螺纹复合应力": Tvm_func(e),
    }


def T_allow(f: float, e: float, p: P4Param, Tvm_func) -> dict:
    caps = component_caps(f, e, p, Tvm_func)
    ctrl = min(caps, key=caps.get)
    return {"T_allow": caps[ctrl], "control": ctrl, **caps}


def T_rec(f: float, e: float, p: P4Param, Tvm_func) -> dict:
    res = T_allow(f, e, p, Tvm_func)
    up = res["T_allow"]
    if up < p.T_stable:
        res.update({"T_rec": None, "window": "空集", "rule": "结构调整"})
    elif up < p.T_stable / p.eta:
        res.update({"T_rec": p.T_stable, "window": "窄窗口", "rule": "下限复核"})
    else:
        res.update({"T_rec": p.eta * up, "window": "非空", "rule": "0.85T_allow"})
    return res


def solve_f_switch(p: P4Param, Tvm_func) -> float:
    lo, hi = 1.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        caps = component_caps(mid, 0.0, p, Tvm_func)
        if caps["围岩压陷"] < caps["螺纹复合应力"]:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def support_score(T: float, T_allow_value: float, lam=0.2, m=8) -> float:
    x = T / T_allow_value
    return math.log(1 + 5 * x) - lam * (x**m)
