"""Clean the synthetic 2025 records of Kòkò Bakery Ltd (fictional) into activity data.

Uses only rules an analyst could apply to the records themselves. The truth file is NOT
read here; it is used afterwards by src/check_cleaning.py to test this step.

Run:  python src/clean_records.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "synthetic", ROOT / "data" / "clean"
OUT.mkdir(parents=True, exist_ok=True)
log = []


def note(issue, rule, action, effect):
    log.append({"issue": issue, "rule": rule, "action": action, "effect": effect})


# ---- 1. Fuel receipts: standardise units ----
r = pd.read_csv(RAW / "fuel_receipts.csv")
size = {"litres": 1, "drums (200 L)": 200, "jerrycans (25 L)": 25}
unknown = set(r.unit) - set(size)
assert not unknown, f"Unknown units: {unknown}"
r["litres"] = r.quantity * r.unit.map(size)
n_conv = int((r.unit != "litres").sum())
note("Mixed units on diesel receipts", "Unit must be litres",
     "Converted drums (×200) and jerrycans (×25) to litres", f"{n_conv} receipts converted")

# ---- 2. Fuel receipts: keying errors ----
# Implied price = amount ÷ litres. A genuine receipt sits close to the pump price of its month.
r["month"] = r.date.str[:7]
r["implied_price"] = r.amount_ngn / r.litres
med = r.groupby(["month", "fuel"]).implied_price.transform("median")
bad = r[(r.implied_price < 0.5 * med) | (r.implied_price > 2 * med)]
for _, b in bad.iterrows():
    corrected = b.amount_ngn / med[b.name]
    note(f"Keying error, receipt {b.receipt_no}",
         "Implied price outside 0.5–2× the month's median for that fuel",
         f"Litres recomputed from the naira amount ÷ median price: {b.litres:.1f} L → {corrected:.1f} L",
         f"{b.litres - corrected:,.1f} L removed")
    r.loc[b.name, "litres"] = round(corrected, 1)
r.to_csv(OUT / "fuel_receipts_clean.csv", index=False)

# ---- 3. Stationary diesel: purchases adjusted for tank stock change ----
s = pd.read_csv(RAW / "diesel_stock_checks.csv")
stock_change = s.litres_in_tank.iloc[-1] - s.litres_in_tank.iloc[0]
stat = r[r.used_for == "Generator and ovens"].litres.sum()
note("Diesel stored, not burned", "Use = purchases − increase in tank stock (1 Jan to 31 Dec)",
     f"Purchases {stat:,.0f} L minus stock increase {stock_change:,.0f} L",
     f"Stationary use {stat - stock_change:,.0f} L")

# ---- 4. Electricity: missing bill ----
e = pd.read_csv(RAW / "electricity_bills.csv")
months = [f"2025-{m:02d}" for m in range(1, 13)]
missing = sorted(set(months) - set(e.month))
e = e.set_index("month").reindex(months)
e["estimated"] = e.kwh.isna()
for m in missing:
    i = months.index(m)
    est = (e.kwh.iloc[i - 1] + e.kwh.iloc[i + 1]) / 2
    e.loc[m, "kwh"] = round(est)
    note(f"Missing electricity bill ({m})", "12 monthly bills required",
         "Estimated as the average of the months before and after; flagged as an estimate",
         f"{est:,.0f} kWh estimated")
e.reset_index().to_csv(OUT / "electricity_clean.csv", index=False)

# ---- 5. Invoices: duplicates ----
v = pd.read_csv(RAW / "purchase_invoices.csv")
dups = v[v.duplicated(keep="first")]
for _, d in dups.iterrows():
    note(f"Duplicated invoice {d.invoice_no}", "Each invoice number once",
         "Second copy removed", f"−{d['quantity']} {d['unit']} of {d['item']}")
v = v.drop_duplicates(keep="first")
assert v.invoice_no.is_unique
v["kg"] = v.quantity * v.unit.map({"bags": 50, "kg": 1})
v.to_csv(OUT / "purchases_clean.csv", index=False)

# ---- 6. Activity summary (annual) ----
fuel = r.groupby("used_for").litres.sum()
act = [
    ("Scope 1", "Stationary diesel (generator and ovens)", stat - stock_change, "L"),
    ("Scope 1", "Van diesel", fuel["Delivery vans"], "L"),
    ("Scope 1", "Tricycle petrol", fuel["Tricycles"], "L"),
    ("Scope 2", "Grid electricity", e.kwh.sum(), "kWh"),
]
for item, g in v.groupby("item"):
    act.append(("Scope 3 cat. 1", item, g.kg.sum(), "kg"))
pd.DataFrame(act, columns=["scope", "source", "quantity", "unit"]).round(1).to_csv(OUT / "activity_annual.csv", index=False)

# ---- Log ----
with open(ROOT / "docs" / "cleaning_log.md", "w", encoding="utf-8") as f:
    f.write("# Cleaning log\n\nProduced by `src/clean_records.py`. Each issue, the rule that found it, "
            "and the action taken.\n\n| # | Issue | Rule | Action | Effect |\n|---|---|---|---|---|\n")
    for i, x in enumerate(log, 1):
        f.write(f"| {i} | {x['issue']} | {x['rule']} | {x['action']} | {x['effect']} |\n")
print(pd.DataFrame(log).to_string())
