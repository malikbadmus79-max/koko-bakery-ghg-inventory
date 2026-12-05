"""Calculate the 2025 GHG inventory of Kòkò Bakery Ltd (fictional).

Reads the cleaned activity data and the factor register values (docs/factor_register.md),
writes every inventory line with its factor, source and data-quality score, then runs the
Monte Carlo uncertainty analysis (plan, section 7).

Run:  python src/calculate.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN, SYN, OUT = ROOT / "data" / "clean", ROOT / "data" / "synthetic", ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# ---------------- Factors (docs/factor_register.md) ----------------
GWP_CH4, GWP_N2O = 27.0, 273          # AR6; non-fossil CH4 for combustion (amendment A1)
DIESEL_MJ_L = 0.840 * 43.0            # F8 × F2
PETROL_MJ_L = 0.745 * 44.3            # F9 × F4


def comb(co2, ch4, n2o):
    """kg CO2e per MJ from IPCC kg/TJ factors."""
    return (co2 + ch4 * GWP_CH4 + n2o * GWP_N2O) / 1e6


EF = {
    "diesel_stationary": DIESEL_MJ_L * comb(74100, 10, 0.6),    # F1, F5
    "diesel_road": DIESEL_MJ_L * comb(74100, 3.9, 3.9),         # F1, F6
    "petrol_road": PETROL_MJ_L * comb(69300, 33, 3.2),          # F3, F7
    "R410A": 0.5 * 771 + 0.5 * 3740,                            # G9
    "R404A": 0.44 * 3740 + 0.52 * 5810 + 0.04 * 1530,           # G10
    "grid": 0.424749,                                           # E1, kg CO2e/kWh (lifecycle)
    # Amendment A2: Scope 2 uses the direct-combustion estimate (E2); the upstream part of the
    # lifecycle factor is reported in Scope 3 category 3, as the GHG Protocol scopes require.
    "grid_direct": 0.6348 * 56.1 * 3.6 / 0.35 / 1000,          # E2: gas share × IPCC gas CO2 ÷ fleet efficiency
    "flour": 0.791, "sugar": 3.2, "margarine": 2.58, "yeast": 2.11, "salt": 0.632,   # S1–S5
    "ldpe_t": 2965.0779,                                        # S6, per tonne
    "truck_tkm": 0.36362,                                       # S7, rigid 7.5–17 t
    "wtt_diesel": DIESEL_MJ_L * 17.5 / 1000,                    # S8 provisional, g/MJ → kg/L
    "wtt_petrol": PETROL_MJ_L * 18.3 / 1000,
    "tld": 0.0723,                                              # E3, NERC TLF H2 2025 (7.19%, 7.27%)
    "food_landfill_t": 700.30886, "ldpe_landfill_t": 8.98311,   # S9
    "bus_pkm": 0.10385, "motorbike_km": 0.08319, "taxi_pkm": 0.14861, "car_km": 0.17304,   # S10
    "flight_pkm": 0.13552,                                      # S11, without radiative forcing
}

# ---------------- Activity ----------------
a = pd.read_csv(CLEAN / "activity_annual.csv").set_index("source").quantity
purch = {k: a[k] for k in a.index if k not in ("Stationary diesel (generator and ovens)", "Van diesel",
                                             "Tricycle petrol", "Grid electricity")}
flour_kg = a["Flour (wheat, 50 kg bags)"]
other_kg = sum(v for k, v in purch.items() if not k.startswith("Flour"))
refr = pd.read_csv(SYN / "refrigerant_service.csv").groupby("refrigerant").kg_recharged.sum()
waste = pd.read_csv(SYN / "waste_notes.csv").groupby("waste_type").quantity.sum()
survey = pd.read_csv(SYN / "commuting_survey.csv")
loaves = pd.read_csv(SYN / "production_log.csv").loaves.sum()

WEEKS = 48                       # working weeks per staff member (judgement)
survey["km_year"] = survey.one_way_km * 2 * survey.days_per_week * WEEKS
km = survey.groupby("main_mode").km_year.sum()
TRIKE_OCC = 3                    # passengers sharing a tricycle (judgement)
FLIGHT_KM = 520 * 1.08           # Lagos–Abuja great-circle ≈ 520 km (judgement), +8% uplift (UK method)

# line: (id, scope, category, description, activity, unit, factor key or value, factor unit, sources, DQ scores R,C,T,G,Tech)
L = [
    ("1.1", "Scope 1", "Stationary combustion", "Diesel, generator and ovens", a["Stationary diesel (generator and ovens)"], "L", "diesel_stationary", "kg CO2e/L", "F1 F2 F5 F8", (2, 1, 1, 2, 2)),
    ("1.2", "Scope 1", "Mobile combustion", "Diesel, delivery vans", a["Van diesel"], "L", "diesel_road", "kg CO2e/L", "F1 F2 F6 F8", (1, 1, 1, 2, 2)),
    ("1.3", "Scope 1", "Mobile combustion", "Petrol, tricycles", a["Tricycle petrol"], "L", "petrol_road", "kg CO2e/L", "F3 F4 F7 F9", (1, 1, 1, 2, 3)),
    ("1.4", "Scope 1", "Fugitive", "R-410A recharged (AC)", refr["R-410A"], "kg", "R410A", "kg CO2e/kg", "G5 G6 G9", (2, 3, 1, 1, 1)),
    ("1.5", "Scope 1", "Fugitive", "R-404A recharged (cold room)", refr["R-404A"], "kg", "R404A", "kg CO2e/kg", "G6 G7 G8 G10", (2, 3, 1, 1, 1)),
    ("2.1", "Scope 2", "Purchased electricity (location-based)", "Grid electricity", a["Grid electricity"], "kWh", "grid_direct", "kg CO2e/kWh", "E2", (2, 2, 1, 1, 4)),
    ("3.1a", "Scope 3", "Cat. 1 Purchased goods", "Wheat flour", flour_kg, "kg", "flour", "kg CO2e/kg", "S1", (1, 1, 2, 4, 3)),
    ("3.1b", "Scope 3", "Cat. 1 Purchased goods", "Sugar", a["Sugar (refined)"], "kg", "sugar", "kg CO2e/kg", "S2", (1, 1, 3, 3, 3)),
    ("3.1c", "Scope 3", "Cat. 1 Purchased goods", "Margarine", a["Margarine (bakery)"], "kg", "margarine", "kg CO2e/kg", "S3", (1, 1, 2, 4, 3)),
    ("3.1d", "Scope 3", "Cat. 1 Purchased goods", "Fresh yeast (proxy factor)", a["Yeast (fresh)"], "kg", "yeast", "kg CO2e/kg", "S4", (1, 1, 2, 4, 5)),
    ("3.1e", "Scope 3", "Cat. 1 Purchased goods", "Salt", a["Salt"], "kg", "salt", "kg CO2e/kg", "S5", (1, 1, 2, 4, 2)),
    ("3.1f", "Scope 3", "Cat. 1 Purchased goods", "LDPE bread bags", a["Bread bags (LDPE)"] / 1000, "t", "ldpe_t", "kg CO2e/t", "S6", (1, 1, 2, 3, 2)),
    ("3.3a", "Scope 3", "Cat. 3 Fuel and energy", "Well-to-tank, diesel (provisional)", a["Stationary diesel (generator and ovens)"] + a["Van diesel"], "L", "wtt_diesel", "kg CO2e/L", "S8", (2, 1, 2, 3, 3)),
    ("3.3b", "Scope 3", "Cat. 3 Fuel and energy", "Well-to-tank, petrol (provisional)", a["Tricycle petrol"], "L", "wtt_petrol", "kg CO2e/L", "S8", (2, 1, 2, 3, 3)),
    ("3.3c", "Scope 3", "Cat. 3 Fuel and energy", "Grid transmission losses", a["Grid electricity"], "kWh", EF["grid"] * EF["tld"] / (1 - EF["tld"]), "kg CO2e/kWh", "E1 E3", (2, 2, 1, 1, 3)),
    ("3.3d", "Scope 3", "Cat. 3 Fuel and energy", "Upstream of grid electricity (lifecycle minus direct)", a["Grid electricity"], "kWh", EF["grid"] - EF["grid_direct"], "kg CO2e/kWh", "E1 E2", (3, 2, 1, 1, 4)),
    ("3.4a", "Scope 3", "Cat. 4 Upstream transport", "Flour, mill to bakery (40 km)", flour_kg / 1000 * 40, "t-km", "truck_tkm", "kg CO2e/t-km", "S7", (4, 2, 2, 4, 3)),
    ("3.4b", "Scope 3", "Cat. 4 Upstream transport", "Other inputs (25 km)", other_kg / 1000 * 25, "t-km", "truck_tkm", "kg CO2e/t-km", "S7", (4, 2, 2, 4, 3)),
    ("3.5a", "Scope 3", "Cat. 5 Waste", "Bread waste to landfill", waste["Unsold and rejected bread"], "t", "food_landfill_t", "kg CO2e/t", "S9", (2, 2, 2, 4, 3)),
    ("3.5b", "Scope 3", "Cat. 5 Waste", "Plastic offcuts to landfill", waste["Plastic bag offcuts"], "t", "ldpe_landfill_t", "kg CO2e/t", "S9", (2, 2, 2, 4, 3)),
    ("3.6a", "Scope 3", "Cat. 6 Business travel", "Flights Lagos–Abuja (8 legs)", 8 * FLIGHT_KM, "passenger-km", "flight_pkm", "kg CO2e/pkm", "S11", (2, 1, 1, 4, 2)),
    ("3.6b", "Scope 3", "Cat. 6 Business travel", "Taxis", 1800, "passenger-km", "taxi_pkm", "kg CO2e/pkm", "S10", (3, 2, 1, 4, 3)),
    ("3.7a", "Scope 3", "Cat. 7 Commuting", "Danfo bus", km["danfo bus"], "passenger-km", "bus_pkm", "kg CO2e/pkm", "S10", (3, 2, 1, 4, 4)),
    ("3.7b", "Scope 3", "Cat. 7 Commuting", "Tricycle (shared by 3)", km["tricycle"], "passenger-km", EF["motorbike_km"] / TRIKE_OCC, "kg CO2e/pkm", "S10", (3, 2, 1, 4, 5)),
    ("3.7c", "Scope 3", "Cat. 7 Commuting", "Motorcycle taxi", km["motorcycle"], "km", "motorbike_km", "kg CO2e/km", "S10", (3, 2, 1, 4, 4)),
    ("3.7d", "Scope 3", "Cat. 7 Commuting", "Private car", km["private car"], "km", "car_km", "kg CO2e/km", "S10", (3, 2, 1, 4, 3)),
    ("3.12", "Scope 3", "Cat. 12 End of life", "Bread bags to landfill", a["Bread bags (LDPE)"] / 1000, "t", "ldpe_landfill_t", "kg CO2e/t", "S9", (2, 2, 2, 4, 3)),
]

rows = []
for (lid, scope, cat, desc, act, unit, f, funit, src, dq) in L:
    fv = EF[f] if isinstance(f, str) else f
    rows.append({"line": lid, "scope": scope, "category": cat, "source": desc, "activity": act, "unit": unit,
                 "factor": fv, "factor_unit": funit, "tCO2e": act * fv / 1000, "factor_ids": src,
                 "dq_reliability": dq[0], "dq_completeness": dq[1], "dq_time": dq[2], "dq_geography": dq[3],
                 "dq_technology": dq[4], "dq_mean": round(sum(dq) / 5, 1)})
inv = pd.DataFrame(rows)
total = inv.tCO2e.sum()
inv["share_%"] = inv.tCO2e / total * 100
inv.to_csv(OUT / "inventory_lines.csv", index=False)

by_scope = inv.groupby("scope").tCO2e.sum()
s12 = by_scope["Scope 1"] + by_scope["Scope 2"]
revenue_m = loaves * 950 / 1e6
summary = {
    "loaves": int(loaves), "Scope 1": by_scope["Scope 1"], "Scope 2": by_scope["Scope 2"],
    "Scope 3": by_scope["Scope 3"], "Total": total,
    "kgCO2e per loaf (all scopes)": total * 1000 / loaves,
    "kgCO2e per kg bread (all scopes)": total * 1000 / (loaves * 0.6),
    "kgCO2e per loaf (Scope 1+2)": s12 * 1000 / loaves,
    "tCO2e per NGN million revenue": total / revenue_m,
}
pd.Series(summary).to_csv(OUT / "summary.csv", header=["value"])

# ---------------- Monte Carlo (10,000 runs, seed 2025) ----------------
rng = np.random.default_rng(2025)
N = 10_000
# Triangular (low, mode, high) multipliers on each line's emissions, combining activity and factor uncertainty.
# Activity ranges come from data quality; factor ranges from the register (IPCC ranges, alternative sources).
TRI = {
    "1.1": (0.95, 1, 1.04), "1.2": (0.97, 1, 1.03), "1.3": (0.96, 1, 1.06), "1.4": (0.7, 1, 1.3), "1.5": (0.7, 1, 1.3),
    "2.1": (0.85, 1, 1.30),            # direct estimate: fleet efficiency 30–45% (E2)
    "3.1a": (0.85, 1, 2.0),            # flour 0.79 (FR) to 1.57 (global mean)
    "3.1b": (0.23, 1, 1.25),           # sugar: beet 0.75 to cane 3.2 (+25%)
    "3.1c": (0.78, 1, 2.58),           # margarine up to palm oil 6.65
    "3.1d": (0.24, 1, 1.42),           # yeast proxy 0.5–3.0
    "3.1e": (0.5, 1, 1.5), "3.1f": (0.8, 1, 1.3),
    "3.3a": (0.8, 1, 1.3), "3.3b": (0.8, 1, 1.3), "3.3c": (0.9, 1, 3.0), "3.3d": (0.5, 1, 1.5),   # distribution losses not published
    "3.4a": (0.5, 1, 2.0), "3.4b": (0.5, 1, 2.0),
    "3.5a": (0.6, 1, 2.0), "3.5b": (0.5, 1, 2.0),   # unmanaged dumpsites emit more methane
    "3.6a": (0.9, 1, 1.7), "3.6b": (0.6, 1, 1.5),   # flights: up to with-RF value
    "3.7a": (0.5, 1, 2.0), "3.7b": (0.5, 1, 2.0), "3.7c": (0.5, 1, 2.0), "3.7d": (0.5, 1, 2.0),
    "3.12": (0.5, 1, 3.0),
}
sims = np.zeros(N)
scope_sims = {s: np.zeros(N) for s in ("Scope 1", "Scope 2", "Scope 3")}
for _, r in inv.iterrows():
    lo, mo, hi = TRI[r.line]
    draw = r.tCO2e * rng.triangular(lo, mo, hi, N)
    sims += draw
    scope_sims[r.scope] += draw
unc = [{"item": "Total", "central": total, "p2.5": np.percentile(sims, 2.5), "median": np.median(sims),
        "p97.5": np.percentile(sims, 97.5)}]
for s, v in scope_sims.items():
    unc.append({"item": s, "central": by_scope[s], "p2.5": np.percentile(v, 2.5), "median": np.median(v),
                "p97.5": np.percentile(v, 97.5)})
pd.DataFrame(unc).to_csv(OUT / "uncertainty.csv", index=False)

# ---------------- Grid sensitivity (E2) ----------------
GAS_SHARE, FLEET_EFF = 0.6348, 0.35           # Ember 2025 gas share; fleet efficiency (judgement, 30–45%)
direct = GAS_SHARE * 56.1 * 3.6 / FLEET_EFF / 1000   # kg CO2/kWh (IPCC natural gas 56,100 kg/TJ)
pd.Series({"lifecycle_kg_per_kWh": EF["grid"], "direct_estimate_kg_per_kWh": direct,
           "scope2_lifecycle_t": by_scope["Scope 2"], "scope2_direct_t": a["Grid electricity"] * direct / 1000}
          ).to_csv(OUT / "grid_sensitivity.csv", header=["value"])

pd.set_option("display.width", 200)
print(inv[["line", "source", "activity", "unit", "factor", "tCO2e", "share_%", "dq_mean"]].round(3).to_string(index=False))
print(pd.Series(summary).round(3).to_string())
print(pd.DataFrame(unc).round(1).to_string(index=False))
print("grid direct estimate kg/kWh:", round(direct, 3))
