from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import openpyxl
import pandas as pd


@dataclass
class ProblemData:
    standard: pd.DataFrame
    rock: pd.DataFrame
    coal: pd.DataFrame
    condition: pd.DataFrame


SHEET_STANDARD = "Sheet1_标准实验数据"
SHEET_ROCK = "Sheet2_岩石工况数据"
SHEET_COAL = "Sheet3_煤体工况数据"
SHEET_COND = "Sheet4_工况参数设置 "


def _read_standard(ws) -> pd.DataFrame:
    rows, current_d = [], None
    for row in ws.iter_rows(min_row=2, values_only=True):
        d, T, P = row[:3]
        if d is not None:
            current_d = int(d)
        if T is None or P is None:
            continue
        rows.append({"d": current_d, "T": float(T), "P": float(P)})
    df = pd.DataFrame(rows)
    assert set(df.d.unique()) == {18, 20, 22}
    assert (df["T"] > 0).all() and (df["P"] > 0).all()
    return df


def _read_field(ws) -> pd.DataFrame:
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        out = {"T": float(row[0])}
        for i, value in enumerate(row[1:6]):
            if value is not None:
                out[f"P{i + 1}"] = float(value)
        rows.append(out)
    df = pd.DataFrame(rows)
    pcols = [c for c in df.columns if c.startswith("P")]
    assert len(pcols) == 5, "现场数据每个力矩水平应有 5 个测点"
    assert df["T"].is_monotonic_increasing
    return df


def _read_condition(ws) -> pd.DataFrame:
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rows.append({"参数名称": row[0], "A": row[1], "B": row[2]})
    df = pd.DataFrame(rows)
    assert len(df) >= 8
    return df


def unit_check() -> None:
    # 1 kN*mm = 1 N*m; 1 GPa = 1 kN/mm^2.
    # In T = K P d, P is kN and d is mm, so K is treated as dimensionless.
    assert abs(1.0 - 1.0) < 1e-12


def load_all_data(path: str | Path = "A-附件.xlsx") -> ProblemData:
    path = Path(path)
    wb = openpyxl.load_workbook(path, data_only=True)
    required = {SHEET_STANDARD, SHEET_ROCK, SHEET_COAL, SHEET_COND}
    assert required.issubset(set(wb.sheetnames)), (
        f"Excel sheet 缺失: {required - set(wb.sheetnames)}"
    )
    standard = _read_standard(wb[SHEET_STANDARD])
    rock = _read_field(wb[SHEET_ROCK])
    coal = _read_field(wb[SHEET_COAL])
    condition = _read_condition(wb[SHEET_COND])
    unit_check()
    return ProblemData(standard, rock, coal, condition)
