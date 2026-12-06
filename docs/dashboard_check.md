# Dashboard KPI check

Run 2026-12-06 by `python powerbi/apply_model.py --check-only` against the open `powerbi/KokoBakeryGHG.pbip` model (Power BI Modeling MCP).

Each number shown on the five pages is evaluated as a DAX measure in the model and compared with an independent pandas recomputation from the source file (`outputs/summary.csv` = `kpi_reference.csv`, `outputs/target.csv`, `outputs/uncertainty.csv` = `fact_uncertainty.csv`, and `data/powerbi/` for chart values) and with the text on the approved mockup (`figures/mockups/`, design v3). OK = all three agree.

| Page | Item | Dashboard (DAX) | Recomputed (pandas) | Mockup | Source | Result |
|---|---|---|---|---|---|---|
| 0 | Total emissions | 1,828 | 1,828 | 1,828 | summary.csv | OK |
| 0 | 95% range | 95% range 1,741–2,434 t | 95% range 1,741–2,434 t | 95% range 1,741–2,434 t | uncertainty.csv | OK |
| 0 | Per loaf | 0.97 kg | 0.97 kg | 0.97 kg | summary.csv | OK |
| 0 | Per kg of bread | 1.62 kg | 1.62 kg | 1.62 kg | summary.csv | OK |
| 0 | Scope 1 | 432 t | 432 t | 432 t | summary.csv | OK |
| 0 | Scope 2 | 71 t | 71 t | 71 t | summary.csv | OK |
| 0 | Scope 3 | 1,325 t | 1,325 t | 1,325 t | summary.csv | OK |
| 0 | Scope 1 share | 24% | 24% | 24% | summary.csv | OK |
| 0 | Scope 2 share | 4% | 4% | 4% | summary.csv | OK |
| 0 | Scope 3 share | 72% | 72% | 72% | summary.csv | OK |
| 0 | Insight: ingredients share | 63% | 63% | 63% | fact_emissions_monthly + dim_line | OK |
| 0 | Insight: flour and own fuel/power | 34%; the bakery's own fuel and power are 28%. | 34%; the bakery's own fuel and power are 28%. | 34%; the bakery's own fuel and power are 28%. | fact_emissions_monthly + dim_line; summary.csv | OK |
| 0 | 2030 target cut | −21% | −21% | −21% | target.csv | OK |
| 0 | Base to target | 503 t → 397 t | 503 t → 397 t | 503 t → 397 t | target.csv | OK |
| 0 | Possible with options | −29% | −29% | −29% | target.csv | OK |
| 0 | Needed cut | needed 106 t ▲ | needed 106 t ▲ | needed 106 t ▲ | target.csv | OK |
| 0 | Options cut | options 145 t | options 145 t | options 145 t | target.csv | OK |
| 0 | Benchmark, Kòkò | 1.62 | 1.62 | 1.62 | summary.csv | OK |
| 0 | Monthly total, highest | 159 | 159 | 159 | fact_emissions_monthly + dim_line | OK |
| 0 | Monthly total, lowest | 138 | 138 | 138 | fact_emissions_monthly + dim_line | OK |
| 1 | Scopes 1 + 2 | 503 t | 503 t | 503 t | summary.csv | OK |
| 1 | Scopes 1 + 2 sub | tCO2e · 28% of the total | tCO2e · 28% of the total | tCO2e · 28% of the total | summary.csv | OK |
| 1 | Stationary diesel | 143.7k L | 143.7k L | 143.7k L | dim_line.csv | OK |
| 1 | Grid electricity | 193 MWh | 193 MWh | 193 MWh | dim_line.csv | OK |
| 1 | Grid factor | 0.366 kg CO2e/kWh (direct) | 0.366 kg CO2e/kWh (direct) | 0.366 kg CO2e/kWh (direct) | dim_line.csv | OK |
| 1 | Per loaf, Scopes 1+2 | 0.27 kg | 0.27 kg | 0.27 kg | summary.csv | OK |
| 1 | Diesel: ovens | Ovens 340 t (88%) | Ovens 340 t (88%) | Ovens 340 t (88%) | dim_line.csv; load model 17,287.5 L (phase3_results.md) | OK |
| 1 | Diesel: generator | Generator 47 t (12%) | Generator 47 t (12%) | Generator 47 t (12%) | dim_line.csv; load model 17,287.5 L (phase3_results.md) | OK |
| 1 | Per loaf by month, highest | 0.298 | 0.298 | 0.298 | fact_emissions_monthly + dim_line | OK |
| 1 | Per loaf by month, lowest | 0.255 | 0.255 | 0.255 | fact_emissions_monthly + dim_line | OK |
| 2 | Scope 3 | 1,325 t | 1,325 t | 1,325 t | summary.csv | OK |
| 2 | Scope 3 sub | 72% of the total | 72% of the total | 72% of the total | summary.csv | OK |
| 2 | Purchased goods | 1,150 t | 1,150 t | 1,150 t | fact_emissions_monthly + dim_line | OK |
| 2 | Purchased goods sub | 87% of Scope 3 | 87% of Scope 3 | 87% of Scope 3 | fact_emissions_monthly + dim_line; summary.csv | OK |
| 2 | Flour per loaf | 0.33 kg | 0.33 kg | 0.33 kg | fact_emissions_monthly + dim_line | OK |
| 2 | Categories screened | 15 of 15 | 15 of 15 | 15 of 15 | inventory_plan.md | OK |
| 2 | Categories sub | 7 included · 2 excluded below 1% or zero | 7 included · 2 excluded below 1% or zero | 7 included · 2 excluded below 1% or zero | fact_emissions_monthly + dim_line | OK |
| 3 | Total in text | 1,828 t | 1,828 t | 1,828 t | summary.csv | OK |
| 3 | 95% range, Scope 1 | 417–444 t | 417–444 t | 417–444 t | uncertainty.csv | OK |
| 3 | 95% range, Scope 2 | 63–88 t | 63–88 t | 63–88 t | uncertainty.csv | OK |
| 3 | 95% range, Scope 3 | 1,235–1,928 t | 1,235–1,928 t | 1,235–1,928 t | uncertainty.csv | OK |
| 3 | 95% range, Total | 1,741–2,434 t | 1,741–2,434 t | 1,741–2,434 t | uncertainty.csv | OK |
| 3 | Mean data quality, Scope 1 | 1.6 | 1.6 | 1.6 | dim_line.csv | OK |
| 3 | Mean data quality, Scope 2 | 2.0 | 2.0 | 2.0 | dim_line.csv | OK |
| 3 | Mean data quality, Scope 3 | 2.4 | 2.4 | 2.4 | dim_line.csv | OK |
| 4 | Emissions avoided | 284 t | 284 t | 284 t | fact_abatement.csv; target.csv | OK |
| 4 | Avoided sub | a year · 16% of the total | a year · 16% of the total | a year · 16% of the total | target.csv; summary.csv | OK |
| 4 | Net saving | ₦101m | ₦101m | ₦101m | fact_abatement.csv | OK |
| 4 | Upfront cost | ≈ ₦95m | ≈ ₦95m | ≈ ₦95m | capex column of fact_abatement (₦42m) + solar ₦10.5m/yr ÷ CRF(15%, 10 yr) 0.1993 = ₦52.7m (phase4_reduction.md, section 2) | OK |
| 4 | Options that save money | 7 of 9 | 7 of 9 | 7 of 9 | fact_abatement.csv | OK |
| 4 | Pathway start | 2025: 503 t | 2025: 503 t | 2025: 503 t | target.csv | OK |
| 4 | Pathway target | Target 397 t | Target 397 t | Target 397 t | target.csv | OK |
| 4 | Pathway with options | With options 358 t | With options 358 t | With options 358 t | target.csv | OK |
| 4 | Headroom | Headroom 39 t | Headroom 39 t | Headroom 39 t | target.csv | OK |
| 4 | Lever: ovens | 129 t | 129 t | 129 t | fact_abatement.csv | OK |
| 4 | Lever: solar | 57 t | 57 t | 58 t | fact_abatement.csv | OK vs data; mockup differs (note 1) |
| 4 | Lever: flour | 625 t | 625 t | 625 t | fact_emissions_monthly + dim_line | OK |
| 4 | Generator share of diesel | 12% | 12% | 12% | phase3_results.md | OK |
| 4 | Flour share | 34% | 34% | 34% | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Wheat flour | 625 (34%) | 625 (34%) | 625 (34%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Diesel, ovens and generator | 387 (21%) | 387 (21%) | 387 (21%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Sugar | 253 (14%) | 253 (14%) | 253 (14%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Margarine | 163 (9%) | 163 (9%) | 163 (9%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Fuel and grid upstream | 118 (6%) | 118 (6%) | 118 (6%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Grid electricity | 71 (4%) | 71 (4%) | 71 (4%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Yeast | 67 (4%) | 67 (4%) | 67 (4%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Vehicle fuel | 38 (2%) | 38 (2%) | 38 (2%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Bread bags | 34 (2%) | 34 (2%) | 34 (2%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Bread waste | 24 (1%) | 24 (1%) | 24 (1%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Commuting and travel | 21 (1%) | 21 (1%) | 21 (1%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Supplier transport | 13 (1%) | 13 (1%) | 13 (1%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Salt | 9 (<1%) | 9 (<1%) | 9 (<1%) | fact_emissions_monthly + dim_line | OK |
| 0 | Bar: Refrigerant leaks | 7 (<1%) | 7 (<1%) | 7 (<1%) | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Cat. 1 Purchased goods | 1,150 | 1,150 | 1,150 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Cat. 3 Fuel and energy | 118 | 118 | 118 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Cat. 5 Waste | 24 | 24 | 24 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Cat. 7 Commuting | 20 | 20 | 20 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Cat. 4 Upstream transport | 13 | 13 | 13 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Cat. 6 Business travel | 0.9 | 0.9 | 0.9 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Cat. 12 End of life | 0.1 | 0.1 | 0.1 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Wheat flour | 625 | 625 | 625 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Sugar | 253 | 253 | 253 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Margarine | 163 | 163 | 163 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Fresh yeast (proxy factor) | 67 | 67 | 67 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: LDPE bread bags | 33 | 33 | 33 | fact_emissions_monthly + dim_line | OK |
| 2 | Bar: Salt | 8.7 | 8.7 | 8.7 | fact_emissions_monthly + dim_line | OK |
| 4 | Bar: Thinner bread bags | -1,009k | 6 | -1,009k | 6 | -1,009k | 6 | fact_abatement.csv | OK |
| 4 | Bar: Less unsold bread | -702k | 25 | -702k | 25 | -702k | 25 | fact_abatement.csv | OK |
| 4 | Bar: Oven efficiency | -395k | 42 | -395k | 42 | -395k | 42 | fact_abatement.csv | OK |
| 4 | Bar: Less sugar in recipe | -367k | 51 | -367k | 51 | -367k | 51 | fact_abatement.csv | OK |
| 4 | Bar: Ovens: diesel to LPG | -345k | 87 | -345k | 87 | -345k | 87 | fact_abatement.csv | OK |
| 4 | Bar: Solar for generator | -288k | 57 | -288k | 57 | -288k | 57 | fact_abatement.csv | OK |
| 4 | Bar: Route planning | -279k | 3 | -279k | 3 | -279k | 3 | fact_abatement.csv | OK |
| 4 | Bar: Refrigerant leak checks | +86k | 3 | +86k | 3 | +86k | 3 | fact_abatement.csv | OK |
| 4 | Bar: Electric tricycles | +395k | 10 | +395k | 10 | +395k | 10 | fact_abatement.csv | OK |

**94 of 95 checks OK; 1 agree with the data but not with a mockup literal (note 1); 0 mismatches.**

Note 1 (Lever: solar): the mockup tile shows "58 t", a literal typed into `src/mockups.py` (Biggest lever card) and `docs/phase4_reduction.md` (finding 2). The data (`fact_abatement.csv`, solar option) is 57.47 t, which rounds to 57 t; the same mockup's own bar label for this option says 57. The dashboard shows the data value, 57 t.

Chart labels: Page 4 bar labels show ₦ thousand per tCO2e (rounded) and the tCO2e avoided in the right-hand column. Page 2 bar labels use one decimal below 10 t. Shares below 0.5% show as <1%.
