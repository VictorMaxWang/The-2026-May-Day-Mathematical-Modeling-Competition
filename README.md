# The 2026 May Day Mathematical Modeling Competition

This repository archives the submitted paper, the original Problem A materials,
and the Python reproduction code for the 2026 May Day Mathematical Modeling
Competition.

## Repository Layout

- `paper/`: submitted modeling paper.
- `problems/2026-51MCM-Problem A/`: Chinese and English problem statements plus
  the original attachments.
- `code/`: extracted Python reproduction scripts and a local copy of
  `A-附件.xlsx`.

## Run

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the reproduction scripts:

```powershell
cd code
python main.py
```

Generated tables, figures, figure data, and validation reports are written to
`code/outputs/`.

## Code Modules

- `read_data.py`: Excel reading, field validation, and unit checks.
- `q1_fit_and_change.py`: K-value fitting, BIC change-point detection, and
  stable torque threshold selection.
- `q2_base_limits.py`: yield, bond, indentation, and steel strap thresholds.
- `q3_eccentric_vm.py`: eccentric Von Mises stress model and comprehensive
  torque limits.
- `q4_window_recommend.py`: surrounding-rock classification, safe window, and
  recommended torque model.
- `plot_all.py`: figure generation helpers.
- `validate.py`: key numerical checks.
- `main.py`: end-to-end reproduction entrypoint.
