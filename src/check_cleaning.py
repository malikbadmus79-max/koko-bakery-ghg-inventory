"""Test the cleaning step against the truth file written by the generator.

Run:  python src/check_cleaning.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
t = pd.read_csv(ROOT / "data" / "synthetic" / "_truth_activity.csv")
a = pd.read_csv(ROOT / "data" / "clean" / "activity_annual.csv").set_index("source").quantity
tr = t.groupby("source").quantity.sum()

pairs = [
    ("Stationary diesel (generator and ovens)", tr["oven_diesel"] + tr["generator_diesel"]),
    ("Van diesel", tr["van_diesel"]),
    ("Tricycle petrol", tr["tricycle_petrol"]),
    ("Grid electricity", tr["grid_electricity"]),
    ("Flour (wheat, 50 kg bags)", tr["flour"]),
]
rows = []
for name, true in pairs:
    diff = (a[name] - true) / true * 100
    rows.append([name, round(true), round(a[name]), round(diff, 2)])
df = pd.DataFrame(rows, columns=["source", "true", "cleaned", "difference_%"])
print(df.to_string(index=False))
lines = ["# Cleaning check", "",
         "The cleaned annual activity compared with the true values the generator recorded "
         "(`data/synthetic/_truth_activity.csv`). The cleaning script does not read the truth file.", "",
         "| Source | True | Cleaned | Difference |", "|---|---|---|---|"]
lines += [f"| {r[0]} | {r[1]:,} | {r[2]:,} | {r[3]:+.2f}% |" for r in rows]
lines += ["", "Remaining differences come from rounding receipts to whole drums or jerrycans "
          "and from estimating the missing July bill."]
(ROOT / "docs" / "cleaning_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
