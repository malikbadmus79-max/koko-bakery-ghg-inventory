# Phase 4: reduction plan and 2030 target

> Kòkò Bakery Ltd is **fictional** and its data are **synthetic**. Costs are indicative
> 2025 Nigerian prices with stated assumptions; they are not quotes.

Calculated by `src/reduction.py`. Options: `outputs/abatement_options.csv`. Chart: `outputs/macc.png`.

## 1. How options are costed

- **Annual cost** = capital cost × capital recovery factor (15% real rate over the asset life)
  + change in yearly running cost. **Negative = the option saves money.**
- **Cost per tonne** = annual cost ÷ tonnes avoided per year.
- Emissions avoided include the matching well-to-tank (Scope 3 category 3) emissions.
- Oven options are applied in order (efficiency first, then fuel switch on the reduced fuel),
  so their savings are not double counted. Other overlaps are small and are noted.

**Prices used:** diesel ₦1,423/L and petrol ₦1,035/L (NBS Lagos 2025 averages). LPG ₦1,500/kg
bulk, against an NBS average of ₦20,600–21,000 per 12.5 kg refill in mid-2025 (about ₦1,650–1,680/kg
retail). Solar with batteries ₦190/kWh (Hidden Power Plant business LCOE, ₦176–202). Grid ₦70/kWh (placeholder).

## 2. Options, cheapest first

| # | Option | tCO2e avoided / yr | Capex (₦m) | Annual cost (₦m) | ₦ per tCO2e |
|---|---|---|---|---|---|
| 1 | Thinner bread bags (6 g to 5 g) | 5.6 | 0 | −5.6 | −1,008,700 |
| 2 | Cut unsold bread from 3% to 2% | 24.7 | 1 | −17.3 | −702,000 |
| 3 | Oven efficiency (batch scheduling, switch-off, burner tuning) | 42.0 | 3 | −16.6 | −394,900 |
| 4 | Recipe: sugar from 10% to 8% of flour | 50.6 | 0 | −18.5 | −366,700 |
| 5 | Ovens from diesel to LPG | 87.0 | 8 | −30.0 | −344,700 |
| 6 | Solar and batteries to replace the generator | 57.5 | about 53* | −16.6 | −288,000 |
| 7 | Delivery route planning | 3.4 | 0 | −1.0 | −278,600 |
| 8 | Refrigerant leak checks | 3.5 | 0 | +0.3 | +85,900 |
| 9 | Electric tricycles (6) | 9.8 | 30 | +3.9 | +394,500 |
| | **All options** | **284** (15.5% of the total) | **about 95** | **−101 (net saving)** | |

\* The solar cost is taken from the Hidden Power Plant levelised cost, which already includes
equipment. The capex shown is the implied value (₦10.5m a year ÷ capital recovery factor).

**Seven of the nine options save money.** Together, the options save about ₦101 million a
year, against 2025 revenue of about ₦1.79 billion.

## 3. Main points

1. **The ovens are the biggest single lever.** Efficiency and then a switch to LPG together
   avoid 129 t a year. LPG burns cleaner than diesel (63.3 vs 74.5 g CO2e/MJ), its
   well-to-tank emissions are lower, and at 2025 prices it is cheaper per unit of heat.
2. **Solar for the generator still pays.** It avoids 57 t a year and saves money, but it covers
   only the generator's 12% of the diesel. That is why it ranks below the oven options.
3. **The cheapest tonnes are not about energy.** Thinner bags, less unsold bread and a lower-sugar
   recipe save money and cut Scope 3. The recipe change carries a customer-acceptance risk and
   needs testing before it is adopted.
4. **Flour (34% of emissions) has no direct option here.** It needs supplier engagement: asking
   mills for product-specific footprints and favouring lower-carbon wheat sources over time.

## 4. Proposed target

**Scope 1 and 2: cut absolute emissions 21% by 2030 from the 2025 base year**
(503 t to 397 t, a cut of 106 t).

- **Basis:** a linear reduction of 4.2% a year, the absolute-contraction rate commonly used for
  1.5°C-aligned near-term targets. Using SBTi rules was planned, but the details of the SBTi
  small-company route could not be confirmed (its Corporate Net-Zero Standard V2 becomes
  mandatory for submissions from February 2028). The target is therefore presented as
  *1.5°C-aligned in rate*, not as SBTi-validated.
- **Is it achievable?** The Scope 1 and 2 parts of the options cut **145 t (29%)**, more than
  the 106 t required. The plan does not rely on the tricycles or the recipe change.
- **Scope 3:** measure it every year, engage flour, sugar and margarine suppliers for primary
  data, and set a Scope 3 target once supplier data improve.

## 5. Suggested order

| When | Actions |
|---|---|
| 2026 | Thinner bags, unsold-bread reduction, oven efficiency, route planning, leak checks |
| 2026–2027 | Recipe test; LPG burner conversion; solar and battery tender |
| 2028 | Mandatory IFRS reporting for listed companies starts (Kòkò is private, but large customers will ask suppliers for data) |
| 2028–2030 | E-tricycles as the current fleet ages; supplier data for Scope 3 |

## 6. Limitations

- Capex values for the oven conversion, e-tricycles and software are judgements, not quotes.
- The generator/oven split is from a load model, not meters. Metering the generator should
  be the first data improvement.
- LPG well-to-tank (7.6 g/MJ) and diesel well-to-tank (17.5 g/MJ) are provisional (factor register S8).
- Prices are 2025 averages. A higher naira cost of LPG or diesel shifts the order of options
  but not the main conclusion.
