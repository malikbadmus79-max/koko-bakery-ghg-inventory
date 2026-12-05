# Kòkò Bakery Ltd: a worked GHG inventory (fictional company)

A complete corporate greenhouse-gas inventory (Scopes 1, 2 and 3) for a **fictional** Lagos
bread bakery, prepared under the GHG Protocol and consistent with ISO 14064-1, with a costed
reduction plan.

> **Kòkò Bakery Ltd is fictional, and its activity data are synthetic,** generated from
> documented real Nigerian assumptions. The methods, emission factors and checks are real.
> No verification or assurance is claimed.

**Status:** inventory, reduction plan and report complete; Power BI dashboard in progress.

- `docs/firm_profile.md`: the fictional company
- `docs/inventory_plan.md`: boundaries, sources, methods, checks (frozen)
- `docs/amendments.md`: changes after freezing

## How to run

Requires Python 3.12 or later.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, set UTF-8 output first so the scripts can print symbols such as `→`:

```powershell
$env:PYTHONUTF8 = "1"        # PowerShell
# set PYTHONUTF8=1           # cmd.exe
```

Then run the six scripts in order:

```bash
python src/generate_records.py   # synthetic records (frozen; see docs/data_freeze.md)
python src/clean_records.py      # cleaning, logged to docs/cleaning_log.md
python src/check_cleaning.py     # cleaned vs true activity, docs/cleaning_check.md
python src/calculate.py          # emissions, intensities, uncertainty -> outputs/
python src/reduction.py          # abatement options, MACC, 2030 target
python src/export_powerbi.py     # tables for the Power BI dashboard -> data/powerbi/
```

`outputs/summary.csv` should show a total of 1,828.1 tCO2e, and the SHA-256 hashes in
`docs/data_freeze.md` should still match.

## Licence

Code (`src/`) is MIT-licensed (`LICENSE`). Synthetic data, documentation and outputs are
CC BY 4.0 (`LICENSE-DATA.md`).

Author: Malik Kolawole Badmus
