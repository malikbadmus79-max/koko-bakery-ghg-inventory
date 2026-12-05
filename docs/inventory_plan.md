# Inventory plan: GHG inventory of Kòkò Bakery Ltd (fictional), 2025

**Status: FROZEN on 5 December 2026** (see `plan_freeze.md`). Once frozen (`plan_freeze.md`, SHA-256), changes are logged in
`amendments.md` with a reason before the affected step is run.

Author: Malik Kolawole Badmus · Prepared: 5 December 2026

> Kòkò Bakery Ltd is fictional. Its activity data are synthetic, generated from documented
> real-world assumptions. The methods, emission factors and checks are real.

## 1. Purpose and questions

Demonstrate a complete corporate GHG inventory, prepared as a carbon accountant would.

1. What were Kòkò Bakery's Scope 1, 2 and 3 emissions in 2025, by source and month?
2. What are the main sources, and what are the emissions per loaf?
3. How reliable is each figure (data quality and uncertainty)?
4. Which reduction options cut the most emissions per naira, and what target is credible?

## 2. Standards followed

- GHG Protocol Corporate Accounting and Reporting Standard (revised edition)
- GHG Protocol Scope 2 Guidance (2015)
- GHG Protocol Corporate Value Chain (Scope 3) Standard
- Consistent with ISO 14064-1:2018 (no verification is claimed)
- Reporting layout follows the metrics part of IFRS S2 (paragraph 29(a))

## 3. Boundaries

- **Organisational boundary:** operational control; one site (bakery and sales office).
- **Reporting period and base year:** 1 January to 31 December 2025.
- **Gases:** CO2, CH4, N2O and HFCs. (PFCs, SF6 and NF3 are not expected; this is checked and stated.)
- **Global warming potentials:** IPCC AR6, 100-year values; fossil CH4 value used for fuel combustion.

## 4. Sources included

### Scope 1 (direct)

| Source | Activity data | Method |
|---|---|---|
| Generator diesel | Litres purchased, adjusted for tank stock change | Fuel-based |
| Oven diesel | Litres purchased | Fuel-based |
| Vans (diesel) and tricycles (petrol) | Litres purchased (fuel cards and receipts) | Fuel-based |
| Refrigerants (R-410A, R-404A) | Kilograms recharged during servicing | Screening method: recharge = leakage |

**Combustion factors:** IPCC 2006 Guidelines, Vol. 2 (CO2 per TJ; NCV), converted with stated
fuel densities. CH4 and N2O: stationary sources use the commercial/institutional factors
(Table 2.4); vehicles use road-transport factors (Table 3.2.2). The generator is treated as
stationary combustion (decision recorded in the factor register).

### Scope 2 (purchased electricity)

- **Location-based:** grid kWh from bills × a Nigerian grid emission factor.
- **Factor rule:** use a published national factor with a documented method. If only a
  lifecycle intensity is available (for example Ember), it is used as the central value and
  labelled as such, with a direct-combustion estimate reported as sensitivity.
- **Market-based:** no contractual instruments exist, so the market-based figure equals the
  location-based figure, stated explicitly as the Scope 2 Guidance requires.

### Scope 3 (value chain): screening of all 15 categories

| Category | Decision | Reason |
|---|---|---|
| 1 Purchased goods and services | **Include** | Flour, sugar, margarine, yeast, packaging; expected to be the largest source |
| 2 Capital goods | Exclude | No major purchases in 2025 (stated assumption) |
| 3 Fuel- and energy-related activities | **Include** | Well-to-tank of fuels; grid transmission and distribution losses |
| 4 Upstream transport | **Include** | Supplier deliveries by truck |
| 5 Waste | **Include** | Bread waste, sacks, plastic offcuts |
| 6 Business travel | **Include** | Small; flights and taxis from expense records |
| 7 Employee commuting | **Include** | Staff survey (synthetic) by mode and distance |
| 8 Upstream leased assets | Not applicable | None |
| 9 Downstream transport | Exclude, estimated as immaterial | Distributors' onward transport; a screening estimate is shown |
| 10 Processing of sold products | Not applicable | Bread is sold ready to eat |
| 11 Use of sold products | Not applicable | No energy used in use phase |
| 12 End-of-life of sold products | **Include** | Plastic bread bags discarded |
| 13–15 | Not applicable | No downstream leased assets, franchises or investments |

**Scope 3 methods:** activity-based where quantities exist (kg, tonne-km, km). Factors come
from documented public sources (UK Government GHG conversion factors, published LCA studies,
Our World in Data / Poore & Nemecek). Each factor's source, year, geography and fit to
Nigeria is graded in the factor register.

## 5. Data (synthetic, documented)

- **Generation:** a Python script (`random.seed(2025)`) creates 12 months of records: fuel
  receipts, electricity bills, purchase invoices, refrigerant service sheets, a commuting
  survey, waste notes and expense claims.
- **Assumptions:** every input (loaves per day, flour per loaf, generator hours, outage
  hours, oven fuel per batch, prices) is sourced in `docs/assumptions.md`. Prices use NBS
  2025 Lagos fuel prices; grid tariffs use NERC bands.
- **Deliberate data problems** (as in real records): one missing electricity bill, diesel
  receipts in mixed units (litres, 25-litre jerrycans, 200-litre drums), one duplicated
  invoice, one keying error. All are found and handled in the cleaning step and recorded in
  `docs/cleaning_log.md`.
- The generator script, its seed and its output are hashed (SHA-256) and logged before any
  emissions are calculated, so the data cannot be regenerated to change results.

## 6. Calculation

Emissions = activity data × emission factor × GWP, summed to tCO2e. Calculated in an Excel
workbook with visible formulas, and recalculated independently in Python. The two must
agree to within 0.1% for every line; any difference is explained before results are reported.

## 7. Quality and uncertainty

- **Data quality:** each source is scored 1–5 on reliability, completeness, time,
  geography and technology (GHG Protocol Scope 3 data-quality indicators).
- **Uncertainty:** ranges for activity data and factors are recorded per line. Combined by
  Monte Carlo simulation (10,000 runs, `seed = 2025`). The total is reported with a 95%
  interval.
- **Completeness check:** any excluded source estimated at above 1% of total emissions is
  moved into the inventory (amendment logged).

## 8. Analysis

- Totals by scope, category, source and month.
- Intensity: kgCO2e per loaf and tCO2e per ₦ million revenue.
- Hot-spots: the sources making up 80% of emissions.

## 9. Reduction plan

Options are costed with the Hidden Power Plant generator and solar cost model:

1. Solar and batteries to replace most generator use
2. Oven fuel switch (diesel to LPG or gas) or efficiency upgrade
3. Delivery route optimisation and van maintenance
4. Lighter packaging or recycled content
5. Refrigerant leak checks; low-GWP refrigerant on replacement

For each option: emissions cut (tCO2e), cost and simple payback, and cost per tonne avoided,
shown as a marginal abatement cost curve. A target is proposed for Scope 1 and 2 to 2030,
with its basis stated (for example the SBTi small-company pathway, checked before use).

## 10. Outputs

1. Data pack: raw synthetic records, cleaning log, factor register, assumptions
2. Calculation workbook (Excel) and Python recalculation
3. Power BI dashboard: emissions by scope, source and month; reduction scenarios
4. GHG inventory report, laid out like IFRS S2 climate metrics
5. LinkedIn carousel

## 11. Rules

- Every output states that the company is fictional and the data are synthetic.
- No verification or assurance is claimed.
- Every factor has a source, year and licence; third-party files are not redistributed.
- Results are reported with their uncertainty.

## 12. Timeline

| Phase | Work |
|---|---|
| 1 | Assumptions and emission factor register (research) |
| 2 | Generate the synthetic records; clean them |
| 3 | Calculate (Excel and Python), quality scores, uncertainty |
| 4 | Reduction plan and target |
| 5 | Dashboard, report, carousel |
