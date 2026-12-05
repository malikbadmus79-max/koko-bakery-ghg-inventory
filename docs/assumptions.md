# Assumptions: Kòkò Bakery Ltd (fictional), 2025

**Phase 1 draft.** These are the inputs from which the synthetic 2025 records will be generated
(Phase 2). Each has a source and a quality grade:

- **A**: official, regulatory or peer-reviewed source
- **B**: industry or institutional source
- **C**: secondary or uncited source (press, trade blog)
- **J**: judgement, stated as such

Low and high values feed the uncertainty analysis (plan, section 7).

## 1. Production

| Input | Low | Central | High | Source | Grade |
|---|---|---|---|---|---|
| Loaves per day | 5,500 | 6,000 | 6,500 | Firm profile (fictional design) | J |
| Production days per year | – | 312 (6 days × 52 weeks) | – | Firm profile | J |
| Loaf weight (main line) | – | 600 g | – | Firm profile | J |
| Flour per 600 g loaf | 0.38 kg | 0.42 kg | 0.50 kg | 100–130 loaves per 50 kg bag ([9japolytv](https://9japolytv.com/bread-production-business-in-nigeria-cost-of-raw-materials-and-production-margins/), uncited); central gives about 119 loaves per bag | C |
| Sugar, % of flour | 7% | 10% | 12% | 7–12% for Nigerian sugar bread ([World Grain](https://world-grain.com/articles/11654-sugar-bread-a-nigerian-favorite)) | B |
| Margarine, % of flour | 4% | 8% | 10% | Nigerian bread is "enriched with butter or margarine" ([Sustain](https://www.sustainweb.org/realbread/articles/may26-agege-a-go-go/)); no % found | J |
| Fresh yeast, % of flour | 3% | 4% | 6% | 3–6% ([World Grain](https://world-grain.com/articles/11654-sugar-bread-a-nigerian-favorite)) | B |
| Salt, % of flour | 1.5% | 1.75% | 2% | 1.5–2% ([World Grain](https://world-grain.com/articles/11654-sugar-bread-a-nigerian-favorite)) | B |
| Plastic bread bag (LDPE) per loaf | 5 g | 6 g | 8 g | No source found | J |
| Unsold and rejected bread | 2% | 3% | 5% | No source found | J |
| Wholesale price per loaf (2025) | ₦850 | ₦950 | ₦1,050 | ₦950 wholesale in a worked example ([9japolytv](https://9japolytv.com/bread-production-business-in-nigeria-cost-of-raw-materials-and-production-margins/)) | C |

Derived (central): 1.872 million loaves a year; about 786 t flour, 79 t sugar, 63 t margarine,
31 t yeast, 14 t salt and 11 t of bread bags. Revenue about ₦1.78 billion.

## 2. Baking (oven diesel)

| Input | Low | Central | High | Source | Grade |
|---|---|---|---|---|---|
| Baking energy, MJ per kg of bread | 3.7 | 4.0 | 7.0 | 3.7–7 MJ/kg (JRC Best Environmental Management Practice, citing Purlis 2012) ([JRC](https://greenbestpractice.jrc.ec.europa.eu/print/pdf/node/270)) | A |
| Oven type | – | Diesel-fired rack ovens | – | JRC: rack ovens suit below 5,000–6,000 kg/day | B |

Central check: 3,600 kg of bread a day × 4.0 MJ/kg = 14.4 GJ/day, about 400 L of diesel a day
(at 36.1 MJ/L). That is about ₦96 of oven fuel per loaf at ₦1,430/L. A trade source puts all
energy at ₦40–80 per loaf ([9japolytv](https://9japolytv.com/bread-production-business-in-nigeria-cost-of-raw-materials-and-production-margins/)),
so the central value may be high. The low end of the JRC range is kept as central, and this
check is reported.

## 3. Electricity and generator

| Input | Low | Central | High | Source | Grade |
|---|---|---|---|---|---|
| Production hours per day | – | 20 | – | Night and early-morning baking | J |
| Average electrical load while producing | 30 kW | 40 kW | 50 kW | Mixers, proofers, slicers, lighting, AC, cold room | J |
| Grid supply hours during production | 12 | 16 | 18 | Lagos supply varies by feeder band; no bakery-specific source | J |
| Generator | – | 100 kVA (80 kW prime), diesel | – | Firm profile | J |
| Generator fuel at 50% load | 11 L/h | 12.5 L/h | 14 L/h | Interpolated between Cummins 4BTAA3.3 (≈61 kVA: 8 L/h at 50%) and 6CTAA8.3 (≈200 kVA: 23 L/h at 50%) engine sheets (from `nigeria-emission-factors` Phase 0) | B (derived) |
| Generator tank stock change | – | Recorded quarterly | – | Plan, section 4 | J |
| Grid tariff | – | NERC Band B tariff (2025) | – | To be confirmed from the NERC 2025 tariff order | Pending |

## 4. Vehicles

| Input | Low | Central | High | Source | Grade |
|---|---|---|---|---|---|
| Diesel vans: number, km/day | – | 3 vans, 110 km/day each | – | Firm profile | J |
| Van fuel economy | 8 km/L | 10 km/L | 12 km/L | No source found | J |
| Petrol tricycles: number, km/day | – | 6 tricycles, 70 km/day each | – | Firm profile | J |
| Tricycle fuel economy | 25 km/L | 30 km/L | 35 km/L | No source found | J |

## 5. Fuel prices (Lagos, 2025)

NBS Lagos monthly prices, as used in Hidden Power Plant (`fact_generator_cost.csv`):

| Month | Diesel (AGO) ₦/L | Petrol (PMS) ₦/L |
|---|---|---|
| Jan | 1,324.4 | 1,122.2 |
| Feb | 1,222.2 | 975.6 |
| Mar | 1,386.3 | 975.0 |
| Apr | 1,489.7 | 1,064.6 |
| May | 1,458.3 | 1,077.1 |
| Jun | 1,558.3 | 1,100.3 |
| Jul | 1,658.3 | 1,100.3 |
| Aug | 1,515.6 | 983.0 |
| Sep | 1,168.1 | 958.4 |
| Oct | 1,435.2 | 1,014.0 |
| Nov | 1,435.2 | 1,021.1 |
| Dec | 1,425.2 | 1,030.8 |

Source: NBS Petrol and Diesel Price Watch (A). Prices only set naira amounts on the synthetic
receipts; emissions are calculated from litres.

## 6. Refrigerants

| Input | Low | Central | High | Source | Grade |
|---|---|---|---|---|---|
| Split AC units | – | 5 units, R-410A, 1.5 kg charge each | – | Firm profile | J |
| Cold room | – | 1 unit, R-404A, 5 kg charge | – | Firm profile | J |
| Annual leakage, AC | 1% | 5% | 10% | IPCC 2006 Vol. 3 Ch. 7 operating-emission ranges (to confirm table number) | A (pending) |
| Annual leakage, commercial refrigeration | 10% | 20% | 35% | Same source | A (pending) |

The synthetic service sheets record kilograms recharged; recharge is treated as leakage
(plan, section 4).

## 7. Scope 3 activity

| Input | Low | Central | High | Source | Grade |
|---|---|---|---|---|---|
| Flour mill to bakery distance | 25 km | 40 km | 60 km | Lagos mills (Apapa, Agbara) to Ikeja | J |
| Other suppliers' delivery distance | 10 km | 25 km | 40 km | Lagos distributors | J |
| Waste route | – | Licensed collector to landfill (Lagos dumpsites) | – | LAWMA practice; to be sourced | J |
| Staff commuting | – | 45 staff, 300 days; mode mix danfo bus, tricycle, motorcycle, walking | – | Synthetic survey | J |
| Average one-way commute | 6 km | 10 km | 15 km | No source found | J |
| Business travel | – | 4 return flights Lagos–Abuja; local taxi trips | – | Firm profile | J |

## 8. Open items for the end of Phase 1

1. **Emission factors pending manual download:** UK Government GHG conversion factors 2025
   and Agribalyse 3.2 cannot be read by the research tools. See `docs/factor_register.md`.
2. **Nigerian grid factor:** Ember 2025 yearly data (manual download) and NERC 2025 transmission losses.
3. **Refrigerant leakage ranges:** confirm the IPCC table number and values.
4. **Grid tariff:** NERC 2025 Band B rate for the synthetic bills.
