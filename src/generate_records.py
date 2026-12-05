"""Generate 12 months of synthetic 2025 records for Kòkò Bakery Ltd (fictional).

All inputs come from docs/assumptions.md (central values). The records deliberately contain
four data problems (plan, section 5): a missing electricity bill, diesel receipts in mixed
units, a duplicated invoice and a keying error. A separate truth file records the true
activity so the cleaning step can be tested.

Run:  python src/generate_records.py
"""
import calendar
import csv
import datetime as dt
import random
from pathlib import Path

SEED = 2025
random.seed(SEED)
OUT = Path(__file__).resolve().parents[1] / "data" / "synthetic"
OUT.mkdir(parents=True, exist_ok=True)
YEAR = 2025

# ---- Central assumptions (docs/assumptions.md) ----
LOAVES_PER_DAY = 6000
LOAF_KG = 0.6
FLOUR_PER_LOAF = 0.42            # kg
SUGAR, MARG, YEAST, SALT = 0.10, 0.08, 0.04, 0.0175   # share of flour mass
BAG_G = 6                         # LDPE bag per loaf, grams
UNSOLD = 0.03
BAKE_MJ_PER_KG = 4.0
DIESEL_MJ_PER_L = 0.840 * 43.0    # 36.12 MJ/L
PROD_HOURS = 20
LOAD_KW = 40
GRID_HOURS = 16                   # mean during production
GEN_L_PER_H = 12.5                # 100 kVA at ~50% load
VANS, VAN_KM, VAN_KM_L = 3, 110, 10
TRIKES, TRIKE_KM, TRIKE_KM_L = 6, 70, 30
DIESEL_PRICE = [1324.4, 1222.2, 1386.3, 1489.7, 1458.3, 1558.3, 1658.3, 1515.6, 1168.1, 1435.2, 1435.2, 1425.2]
PETROL_PRICE = [1122.2, 975.6, 975.0, 1064.6, 1077.1, 1100.3, 1100.3, 983.0, 958.4, 1014.0, 1021.1, 1030.8]
GRID_TARIFF = 70.0                # ₦/kWh, judgement placeholder (assumptions.md, open item 4)
FLOUR_BAG_PRICE = 75000           # ₦ per 50 kg bag, judgement
# Grid supply varies by month (rainy-season faults assumed worse, Jun-Sep)
GRID_HOURS_BY_MONTH = [16.5, 16.5, 16.0, 16.0, 15.5, 14.5, 14.0, 14.0, 14.5, 16.0, 16.5, 17.0]


def prod_days(month):
    """Production days: Monday to Saturday."""
    n = calendar.monthrange(YEAR, month)[1]
    return [dt.date(YEAR, month, d) for d in range(1, n + 1) if dt.date(YEAR, month, d).weekday() < 6]


def write(name, rows, header):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


truth = []          # month, source, quantity, unit
production, receipts, bills, invoices = [], [], [], []
inv_no, rec_no = 1000, 5000

for m in range(1, 13):
    days = prod_days(m)
    loaves = sum(round(random.gauss(LOAVES_PER_DAY, 250)) for _ in days)
    production.append([f"{YEAR}-{m:02d}", len(days), loaves])
    flour_kg = loaves * FLOUR_PER_LOAF

    # Oven diesel (true litres)
    oven_l = loaves * LOAF_KG * BAKE_MJ_PER_KG / DIESEL_MJ_PER_L
    # Generator diesel (true litres)
    grid_h = GRID_HOURS_BY_MONTH[m - 1]
    gen_h = (PROD_HOURS - grid_h) * len(days) * random.uniform(0.95, 1.05)
    gen_l = gen_h * GEN_L_PER_H
    grid_kwh = LOAD_KW * grid_h * len(days) * random.uniform(0.97, 1.03)
    van_l = VANS * VAN_KM * len(days) / VAN_KM_L * random.uniform(0.95, 1.05)
    trike_l = TRIKES * TRIKE_KM * len(days) / TRIKE_KM_L * random.uniform(0.95, 1.05)
    truth += [[f"{YEAR}-{m:02d}", "oven_diesel", round(oven_l, 1), "L"],
              [f"{YEAR}-{m:02d}", "generator_diesel", round(gen_l, 1), "L"],
              [f"{YEAR}-{m:02d}", "grid_electricity", round(grid_kwh, 1), "kWh"],
              [f"{YEAR}-{m:02d}", "van_diesel", round(van_l, 1), "L"],
              [f"{YEAR}-{m:02d}", "tricycle_petrol", round(trike_l, 1), "L"],
              [f"{YEAR}-{m:02d}", "flour", round(flour_kg, 1), "kg"]]

    # Diesel for ovens and generator: bulk deliveries twice a week, mixed units
    stationary_l = oven_l + gen_l
    deliveries = days[::3]
    per = stationary_l / len(deliveries)
    for d in deliveries:
        unit = random.choice(["litres", "drums (200 L)", "jerrycans (25 L)"])
        size = {"litres": 1, "drums (200 L)": 200, "jerrycans (25 L)": 25}[unit]
        qty = max(1, round(per / size)) if size > 1 else round(per)
        litres = qty * size
        price = DIESEL_PRICE[m - 1] * random.uniform(0.98, 1.03)
        rec_no += 1
        receipts.append([f"R{rec_no}", d.isoformat(), "Ikeja Energy Depot (fictional)", "Diesel (AGO)",
                         qty, unit, round(litres * price), "Generator and ovens"])
    # Vehicle fuel: weekly fuel-card statements, always in litres
    for wk in range(0, len(days), 6):
        d = days[wk]
        share = min(6, len(days) - wk) / len(days)
        rec_no += 1
        receipts.append([f"R{rec_no}", d.isoformat(), "Fuel card (fictional)", "Diesel (AGO)",
                         round(van_l * share, 1), "litres", round(van_l * share * DIESEL_PRICE[m - 1]), "Delivery vans"])
        rec_no += 1
        receipts.append([f"R{rec_no}", d.isoformat(), "Fuel card (fictional)", "Petrol (PMS)",
                         round(trike_l * share, 1), "litres", round(trike_l * share * PETROL_PRICE[m - 1]), "Tricycles"])

    # Electricity bill (monthly)
    bills.append([f"{YEAR}-{m:02d}", "Ikeja distribution company (fictional account)",
                  round(grid_kwh), GRID_TARIFF, round(grid_kwh * GRID_TARIFF)])

    # Purchase invoices (weekly)
    weeks = [days[i] for i in range(0, len(days), 6)]
    for d in weeks:
        f = flour_kg / len(weeks)
        items = [("Flour (wheat, 50 kg bags)", round(f / 50), "bags", FLOUR_BAG_PRICE),
                 ("Sugar (refined)", round(f * SUGAR), "kg", 1300),
                 ("Margarine (bakery)", round(f * MARG), "kg", 2600),
                 ("Yeast (fresh)", round(f * YEAST), "kg", 3500),
                 ("Salt", round(f * SALT), "kg", 400),
                 ("Bread bags (LDPE)", round(loaves / len(weeks) * BAG_G / 1000), "kg", 3000)]
        for item, qty, unit, price in items:
            inv_no += 1
            supplier = "Lagos Flour Mills (fictional)" if "Flour" in item else "Mainland Bakery Supplies (fictional)"
            invoices.append([f"INV{inv_no}", d.isoformat(), supplier, item, qty, unit, qty * price])

# Tank stock rose by 300 L over the year (2,000 L to 2,300 L), so purchases exceed use by 300 L
rec_no += 1
receipts.append([f"R{rec_no}", "2025-12-29", "Ikeja Energy Depot (fictional)", "Diesel (AGO)",
                 300, "litres", round(300 * DIESEL_PRICE[11]), "Generator and ovens"])

# ---- Deliberate data problems ----
# 1. Missing electricity bill: July is absent
bills = [b for b in bills if b[0] != f"{YEAR}-07"]
# 2. Mixed units: already present in diesel receipts
# 3. Duplicated invoice: one flour invoice entered twice
dup = next(i for i in invoices if i[3].startswith("Flour") and i[1].startswith(f"{YEAR}-05"))
invoices.append(list(dup))
# 4. Keying error: one vehicle diesel receipt has an extra zero in the quantity
k = next(i for i, r in enumerate(receipts) if r[7] == "Delivery vans" and r[1].startswith(f"{YEAR}-09"))
receipts[k][4] = round(receipts[k][4] * 10, 1)

random.shuffle(invoices)   # records arrive unordered, as in real files

write("production_log.csv", production, ["month", "production_days", "loaves"])
write("fuel_receipts.csv", sorted(receipts, key=lambda r: r[1]),
      ["receipt_no", "date", "supplier", "fuel", "quantity", "unit", "amount_ngn", "used_for"])
write("electricity_bills.csv", bills, ["month", "account", "kwh", "tariff_ngn_per_kwh", "amount_ngn"])
write("purchase_invoices.csv", invoices, ["invoice_no", "date", "supplier", "item", "quantity", "unit", "amount_ngn"])
write("diesel_stock_checks.csv",
      [["2025-01-01", 2000], ["2025-03-31", 2400], ["2025-06-30", 1800], ["2025-09-30", 2600], ["2025-12-31", 2300]],
      ["date", "litres_in_tank"])
write("refrigerant_service.csv",
      [["2025-03-14", "Split AC, packing room", "R-410A", 0.6],
       ["2025-06-20", "Cold room", "R-404A", 1.0],
       ["2025-08-09", "Split AC, office", "R-410A", 0.4]],
      ["date", "equipment", "refrigerant", "kg_recharged"])

total_loaves = sum(p[2] for p in production)
waste = []
for p in production:
    waste.append([p[0], "Unsold and rejected bread", round(p[2] * UNSOLD * LOAF_KG / 1000, 2), "tonnes", "Licensed collector to landfill"])
    waste.append([p[0], "Plastic bag offcuts", 0.02, "tonnes", "Licensed collector to landfill"])
write("waste_notes.csv", waste, ["month", "waste_type", "quantity", "unit", "route"])

modes = ["danfo bus"] * 22 + ["tricycle"] * 8 + ["motorcycle"] * 7 + ["walk"] * 5 + ["private car"] * 3
random.shuffle(modes)
survey = [[f"S{i + 1:02d}", mode, 0 if mode == "walk" else round(random.uniform(4, 16), 1), 6]
          for i, mode in enumerate(modes)]
write("commuting_survey.csv", survey, ["staff_id", "main_mode", "one_way_km", "days_per_week"])
write("travel_expenses.csv",
      [["2025-02-11", "Flight", "Lagos-Abuja return", 2], ["2025-05-06", "Flight", "Lagos-Abuja return", 2],
       ["2025-08-19", "Flight", "Lagos-Abuja return", 2], ["2025-11-04", "Flight", "Lagos-Abuja return", 2],
       ["2025-01-01", "Taxi", "Local client visits, whole year", 1800]],
      ["date", "mode", "description", "quantity"])  # flights: legs; taxi: km
write("_truth_activity.csv", truth, ["month", "source", "quantity", "unit"])
print("Records written to", OUT, "| loaves:", total_loaves)
