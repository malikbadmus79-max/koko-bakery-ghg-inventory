# Kòkò Bakery Ltd: a worked GHG inventory (fictional company)

A complete corporate greenhouse-gas inventory (Scopes 1, 2 and 3) for a **fictional** Lagos
bread bakery, prepared under the GHG Protocol and consistent with ISO 14064-1, with a costed
reduction plan.

> **Kòkò Bakery Ltd is fictional, and its activity data are synthetic,** generated from
> documented real Nigerian assumptions. The methods, emission factors and checks are real.
> No verification or assurance is claimed.

**Status:** inventory, reduction plan, report and Power BI dashboard complete.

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

## Dashboard

### Open the dashboard

- **Direct download:**
  [KokoBakeryGHG.pbix](https://github.com/malikbadmus79-max/koko-bakery-ghg-inventory/raw/main/powerbi/KokoBakeryGHG.pbix)
- Needs Power BI Desktop (free, Windows), version 2.153 (April 2026) or newer. The data is included in the file, so
  no refresh is needed.
- On Mac or mobile: see the screenshots below.
- To refresh from the CSVs: clone the repository and set the `ProjectFolder` parameter to your
  local path (see "Open it" below).

A five-page Power BI report built to the approved design (`figures/mockups/`, spec in
`docs/dashboard_spec.md`). Every number on it is a DAX measure; `docs/dashboard_check.md`
compares each one with an independent recomputation and with the mockup (95 of 95 OK).

| | |
|---|---|
| ![Overview](figures/powerbi/page0.png) | ![Scopes 1 and 2](figures/powerbi/page1.png) |
| ![Scope 3](figures/powerbi/page2.png) | ![Data quality](figures/powerbi/page3.png) |
| ![Reduction and target](figures/powerbi/page4.png) | |

**Open it.** Run the six scripts above (they write `data/powerbi/`), then open
`powerbi/KokoBakeryGHG.pbip` in Power BI Desktop (version 2.153, April 2026, or newer). The tables read
`ProjectFolder & "data\powerbi\<table>.csv"`: if the repository is not at
`C:\Users\badmu\Downloads\koko-bakery-ghg-inventory\`, change the `ProjectFolder` parameter
(Transform data > Manage parameters, with a trailing backslash) and refresh.
`powerbi/KokoBakeryGHG.pbix` is the same report as a single file.

**Rebuild it.** The project is generated: `powerbi/build_pbip.py` (model and theme),
`powerbi/model_spec.py` + `powerbi/apply_model.py` (measures and the KPI check, through the
Power BI Modeling MCP with the file open), `powerbi/bar_values.py` (the values behind the thin
bars, from the open model, into `powerbi/layout/bar_values.json`) and `powerbi/build_pages.py`
(the five pages, with Power BI Desktop closed).

**Known differences from the mockups** (Power BI cannot draw these exactly; the closest option
was used):

- Segoe UI instead of Inter, and text a pixel or two off in places.
- Square bar ends on the charts (ranked bars, uncertainty ranges) instead of rounded ones.
- Letter-spaced eyebrow titles made with thin spaces.
- A flat shaded area under the sparklines instead of a fading one.
- The glow in the total-emissions card is a background image.
- Mixed bold and regular text in one line is several text visuals side by side.
- The scope chips (S1, S2, S3) are square-cornered.
- Power BI will not draw a chart whose plot is under about 66 px, so the thin bars (KPI share
  bars, hero split, 2030 target bar, benchmark, diesel split) are images with rounded ends,
  sized from the model's measures by `powerbi/bar_values.py` when the pages are built. Their
  labels are live measures; after a data change, rerun `bar_values.py` and `build_pages.py`.
- The uncertainty ring markers are images; the whisker caps, the 2030 target tick and the
  range labels on pages 2 and 3 are placed from the current data in the same way.
- The data-quality heatmap is a table with conditional formatting; its score-5 cell is pink as
  in the mockup (red is otherwise used only for the costly options on page 4). Power BI shows a
  sort arrow on a sorted table's header and has no setting to hide it, so a small card-coloured
  shape covers it.
- The scope share pills on page 0 are a rounded shape with a measure card on top; a
  card-coloured frame hides the card's square edges outside the pill.

## Licence

Code (`src/`) is MIT-licensed (`LICENSE`). Synthetic data, documentation and outputs are
CC BY 4.0 (`LICENSE-DATA.md`).

Author: Malik Kolawole Badmus
