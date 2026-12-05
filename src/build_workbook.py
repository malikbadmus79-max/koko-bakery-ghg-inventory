"""Build the Excel calculation workbook with live formulas (plan, section 6).

Factors are built up from their IPCC/UK components inside Excel, and every emission is an
Excel formula, so the workbook recalculates independently of src/calculate.py.

Run:  python src/build_workbook.py   (then recalculate in Excel or LibreOffice)
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
inv = pd.read_csv(ROOT / "outputs" / "inventory_lines.csv")
wb = Workbook()
NAVY, AMBER = "0F1B2D", "F59E0B"
H = Font(bold=True, color="FFFFFF")
HF = PatternFill("solid", fgColor=NAVY)
INP = PatternFill("solid", fgColor="FEF3C7")   # inputs in light amber


def header(ws, row, cols):
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.font, cell.fill = H, HF
        cell.alignment = Alignment(wrap_text=True, vertical="center")


# ---- README ----
ws = wb.active
ws.title = "README"
for i, t in enumerate([
    "Kòkò Bakery Ltd (FICTIONAL) – GHG inventory 2025",
    "A fictional company with synthetic activity data, built to demonstrate GHG accounting. No verification or assurance is claimed.",
    "Standards: GHG Protocol Corporate Standard, Scope 2 Guidance, Scope 3 Standard; consistent with ISO 14064-1. GWP: IPCC AR6 (100-year).",
    "Sheets: Factors (inputs and derived factors), Inventory (activity × factor, all formulas), Summary (totals and intensities).",
    "Amber cells are inputs. Everything else is a formula.",
    "Sources for every factor: docs/factor_register.md. Activity data: data/clean/activity_annual.csv (cleaning: docs/cleaning_log.md).",
], 1):
    ws.cell(row=i, column=1, value=t).font = Font(bold=(i == 1), size=14 if i == 1 else 11)
ws.column_dimensions["A"].width = 130

# ---- Factors ----
f = wb.create_sheet("Factors")
header(f, 1, ["Name", "Value", "Unit", "Source / formula"])
F = [  # name, value or formula, unit, note
    ("GWP_CH4", 27.0, "–", "AR6, non-fossil CH4 for combustion (amendment A1)"),
    ("GWP_N2O", 273, "–", "AR6"),
    ("Diesel_density", 0.840, "kg/L", "F8"), ("Diesel_NCV", 43.0, "MJ/kg", "F2"),
    ("Diesel_CO2", 74100, "kg/TJ", "F1"), ("Stat_CH4", 10, "kg/TJ", "F5"), ("Stat_N2O", 0.6, "kg/TJ", "F5"),
    ("Road_diesel_CH4", 3.9, "kg/TJ", "F6"), ("Road_diesel_N2O", 3.9, "kg/TJ", "F6"),
    ("Petrol_density", 0.745, "kg/L", "F9"), ("Petrol_NCV", 44.3, "MJ/kg", "F4"),
    ("Petrol_CO2", 69300, "kg/TJ", "F3"), ("Road_petrol_CH4", 33, "kg/TJ", "F7"), ("Road_petrol_N2O", 3.2, "kg/TJ", "F7"),
    ("HFC32", 771, "–", "G5"), ("HFC125", 3740, "–", "G6"), ("HFC134a", 1530, "–", "G7"), ("HFC143a", 5810, "–", "G8"),
    ("Grid", 0.424749, "kg CO2e/kWh", "E1 Ember 2025 (lifecycle)"),
    ("Gas_share", 0.6348, "share", "Ember 2025 gas share of generation"), ("Gas_CO2", 56.1, "kg CO2/GJ", "IPCC natural gas"),
    ("Fleet_efficiency", 0.35, "share", "judgement, 30–45%"), ("TLF", 0.0723, "share", "E3 NERC 2025 H2"),
    ("Flour", 0.791, "kg CO2e/kg", "S1"), ("Sugar", 3.2, "kg CO2e/kg", "S2"), ("Margarine", 2.58, "kg CO2e/kg", "S3"),
    ("Yeast", 2.11, "kg CO2e/kg", "S4 proxy"), ("Salt", 0.632, "kg CO2e/kg", "S5"), ("LDPE", 2965.0779, "kg CO2e/t", "S6"),
    ("Truck", 0.36362, "kg CO2e/t-km", "S7"), ("WTT_diesel_gMJ", 17.5, "g CO2e/MJ", "S8 provisional"),
    ("WTT_petrol_gMJ", 18.3, "g CO2e/MJ", "S8 provisional"), ("Food_landfill", 700.30886, "kg CO2e/t", "S9"),
    ("LDPE_landfill", 8.98311, "kg CO2e/t", "S9"), ("Bus", 0.10385, "kg CO2e/pkm", "S10"),
    ("Motorbike", 0.08319, "kg CO2e/km", "S10"), ("Taxi", 0.14861, "kg CO2e/pkm", "S10"), ("Car", 0.17304, "kg CO2e/km", "S10"),
    ("Flight", 0.13552, "kg CO2e/pkm", "S11 (no RF)"), ("Trike_occupancy", 3, "people", "judgement"),
]
ref = {}
r = 2
for name, val, unit, note in F:
    f.cell(row=r, column=1, value=name)
    c = f.cell(row=r, column=2, value=val)
    c.fill = INP
    f.cell(row=r, column=3, value=unit)
    f.cell(row=r, column=4, value=note)
    ref[name] = f"Factors!$B${r}"
    r += 1
r += 1
f.cell(row=r, column=1, value="Derived factors").font = Font(bold=True)
r += 1
D = [
    ("EF_diesel_stationary", f"={ref['Diesel_density']}*{ref['Diesel_NCV']}*({ref['Diesel_CO2']}+{ref['Stat_CH4']}*{ref['GWP_CH4']}+{ref['Stat_N2O']}*{ref['GWP_N2O']})/1000000", "kg CO2e/L"),
    ("EF_diesel_road", f"={ref['Diesel_density']}*{ref['Diesel_NCV']}*({ref['Diesel_CO2']}+{ref['Road_diesel_CH4']}*{ref['GWP_CH4']}+{ref['Road_diesel_N2O']}*{ref['GWP_N2O']})/1000000", "kg CO2e/L"),
    ("EF_petrol_road", f"={ref['Petrol_density']}*{ref['Petrol_NCV']}*({ref['Petrol_CO2']}+{ref['Road_petrol_CH4']}*{ref['GWP_CH4']}+{ref['Road_petrol_N2O']}*{ref['GWP_N2O']})/1000000", "kg CO2e/L"),
    ("EF_R410A", f"=0.5*{ref['HFC32']}+0.5*{ref['HFC125']}", "kg CO2e/kg"),
    ("EF_R404A", f"=0.44*{ref['HFC125']}+0.52*{ref['HFC143a']}+0.04*{ref['HFC134a']}", "kg CO2e/kg"),
    ("EF_WTT_diesel", f"={ref['Diesel_density']}*{ref['Diesel_NCV']}*{ref['WTT_diesel_gMJ']}/1000", "kg CO2e/L"),
    ("EF_WTT_petrol", f"={ref['Petrol_density']}*{ref['Petrol_NCV']}*{ref['WTT_petrol_gMJ']}/1000", "kg CO2e/L"),
    ("EF_TD_loss", f"={ref['Grid']}*{ref['TLF']}/(1-{ref['TLF']})", "kg CO2e/kWh"),
    ("EF_grid_direct", f"={ref['Gas_share']}*{ref['Gas_CO2']}*3.6/{ref['Fleet_efficiency']}/1000", "kg CO2e/kWh"),
    ("EF_grid_upstream", f"={ref['Grid']}-Factors!$B${r + 8}", "kg CO2e/kWh"),
    ("EF_trike_pkm", f"={ref['Motorbike']}/{ref['Trike_occupancy']}", "kg CO2e/pkm"),
]
for name, formula, unit in D:
    f.cell(row=r, column=1, value=name)
    f.cell(row=r, column=2, value=formula)
    f.cell(row=r, column=3, value=unit)
    ref[name] = f"Factors!$B${r}"
    r += 1
for col, w in zip("ABCD", (24, 14, 16, 50)):
    f.column_dimensions[col].width = w

# map each inventory line to its Excel factor
FX = {"1.1": "EF_diesel_stationary", "1.2": "EF_diesel_road", "1.3": "EF_petrol_road", "1.4": "EF_R410A",
      "1.5": "EF_R404A", "2.1": "EF_grid_direct", "3.3d": "EF_grid_upstream", "3.1a": "Flour", "3.1b": "Sugar", "3.1c": "Margarine", "3.1d": "Yeast",
      "3.1e": "Salt", "3.1f": "LDPE", "3.3a": "EF_WTT_diesel", "3.3b": "EF_WTT_petrol", "3.3c": "EF_TD_loss",
      "3.4a": "Truck", "3.4b": "Truck", "3.5a": "Food_landfill", "3.5b": "LDPE_landfill", "3.6a": "Flight",
      "3.6b": "Taxi", "3.7a": "Bus", "3.7b": "EF_trike_pkm", "3.7c": "Motorbike", "3.7d": "Car", "3.12": "LDPE_landfill"}

# ---- Inventory ----
v = wb.create_sheet("Inventory")
header(v, 1, ["Line", "Scope", "Category", "Source", "Activity", "Unit", "Factor", "Factor unit", "tCO2e",
              "Share of total", "Data quality (1 best–5 worst)", "Factor IDs"])
n = len(inv)
for i, row in enumerate(inv.itertuples(), 2):
    v.cell(row=i, column=1, value=row.line)
    v.cell(row=i, column=2, value=row.scope)
    v.cell(row=i, column=3, value=row.category)
    v.cell(row=i, column=4, value=row.source)
    v.cell(row=i, column=5, value=round(row.activity, 3)).fill = INP
    v.cell(row=i, column=6, value=row.unit)
    v.cell(row=i, column=7, value=f"={ref[FX[row.line]]}")
    v.cell(row=i, column=8, value=row.factor_unit)
    v.cell(row=i, column=9, value=f"=E{i}*G{i}/1000")
    v.cell(row=i, column=10, value=f"=I{i}/SUM($I$2:$I${n + 1})").number_format = "0.0%"
    v.cell(row=i, column=11, value=row.dq_mean)
    v.cell(row=i, column=12, value=row.factor_ids)
    v.cell(row=i, column=9).number_format = "#,##0.0"
for col, w in zip("ABCDEFGHIJKL", (6, 9, 30, 36, 14, 12, 12, 14, 11, 10, 12, 16)):
    v.column_dimensions[col].width = w
v.freeze_panes = "A2"

# ---- Summary ----
s = wb.create_sheet("Summary")
header(s, 1, ["Item", "Value", "Unit"])
last = n + 1
loaves = int(pd.read_csv(ROOT / "data" / "synthetic" / "production_log.csv").loaves.sum())
items = [
    ("Scope 1", f'=SUMIF(Inventory!$B$2:$B${last},"Scope 1",Inventory!$I$2:$I${last})', "tCO2e"),
    ("Scope 2 (location-based)", f'=SUMIF(Inventory!$B$2:$B${last},"Scope 2",Inventory!$I$2:$I${last})', "tCO2e"),
    ("Scope 2 (market-based; no instruments, equals location-based)", "=B3", "tCO2e"),
    ("Scope 3", f'=SUMIF(Inventory!$B$2:$B${last},"Scope 3",Inventory!$I$2:$I${last})', "tCO2e"),
    ("Total (Scopes 1, 2, 3)", "=B2+B3+B5", "tCO2e"),
    ("Loaves produced", loaves, "loaves"),
    ("Emissions per loaf (all scopes)", "=B6*1000/B7", "kg CO2e"),
    ("Emissions per kg of bread", "=B6*1000/(B7*0.6)", "kg CO2e"),
    ("Emissions per loaf (Scopes 1+2)", "=(B2+B3)*1000/B7", "kg CO2e"),
    ("Revenue", "=B7*950/1000000", "NGN million"),
    ("Intensity", "=B6/B11", "tCO2e per NGN million"),
]
for i, (k, val, unit) in enumerate(items, 2):
    s.cell(row=i, column=1, value=k)
    s.cell(row=i, column=2, value=val).number_format = "#,##0.000"
    s.cell(row=i, column=3, value=unit)
s.column_dimensions["A"].width = 60
s.column_dimensions["B"].width = 16
wb.save(ROOT / "outputs" / "koko_bakery_ghg_inventory_2025.xlsx")
print("Workbook saved")
