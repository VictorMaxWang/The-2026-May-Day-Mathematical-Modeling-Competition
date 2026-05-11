from __future__ import annotations

from pathlib import Path

import pandas as pd


def validate_close(name, value, target, tol, rows):
    ok = abs(value - target) <= tol
    rows.append(
        {
            "name": name,
            "value": value,
            "target": target,
            "tol": tol,
            "status": "OK" if ok else "ERR",
        }
    )
    if not ok:
        raise AssertionError(f"{name}: {value} != {target}")


def validate_results(results, out_dir="outputs"):
    rows = []
    validate_close("K18", results["K18"], 0.1620, 5e-4, rows)
    validate_close("K20", results["K20"], 0.1831, 5e-4, rows)
    validate_close("K22", results["K22"], 0.1899, 5e-4, rows)
    validate_close("T_max_A", results["T_max_A"], 622.43, 0.05, rows)
    validate_close("T_max_B", results["T_max_B"], 514.10, 0.05, rows)
    validate_close("b_eff", results["b_eff"], 211.33, 0.05, rows)
    validate_close("ecrit_175", results["ecrit_175"], 2.91, 0.02, rows)
    validate_close("f_switch", results["f_switch"], 2.94, 0.02, rows)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    report = pd.DataFrame(rows)
    report.to_csv(out_path / "check_report.csv", index=False)
    with open(out_path / "check_report.md", "w", encoding="utf-8") as f:
        f.write(report.to_markdown(index=False))
