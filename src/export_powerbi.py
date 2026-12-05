"""Export the tables the Power BI dashboard reads (data/powerbi/).

Monthly emissions come from monthly activity in data/clean and the synthetic records,
multiplied by each line's factor in outputs/inventory_lines.csv. Every line's 12 months must
add up to its annual value within 0.01%.

Run:  python src/export_powerbi.py
"""
import calendar
import datetime as dt
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN, SYN, OUT = ROOT / "data" / "clean", ROOT / "data" / "synthetic", ROOT / "outputs"
PBI = ROOT / "data" / "powerbi"
PBI.mkdir(parents=True, exist_ok=True)
MONTHS = [f"2025-{m:02d}" for m in range(1, 13)]
inv = pd.read_csv(OUT / "inventory_lines.csv")


def shares(series):
    """Monthly shares of an activity series indexed by month."""
    s = series.reindex(MONTHS, fill_value=0).astype(float)
    return s / s.sum()


r = pd.read_csv(CLEAN / "fuel_receipts_clean.csv")
r["month"] = r.date.str[:7]
fuel = r.groupby(["used_for", "month"]).litres.sum()
elec = pd.read_csv(CLEAN / "electricity_clean.csv").set_index("month").kwh
p = pd.read_csv(CLEAN / "purchases_clean.csv")
p["month"] = p.date.str[:7]
buy = p.groupby(["item", "month"]).kg.sum()
waste = pd.read_csv(SYN / "waste_notes.csv").groupby(["waste_type", "month"]).quantity.sum()
prod = pd.read_csv(SYN / "production_log.csv").set_index("month")
refr = pd.read_csv(SYN / "refrigerant_service.csv")
refr["month"] = refr.date.str[:7]
days = prod.production_days

stat = fuel["Generator and ovens"]
diesel_all = stat.add(fuel["Delivery vans"], fill_value=0)
other_items = [i for i in p.item.unique() if not i.startswith("Flour")]
other = p[p.item.isin(other_items)].groupby("month").kg.sum()
flights = pd.Series({"2025-02": 2, "2025-05": 2, "2025-08": 2, "2025-11": 2})

RULE = {  # line: (monthly shares, method)
    "1.1": (shares(stat), "Receipts by month, scaled for tank stock change"),
    "1.2": (shares(fuel["Delivery vans"]), "Fuel-card statements by month"),
    "1.3": (shares(fuel["Tricycles"]), "Fuel-card statements by month"),
    "1.4": (shares(refr[refr.refrigerant == "R-410A"].groupby("month").kg_recharged.sum()), "Service date"),
    "1.5": (shares(refr[refr.refrigerant == "R-404A"].groupby("month").kg_recharged.sum()), "Service date"),
    "2.1": (shares(elec), "Electricity bills (July estimated)"),
    "3.1a": (shares(buy["Flour (wheat, 50 kg bags)"]), "Invoice month"),
    "3.1b": (shares(buy["Sugar (refined)"]), "Invoice month"),
    "3.1c": (shares(buy["Margarine (bakery)"]), "Invoice month"),
    "3.1d": (shares(buy["Yeast (fresh)"]), "Invoice month"),
    "3.1e": (shares(buy["Salt"]), "Invoice month"),
    "3.1f": (shares(buy["Bread bags (LDPE)"]), "Invoice month"),
    "3.3a": (shares(diesel_all), "Diesel use by month"),
    "3.3b": (shares(fuel["Tricycles"]), "Petrol use by month"),
    "3.3c": (shares(elec), "Electricity bills"),
    "3.3d": (shares(elec), "Electricity bills"),
    "3.4a": (shares(buy["Flour (wheat, 50 kg bags)"]), "Flour invoice month"),
    "3.4b": (shares(other), "Invoice month"),
    "3.5a": (shares(waste["Unsold and rejected bread"]), "Waste notes"),
    "3.5b": (shares(waste["Plastic bag offcuts"]), "Waste notes"),
    "3.6a": (shares(flights), "Flight dates"),
    "3.6b": (shares(days), "Spread by production days"),
    "3.7a": (shares(days), "Spread by production days"),
    "3.7b": (shares(days), "Spread by production days"),
    "3.7c": (shares(days), "Spread by production days"),
    "3.7d": (shares(days), "Spread by production days"),
    "3.12": (shares(buy["Bread bags (LDPE)"]), "Bag purchase month"),
}
assert set(RULE) == set(inv.line), set(inv.line) ^ set(RULE)

rows = []
for _, l in inv.iterrows():
    sh, method = RULE[l.line]
    for m in MONTHS:
        rows.append({"month": m, "line": l.line, "tCO2e": l.tCO2e * sh[m], "monthly_method": method})
fm = pd.DataFrame(rows)
chk = fm.groupby("line").tCO2e.sum().reindex(inv.line).values - inv.tCO2e.values
assert abs(chk).max() / inv.tCO2e.min() < 1e-4, "Monthly totals do not tie to the annual inventory"
fm.to_csv(PBI / "fact_emissions_monthly.csv", index=False)

# Source groups used across the dashboard (same as the report chart)
GROUP = {"3.1a": "Wheat flour", "1.1": "Diesel, ovens and generator", "3.1b": "Sugar", "3.1c": "Margarine",
         "3.3a": "Fuel and grid upstream", "3.3b": "Fuel and grid upstream", "3.3c": "Fuel and grid upstream",
         "3.3d": "Fuel and grid upstream", "2.1": "Grid electricity", "3.1d": "Yeast", "1.2": "Vehicle fuel",
         "1.3": "Vehicle fuel", "3.1f": "Bread bags", "3.12": "Bread bags", "3.5a": "Bread waste", "3.5b": "Bread waste",
         "3.6a": "Commuting and travel", "3.6b": "Commuting and travel", "3.7a": "Commuting and travel",
         "3.7b": "Commuting and travel", "3.7c": "Commuting and travel", "3.7d": "Commuting and travel",
         "3.4a": "Supplier transport", "3.4b": "Supplier transport", "3.1e": "Salt", "1.4": "Refrigerant leaks",
         "1.5": "Refrigerant leaks"}
dim = inv.drop(columns=["tCO2e", "share_%"]).copy()
dim["source_group"] = dim.line.map(GROUP)
dim.to_csv(PBI / "dim_line.csv", index=False)

pd.DataFrame({"month": MONTHS, "month_name": [calendar.month_abbr[int(m[5:])] for m in MONTHS],
              "month_start": [dt.date(2025, int(m[5:]), 1).isoformat() for m in MONTHS],
              "production_days": [int(days[m]) for m in MONTHS], "loaves": [int(prod.loaves[m]) for m in MONTHS]}
             ).to_csv(PBI / "dim_month.csv", index=False)

pd.read_csv(OUT / "uncertainty.csv").to_csv(PBI / "fact_uncertainty.csv", index=False)
pd.read_csv(OUT / "abatement_options.csv").to_csv(PBI / "fact_abatement.csv", index=False)
t = pd.read_csv(OUT / "target.csv", index_col=0).value
base, target = t["base_2025_scope12_t"], t["target_2030_scope12_t"]
pd.DataFrame({"year": range(2025, 2031),
              "target_path_t": [base * (1 - 0.042 * (y - 2025)) for y in range(2025, 2031)]}
             ).to_csv(PBI / "fact_target_path.csv", index=False)
pd.read_csv(OUT / "summary.csv").to_csv(PBI / "kpi_reference.csv", index=False)
print("Power BI tables written; monthly totals tie to the inventory (max diff", abs(chk).max(), "t)")
print(fm.groupby("month").tCO2e.sum().round(1).to_string())
