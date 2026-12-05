# Emission factor register (Phase 1 draft)

Every factor used in the inventory, with its source, year, geography and fit for Nigeria.
**Status:** *Confirmed* = value read from the source; *Pending* = source identified, value not
yet read (needs a manual download).

## 1. Fuel combustion (Scope 1)

Source: 2006 IPCC Guidelines for National Greenhouse Gas Inventories, Vol. 2 (Energy). Values
as read from the IPCC PDFs in `nigeria-emission-factors/docs/sources/`. Net calorific value basis.

| ID | Item | Value (range) | Unit | Table | Status |
|---|---|---|---|---|---|
| F1 | Diesel CO2 | 74,100 (72,600–74,800) | kg/TJ | Ch. 1 Table 1.4 | Confirmed |
| F2 | Diesel NCV | 43.0 (41.4–43.3) | TJ/Gg | Ch. 1 Table 1.2 | Confirmed |
| F3 | Petrol CO2 | 69,300 (67,500–73,000) | kg/TJ | Ch. 1 Table 1.4 | Confirmed |
| F4 | Petrol NCV | 44.3 (42.5–44.8) | TJ/Gg | Ch. 1 Table 1.2 | Confirmed |
| F5 | Stationary diesel (generator, ovens) CH4 / N2O | 10 / 0.6 | kg/TJ | Ch. 2 Table 2.4 (commercial/institutional) | Confirmed |
| F6 | Road diesel (vans) CH4 / N2O | 3.9 / 3.9 | kg/TJ | Ch. 3 Table 3.2.2 | Confirmed |
| F7 | Road petrol, uncontrolled (tricycles) CH4 / N2O | 33 / 3.2 | kg/TJ | Ch. 3 Table 3.2.2 | Confirmed |
| F8 | Diesel density | 0.840 (0.820–0.850) | kg/L | EN 590 range; Cummins fuel-data basis 0.85 | Confirmed (C) |
| F9 | Petrol density | 0.745 (0.720–0.775) | kg/L | EN 228 range; Nigerian specification not checked | Confirmed (C) |

**Worked check (central diesel):** 0.840 kg/L × 43.0 MJ/kg = 36.12 MJ/L, and
36.12 MJ/L × 74.1 g CO2/MJ = **2.68 kg CO2 per litre**.

## 2. Global warming potentials

Source: GHG Protocol, *IPCC Global Warming Potential Values*, v2.0 (7 August 2024), AR6 100-year values
([PDF](https://ghgprotocol.org/sites/default/files/2024-08/Global-Warming-Potential-Values%20%28August%202024%29.pdf)).

| ID | Gas | AR6 GWP-100 | Status |
|---|---|---|---|
| G1 | CO2 | 1 | Confirmed |
| G2 | CH4, non-fossil (used for combustion, as the document instructs) | 27.0 | Confirmed |
| G3 | CH4, fossil (fugitive fossil sources; none expected here) | 29.8 | Confirmed |
| G4 | N2O | 273 | Confirmed |
| G5 | HFC-32 | 771 | Confirmed |
| G6 | HFC-125 | 3,740 | Confirmed |
| G7 | HFC-134a | 1,530 | Confirmed |
| G8 | HFC-143a | 5,810 | Confirmed |

**Refrigerant blends,** calculated from the component GWPs and the blend compositions
(ASHRAE Standard 34 designations, as listed by the UNEP Ozone Secretariat; composition to confirm):

| ID | Blend | Composition (by mass) | AR6 GWP-100 | Status |
|---|---|---|---|---|
| G9 | R-410A | 50% HFC-32, 50% HFC-125 | 0.5 × 771 + 0.5 × 3,740 = **2,255.5** | Composition pending confirmation |
| G10 | R-404A | 44% HFC-125, 52% HFC-143a, 4% HFC-134a | 1,645.6 + 3,021.2 + 61.2 = **4,728.0** | Composition pending confirmation |

## 3. Grid electricity (Scope 2)

Source: Ember, Yearly Electricity Data (global release, CC BY 4.0), file
`release_generation_yearly_global.csv`, downloaded 5 December 2026.

| ID | Item | Value | Notes | Status |
|---|---|---|---|---|
| E1 | Nigeria grid intensity, 2025 | **424.749 g CO2e/kWh** (lifecycle) | Total generation 45.561 TWh; gas 63.5%, hydro 29.4%, solar 7.0%. Lifecycle basis (includes upstream gas supply), not direct combustion. 2024: 475.7; 2023: 499.3 | Confirmed |
| E2 | Direct-combustion grid factor (**used for Scope 2**, amendment A2) | **0.366 kg CO2e/kWh** | 63.48% gas share × 56.1 kg CO2/GJ × 3.6 ÷ 35% fleet efficiency (judgement, 30–45%) | Calculated |
| E3 | Transmission loss factor, 2025 | **7.23%** (7.19% Q3, 7.27% Q4) | NERC 2025 Q4 quarterly report; for Scope 3 category 3 | Confirmed |

Amendment A2: Scope 2 uses E2; the difference E1 − E2 (0.058 kg/kWh) is reported in Scope 3 category 3.

## 4. Cross-check of fuel factors

UK Government GHG conversion factors 2025 (condensed set, OGL v3.0), Fuels sheet:
diesel (100% mineral) **2.66155 kg CO2e/L** (2.62818 CO2), density 830.6 kg/m³, NCV 43.03 GJ/t;
petrol (100% mineral) **2.33984 kg CO2e/L**, density 741.8 kg/m³.

The IPCC-based calculation (F1, F2, F8) gives 2.68 kg CO2/L at 0.840 kg/L, and 2.65 kg CO2/L at
the UK density. The two sources agree to within about 1%. Nigerian diesel and petrol contain no
biofuel, so the "100% mineral" rows are the right comparison.

## 5. Value chain (Scope 3)

| ID | Item | Value | Source | Fit to Nigeria | Status |
|---|---|---|---|---|---|
| S1 | Wheat flour | **0.791 kg CO2e/kg** (range 0.79–1.57) | Agribalyse 3.2, "Farine de blé tendre ou froment T55 (pour pains)", DQR 2.87. High end: Poore & Nemecek, wheat & rye 1.57 | French wheat and retail; Nigerian flour is milled from imported wheat, so shipping is missing. Wide range | Confirmed |
| S2 | Sugar | **0.746 kg CO2e/kg** (range 0.75–3.2) | Agribalyse 3.2, "Sucre blanc" (beet, France). High end: Poore & Nemecek cane sugar 3.2 | Nigerian sugar is refined from imported cane, so the cane value is a fairer central. **Central set to 3.2 (cane)**, Agribalyse as low | Confirmed |
| S3 | Margarine | **2.58 kg CO2e/kg** (range 2.0–6.65) | Agribalyse 3.2, solid vegetable fat (margarine type), DQR 2.00. High end: refined palm oil 6.65 | Nigerian bakery margarine is palm-based, so the risk is upward | Confirmed |
| S4 | Fresh baker's yeast | No value in Agribalyse (only chemical raising agent, 2.11) | – | – | **Gap**: proxy 2.11 with wide range (0.5–3.0), graded J |
| S5 | Salt | **0.632 kg CO2e/kg** | Agribalyse 3.2, white salt | Minor | Confirmed |
| S6 | LDPE bread bags | **2,965.08 kg CO2e/t** (primary production, incl. forming) | UK 2025, Material use | Generic polymer | Confirmed |
| S7 | Truck freight | **0.10163 kg CO2e/tonne-km** (all HGVs, average laden); rigid 7.5–17 t: 0.36362 | UK 2025, Freighting goods | Nigerian trucks are older and often overloaded; the rigid value is used as central for small Lagos deliveries | Confirmed |
| S8 | Well-to-tank, diesel and petrol | Not in the condensed set | UK 2025 **full set** | – | **Pending**: full-set download needed |
| S9 | Waste to landfill | Food and drink **700.31 kg CO2e/t**; LDPE **8.98 kg CO2e/t**; commercial and industrial **520.53 kg CO2e/t** | UK 2025, Waste disposal | Lagos dumpsites are unmanaged (more methane) | Confirmed |
| S10 | Commuting | Local bus **0.10385 kg CO2e/passenger-km**; small motorbike **0.08319 kg CO2e/km**; taxi **0.14861 kg CO2e/passenger-km**; average car **0.17304 kg CO2e/km** | UK 2025, Business travel – land | Danfo buses are older but more crowded; tricycles have no UK factor (small motorbike used as proxy) | Confirmed |
| S11 | Domestic flight | **0.13552 kg CO2e/passenger-km** without radiative forcing; 0.22928 with | UK 2025, Business travel – air | Reported without radiative forcing; with-RF shown as a memo item | Confirmed |

**Refrigerant blend check:** the UK set lists R-410A = 1,924 and R-404A = 3,943 on AR5 values.
Recomputing from AR5 component values with the stated blend compositions gives 1,923.5 and
3,942.8, which confirms the compositions in G9 and G10. The inventory uses the AR6 values (2,255.5 and 4,728.0).

**Benchmark for the final result:** Agribalyse 3.2 gives "Pain de mie, courant" (sliced white
bread) **1.55 kg CO2e/kg** from farm to consumer in France. Kòkò Bakery's per-kg result will be
compared with it, with reasons for any large difference.

## 6. Still open

1. **Well-to-tank fuel factors (S8):** download the UK 2025 *full set* (Excel, 1.71 MB) from the
   same gov.uk page into Downloads.
2. **Grid sensitivity (E2) and transmission loss (E3):** calculated in Phase 3 from NERC reports
   already in `nigeria-emission-factors`.
3. **Fresh yeast (S4):** no source found; the proxy is used with a wide range.
