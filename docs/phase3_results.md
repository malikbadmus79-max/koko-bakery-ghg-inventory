# Phase 3 results: GHG inventory 2025

> Kòkò Bakery Ltd is **fictional** and its activity data are **synthetic**. Methods and factors
> are real. No verification or assurance is claimed.

Calculated by `src/calculate.py`; all lines are in `outputs/inventory_lines.csv`.

## 1. Totals (central values)

| Scope | tCO2e | Share |
|---|---|---|
| Scope 1 (direct) | 431.9 | 23.6% |
| Scope 2 (grid electricity, location-based, direct combustion; amendment A2) | 70.8 | 3.9% |
| Scope 2 (market-based) | 70.8 | No contractual instruments, so equal to location-based |
| Scope 3 (value chain) | 1,325.3 | 72.5% |
| **Total** | **1,828.1** | 100% |

## 2. Main sources (80% of the total)

| Line | Source | tCO2e | Share |
|---|---|---|---|
| 3.1a | Wheat flour | 625.1 | 34.2% |
| 1.1 | Diesel for ovens and generator | 387.0 | 21.2% |
| 3.1b | Sugar | 252.8 | 13.8% |
| 3.1c | Margarine | 163.1 | 8.9% |
| 3.3a | Well-to-tank, diesel (provisional factor) | 97.3 | 5.3% |
| 2.1 | Grid electricity (direct combustion) | 70.8 | 3.9% |

These six lines make up 87% of emissions. Purchased ingredients alone (category 1) are 62.9%.

**Ovens, not the generator, drive Scope 1.** The cleaned receipts record generator and oven
diesel together. Using the load model in `docs/assumptions.md` (generator hours × 12.5 L/h),
the generator used about **17,300 L (12%)** and the ovens about **126,400 L (88%)**, roughly
47 and 340 tCO2e. This is an engineering estimate, not metered data, and it matters for
Phase 4: replacing the generator with solar addresses only about an eighth of the diesel.

## 3. Intensity

| Measure | Value |
|---|---|
| Loaves produced | 1,880,973 |
| Per loaf, all scopes | **0.97 kg CO2e** |
| Per kg of bread, all scopes | **1.62 kg CO2e** |
| Per loaf, Scopes 1 and 2 only | 0.27 kg CO2e |
| Per ₦ million of revenue (₦1,787m at ₦950 a loaf) | 1.02 tCO2e |

**Benchmark:** Agribalyse 3.2 gives 1.55 kg CO2e per kg of sliced white bread in France, from
farm to consumer. Kòkò's 1.62 is close. The two differ in two ways that roughly offset. Kòkò bakes
with diesel and uses cane sugar and more sugar and fat. The French figure includes retail and
consumer stages that are outside this inventory.

## 4. Completeness check (plan, section 7)

| Excluded category | Screening estimate | Share | Decision |
|---|---|---|---|
| Cat. 9 Downstream transport (distributors' onward delivery, 20 km at 0.364 kg/t-km) | about 8 t | 0.4% | Below 1%: stays excluded |
| Cat. 2 Capital goods | No purchases in 2025 (firm profile) | 0% | Excluded |

## 5. Data quality

Each line is scored 1 (best) to 5 (worst) on reliability, completeness, time, geography and
technology (`outputs/inventory_lines.csv`). Scope 1 and 2 lines average 1.4–2.0 (metered or
receipted data with IPCC factors). Category 1 averages 2.2, held back by **geography**: the
ingredient factors are French or global, not Nigerian. Within category 1 the weakest line is fresh
yeast (2.6), which uses a proxy factor. The weakest lines overall are supplier transport and
tricycle commuting (3.0), which rest on assumed distances and occupancy.

## 6. Uncertainty (Monte Carlo, 10,000 runs, seed 2025)

| Item | Central | 95% interval | Median of runs |
|---|---|---|---|
| **Total** | **1,828** | **1,741–2,434** | 2,031 |
| Scope 1 | 432 | 417–444 | 431 |
| Scope 2 | 71 | 63–88 | 74 |
| Scope 3 | 1,325 | 1,235–1,928 | 1,526 |

The ranges are skewed upwards. For flour, margarine, waste and transport, the plausible
alternatives (global flour, palm oil, unmanaged dumpsites, older trucks) are higher than the
central factors. The true total is therefore more likely to be above the central 1,828 t than
below it. Scope 1 is the most certain part of the inventory (±4%).

## 7. Grid factor (amendment A2)

| Basis | kg CO2e/kWh | Where it is reported | t |
|---|---|---|---|
| Direct combustion estimate: gas share 63.5% × 56.1 kg CO2/GJ ÷ 35% fleet efficiency | 0.366 | Scope 2 (line 2.1) | 70.8 |
| Upstream gas supply (Ember lifecycle 0.425 minus direct) | 0.058 | Scope 3 cat. 3 (line 3.3d) | 11.3 |

The GHG Protocol places upstream emissions of purchased electricity in Scope 3 category 3.
The plan first used Ember's lifecycle factor for Scope 2; after results, Scope 2 was switched to
the direct estimate and the upstream part moved to Scope 3 (amendment A2). The total is unchanged.
The direct value depends on an assumed fleet efficiency (30–45%), so its uncertainty range is wider.

## 8. Calculation check (plan, section 6)

The Excel workbook (`outputs/koko_bakery_ghg_inventory_2025.xlsx`) rebuilds every factor
from its components with live formulas. Recalculated in LibreOffice, it matches the Python
results on every line to within 0.00000000001%, well inside the 0.1% rule.

## 9. Open items

1. **Well-to-tank factors (line 3.3a/b) are provisional.** They use per-MJ values (diesel 17.5,
   petrol 18.3 g CO2e/MJ) read only from a summary of the UK methodology paper. They are to be
   replaced with the UK 2025 full-set values when that file is available.
2. Distribution losses: NERC publishes only technical and commercial losses combined (17.97%
   in 2025 Q4), so only transmission loss (7.23%) is used, with an upper range in the uncertainty run.
