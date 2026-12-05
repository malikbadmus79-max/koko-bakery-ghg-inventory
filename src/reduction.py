"""Phase 4: costed reduction options, marginal abatement cost curve and 2030 target.

Options are applied in order (cheapest first) so savings are not double counted.
Costs are annualised: capex × capital recovery factor + change in running cost.
Negative cost per tonne = the option saves money.

Run:  python src/reduction.py
"""
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
inv = pd.read_csv(OUT / "inventory_lines.csv").set_index("line")
EF = inv.factor

# ---- Prices and economics (docs/phase4_reduction.md) ----
DIESEL = sum([1324.4, 1222.2, 1386.3, 1489.7, 1458.3, 1558.3, 1658.3, 1515.6, 1168.1, 1435.2, 1435.2, 1425.2]) / 12
PETROL = sum([1122.2, 975.6, 975.0, 1064.6, 1077.1, 1100.3, 1100.3, 983.0, 958.4, 1014.0, 1021.1, 1030.8]) / 12
LPG_PER_KG = 1500        # ₦, bulk; NBS 12.5 kg refill ≈ ₦20,600–21,000 in mid-2025 (≈ ₦1,650–1,680/kg retail)
GRID_TARIFF = 70         # ₦/kWh, placeholder (assumptions.md)
SOLAR_LCOE = 190         # ₦/kWh, business solar + battery, Hidden Power Plant (₦176–202, May 2026)
RATE = 0.15              # real discount rate (judgement)


def crf(years, r=RATE):
    return r * (1 + r) ** years / ((1 + r) ** years - 1)


DIESEL_MJ_L = 0.840 * 43.0
stat_l = inv.loc["1.1", "activity"]
gen_l = 17287.5                        # load-model estimate (phase3_results.md, section 2)
oven_l = stat_l - gen_l
ef_stat, ef_wtt_d = EF["1.1"], EF["3.3a"]
lpg_ef_mj = (63100 + 5 * 27.0 + 0.1 * 273) / 1e6       # IPCC LPG, commercial CH4 5 / N2O 0.1 kg/TJ
LPG_MJ_KG = 47.3

opts = []


def add(name, scope, t_avoided, capex, life, d_running, note):
    """d_running: change in annual running cost, ₦ (negative = saving)."""
    annual = capex * crf(life) + d_running if capex else d_running
    opts.append({"option": name, "scope": scope, "tCO2e_avoided": t_avoided, "capex_ngn_m": capex / 1e6,
                 "life_years": life, "annual_cost_ngn_m": annual / 1e6,
                 "ngn_per_tCO2e": annual / t_avoided, "note": note})


# 1. Oven efficiency: batch scheduling, switching off between batches, burner tuning (JRC: up to 7.5–11%)
saved_l = 0.10 * oven_l
add("Oven efficiency (scheduling, burner tuning)", "1", saved_l * (ef_stat + ef_wtt_d) / 1000, 3e6, 5,
    -saved_l * DIESEL + 0.5e6, "10% of oven diesel; JRC best practice 7.5–11%")
oven_l2 = oven_l - saved_l

# 2. Oven fuel switch, diesel to LPG (same useful heat)
mj = oven_l2 * DIESEL_MJ_L
lpg_kg = mj / LPG_MJ_KG
t_before = oven_l2 * (ef_stat + ef_wtt_d) / 1000
t_after = mj * lpg_ef_mj / 1000 + mj * 7.6 / 1e6     # + LPG well-to-tank 7.6 g/MJ (provisional, as S8)
add("Oven fuel switch: diesel to LPG", "1", t_before - t_after, 8e6, 10,
    lpg_kg * LPG_PER_KG - oven_l2 * DIESEL, "Burner conversion of 2 rack ovens (capex judgement)")

# 3. Solar + battery replacing generator hours
gen_kwh = gen_l / 12.5 * 40
annual_solar = gen_kwh * SOLAR_LCOE             # LCOE already includes capex
add("Solar + battery to replace the generator", "1", gen_l * (ef_stat + ef_wtt_d) / 1000, 0, 10,
    annual_solar - gen_l * DIESEL * 1.10, "Cost via Hidden Power Plant LCOE; diesel saving incl. 10% maintenance")

# 4. Thinner bread bags (6 g → 5 g)
bag_t = inv.loc["3.1f", "activity"] / 6
add("Thinner bread bags (6 g to 5 g)", "3", bag_t * (EF["3.1f"] + EF["3.12"]) / 1000, 0, 1,
    -bag_t * 1000 * 3000, "Supplier specification change")

# 5. Cut unsold bread from 3% to 2% (better ordering)
cut = 1 - 0.97 / 0.98                    # share of production no longer needed
prod_lines = ["1.1", "3.1a", "3.1b", "3.1c", "3.1d", "3.1e", "3.1f", "3.3a", "3.4a", "3.4b", "3.12"]
t = inv.loc[prod_lines, "tCO2e"].sum() * cut + inv.loc["3.5a", "tCO2e"] / 3
ingredient_cost = (inv.loc["3.1a", "activity"] / 50 * 75000 + inv.loc["3.1b", "activity"] * 1300
                   + inv.loc["3.1c", "activity"] * 2600 + inv.loc["3.1d", "activity"] * 3500)
add("Cut unsold bread from 3% to 2%", "1,3", t, 1e6, 3, -(ingredient_cost + oven_l * DIESEL) * cut,
    "Demand forecasting with distributors")

# 6. Recipe: sugar 10% → 8% of flour (needs customer testing)
sugar_cut = inv.loc["3.1b", "activity"] * 0.2
add("Recipe: sugar from 10% to 8% of flour", "3", sugar_cut * EF["3.1b"] / 1000, 0, 1, -sugar_cut * 1300 + 2e6,
    "₦2m a year for product testing; customer acceptance risk")

# 7. Delivery route planning (10% van fuel)
v = inv.loc["1.2", "activity"] * 0.10
add("Delivery route planning", "1", v * (EF["1.2"] + ef_wtt_d) / 1000, 0, 1, -v * DIESEL + 0.5e6, "Route software")

# 8. Refrigerant leak checks (halve leakage)
add("Refrigerant leak checks", "1", (inv.loc["1.4", "tCO2e"] + inv.loc["1.5", "tCO2e"]) / 2, 0, 1, 0.3e6,
    "Quarterly checks by a certified technician")

# 9. Electric tricycles charged from the grid
pet = inv.loc["1.3", "activity"]
kwh = 6 * 70 * 312 * 0.05               # 0.05 kWh/km (judgement)
t = pet * (EF["1.3"] + EF["3.3b"]) / 1000 - kwh * (EF["2.1"] + EF["3.3c"] + EF["3.3d"]) / 1000
add("Electric tricycles (6)", "1,2", t, 6 * 5e6, 6, kwh * GRID_TARIFF - pet * PETROL, "₦5m each (judgement)")

df = pd.DataFrame(opts).sort_values("ngn_per_tCO2e").reset_index(drop=True)
df.to_csv(OUT / "abatement_options.csv", index=False)

# ---- Target: Scope 1 and 2, 4.2% a year linear from 2025 (1.5°C absolute contraction rate) ----
base12 = inv[inv.scope.isin(["Scope 1", "Scope 2"])].tCO2e.sum()
target = base12 * (1 - 0.042 * 5)
s12_opts = df[df.scope.str.contains("1|2")]
# Scope 1+2 share of each option's saving (WTT and other Scope 3 parts excluded)
s12_saving = {
    "Oven efficiency (scheduling, burner tuning)": 0.10 * oven_l * ef_stat / 1000,
    "Oven fuel switch: diesel to LPG": (oven_l2 * ef_stat - mj * lpg_ef_mj) / 1000,
    "Solar + battery to replace the generator": gen_l * ef_stat / 1000,
    "Cut unsold bread from 3% to 2%": inv.loc["1.1", "tCO2e"] * cut,
    "Delivery route planning": v * EF["1.2"] / 1000,
    "Refrigerant leak checks": (inv.loc["1.4", "tCO2e"] + inv.loc["1.5", "tCO2e"]) / 2,
    "Electric tricycles (6)": inv.loc["1.3", "tCO2e"] - kwh * EF["2.1"] / 1000,
}
tot12 = sum(s12_saving.values())
pd.Series({"base_2025_scope12_t": base12, "target_2030_scope12_t": target, "required_cut_t": base12 - target,
           "options_scope12_cut_t": tot12, "options_scope12_cut_%": tot12 / base12 * 100,
           "total_all_scopes_t": inv.tCO2e.sum(), "options_all_scopes_cut_t": df.tCO2e_avoided.sum()}
          ).to_csv(OUT / "target.csv", header=["value"])

# ---- MACC chart ----
SHORT = {"Thinner bread bags (6 g to 5 g)": "Thinner bags", "Cut unsold bread from 3% to 2%": "Less unsold bread",
         "Oven efficiency (scheduling, burner tuning)": "Oven efficiency", "Recipe: sugar from 10% to 8% of flour": "Less sugar",
         "Oven fuel switch: diesel to LPG": "Ovens to LPG", "Solar + battery to replace the generator": "Solar for generator",
         "Delivery route planning": "Route planning", "Refrigerant leak checks": "Leak checks",
         "Electric tricycles (6)": "E-tricycles"}
fig, ax = plt.subplots(figsize=(11, 5.5), dpi=150)
x = 0
top = df.ngn_per_tCO2e.max() / 1000
for _, r in df.iterrows():
    y = r.ngn_per_tCO2e / 1000
    c = "#0D9488" if y < 0 else "#F59E0B"
    ax.bar(x, y, width=r.tCO2e_avoided, align="edge", color=c, edgecolor="white", linewidth=1.5)
    ly = 25 if y < 0 else y + 25
    ax.text(x + r.tCO2e_avoided / 2, ly, f"{SHORT[r.option]} ({r.tCO2e_avoided:.0f} t)", rotation=90,
            ha="center", va="bottom", fontsize=8, color="#0F172A")
    x += r.tCO2e_avoided
ax.axhline(0, color="#475569", linewidth=1)
ax.set_ylim(df.ngn_per_tCO2e.min() / 1000 * 1.1, top + 420)
ax.set_xlabel("tCO2e avoided per year (cumulative)")
ax.set_ylabel("₦ thousand per tCO2e (negative = saves money)")
ax.set_title("Kòkò Bakery (fictional): marginal abatement cost curve, 2025 prices", loc="left", fontsize=11)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#E2E8F0")
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "macc.png")

pd.set_option("display.width", 220)
print(df[["option", "scope", "tCO2e_avoided", "capex_ngn_m", "annual_cost_ngn_m", "ngn_per_tCO2e"]].round(1).to_string())
print(pd.read_csv(OUT / "target.csv").round(1).to_string())
print("diesel avg", round(DIESEL, 1), "petrol avg", round(PETROL, 1))
