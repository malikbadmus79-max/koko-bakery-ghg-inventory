# Dashboard build spec (approved design, v3)

Build the Power BI report to match `figures/mockups/page0–4.png` exactly. The mockups are the
design; this file says how each part maps to Power BI. Data: `data/powerbi/` (from
`src/export_powerbi.py`). Do not change any number; every KPI must match `outputs/summary.csv`,
`outputs/target.csv` and `outputs/uncertainty.csv`.

## 1. Canvas and theme

| Item | Value |
|---|---|
| Page size | 1280 × 720 (16:9) |
| Page background | #F2F4F7 |
| Left sidebar | Rectangle 200 px wide, #0F1B2D. Logo mark: 34 px amber (#F59E0B) rounded square (radius 9) with the wheat icon in navy; "Kòkò Bakery Ltd" (white, Segoe UI Bold 14.5) and "Fictional · Lagos" (#94A3B8, 10.5). Five page-navigator buttons with icons (home, flame, link, shield, trend from `figures/icons/`), text 12.5 #CBD5E1; active button: fill #F59E0B at 13%, 3 px amber left bar, white semibold text, amber icon. Bottom box (white at 5%, 1 px border white at 8%, radius 10): "Inventory year 2025" bold white, "Base year 2025 / AR6 GWP-100 · op. control" #94A3B8 10. Footer "GHG Protocol · ISO 14064-1 / Built by Malik Badmus" #64748B 9.5 |
| Cards | White, corner radius 12, 1 px border #E8ECF1, soft shadow (0/6, blur 18, #0F172A at 8%), padding 12–14 |
| Fonts | Segoe UI (body), Segoe UI Semibold/Bold (titles, values) |
| Page header | Eyebrow (page name in capitals, Bold 9.5, letter-spaced, #B45309); title Segoe UI Bold 21 #0F172A; subtitle 12 #64748B |
| Fictional badge (every page, top right) | Shield icon + "Fictional company · synthetic data · methods and factors are real · no assurance claimed", text #92400E 10.5 on #FEF3C7 pill with 1 px #FDE68A border |
| Footer note (every page, bottom left) | 9.5, #64748B (text in each mockup) |
| Colours | Navy #0F1B2D · Amber #F59E0B (accent, Scope 3) · dark amber #B45309 (Scope 3 values, refrigerants) · Slate #475569 (Scope 1, diesel) · Teal #0D9488 (Scope 2, savings) · Red #DC2626 (costs only) · light bar grey #CBD5E1 · grid #E2E8F0 · muted text #64748B |
| KPI cards | Header row: 26 px icon tile (radius 7, tint of the value colour: slate/navy #EEF1F5, teal #E6F6F4, amber #FEF3E2) with the icon in the value colour, label 11 #64748B, optional share pill on the right (same tint, value colour, bold). Value Bold 27; sub-line 10.5 #64748B; optional 4 px share bar (track #EEF1F5, fill value colour) |
| Hero card (page 0) | Navy card, label "TOTAL EMISSIONS · 2025" amber letter-spaced; value Bold 33 white + "tCO2e" #94A3B8; sub-line range, per loaf, per kg; 100% scope split bar (S1 #8394AD, S2 #2DD4BF, S3 #F59E0B, 3 px gaps); legend below. Optional soft amber glow top right (image) |
| Scope chips (bar labels) | Rounded pill: S1 #EEF1F5 / #475569, S2 #DDF4F1 / #0F766E, S3 #FEF3E2 / #B45309 |
| Icons | `figures/icons/<name>_<colour>.svg` (written by `src/mockups.py`; colours slate, teal, amber, white, navy) for Image visuals or button icons |

Rule: grey bars by default, amber only on the item the visual is about (as in the mockups). Bars have rounded ends (radius 4).

## 2. Model

Tables: `fact_emissions_monthly` (month, line, tCO2e, monthly_method) → `dim_line` (line;
scope, category, source, source_group, activity, unit, factor, factor_unit, dq_*) and
`dim_month` (month; month_name, loaves). Separate: `fact_uncertainty`, `fact_abatement`,
`fact_target_path`, `kpi_reference`.

Core measures: `Total tCO2e = SUM(fact_emissions_monthly[tCO2e])`; scope totals by filter;
`kg per loaf = [Total tCO2e]*1000 / SUM(dim_month[loaves])`; `kg per kg bread = … / (loaves*0.6)`;
share measures; uncertainty and abatement values read directly from their tables.

## 3. Pages and visuals

### Page 0 – Overview
| Visual | Power BI visual | Settings |
|---|---|---|
| Hero + 3 KPI cards | Card (new) with shape background; 100% stacked bar for the split | Hero: total, 95% range, per loaf, per kg, scope split bar. Scope 1/2/3 cards with icon, share pill and share bar (slate/teal/dark amber) |
| Emissions by source | Clustered bar (horizontal) | Axis = source_group, sorted by value desc; data labels "value (share)"; bar colour #CBD5E1, Wheat flour #F59E0B; scope tag column as a narrow table to the left or in the category label ("S3") |
| Key insight | Card/text box on navy | Label "KEY INSIGHT" amber 10 letter-spaced; text 14 white with dynamic % from measures |
| 2030 target | Two cards + progress bar | −21% and −29% (teal); teal bar = options 145 t with an amber marker at 'needed 106 t' (bullet chart or shapes) |
| Benchmark | Clustered bar | Kòkò 1.62 (amber) vs French sliced bread 1.55 (grey); note below |
| Monthly total | Line chart (area) | 12 months, navy line, light area fill, label only the highest and lowest month, no gridlines |

### Page 1 – Scopes 1 & 2
| Visual | Power BI visual | Settings |
|---|---|---|
| 4 KPI cards | Card | Scopes 1+2 total; stationary diesel litres; grid MWh with factor; per loaf (Scopes 1+2) |
| Monthly Scope 1 and 2 | Stacked column | Axis month_name; legend source_group in order Diesel (#475569), Grid (#0D9488), Vehicle fuel (#94A3B8), Refrigerants (#B45309); total label above each column |
| Where the diesel goes | 100% stacked bar (single bar) | Ovens 88% (#475569) vs Generator 12% (#94A3B8); from a small static table of the load-model split; note "Load-model estimate" |
| Inventory lines | Table | Scope 1 and 2 lines: source, activity + unit, factor, tCO2e |
| Scopes 1+2 per loaf by month | Line chart (area) | Measure = Scope 1+2 tCO2e × 1000 ÷ loaves; slate line; label highest and lowest month |

### Page 2 – Scope 3
| Visual | Power BI visual | Settings |
|---|---|---|
| 4 KPI cards | Card | Scope 3; purchased goods; flour per loaf; "15 of 15" categories screened |
| Scope 3 by category | Clustered bar | Sorted desc; Cat. 1 amber, rest grey; small values with one decimal |
| Factor choice matters | Scatter or line with error bars | Four ingredients; amber dot = value used; grey bar = published range (flour 0.79–1.57, sugar 0.75–3.2, margarine 2.0–6.65, yeast 0.5–3.0); a small static table |
| Purchased goods | Clustered bar | Cat. 1 lines only; Wheat flour amber; factor note text box below |

### Page 3 – Data quality
| Visual | Power BI visual | Settings |
|---|---|---|
| Data-quality heatmap | Matrix | Rows = 16 largest lines; columns = 5 DQ indicators + mean; background conditional format: 1 #CCFBF1, 2 #E0F2F1, 3 #FEF3C7, 4 #FDE68A, 5 #FCA5A5 |
| 95% uncertainty range | Line/scatter with error bars | One point per scope at 0% with whiskers to low/high % (from fact_uncertainty); colours per scope; labels "low–high t" |
| What the range means | Text box | As mockup |
| Mean data quality by scope | Clustered bar | Mean of dq_mean by scope; scope colours |

### Page 4 – Reduction & target
| Visual | Power BI visual | Settings |
|---|---|---|
| 4 KPI cards | Card | Avoided t (teal); net saving ₦m (teal); upfront ≈ ₦95m; "7 of 9" |
| Options ranked by cost | Clustered bar | Value = ₦ thousand per tCO2e, sorted ascending; conditional colour: negative #0D9488, positive #DC2626 at 70%; data labels; a second narrow table or label for tonnes avoided on the right |
| Pathway to 2030 | Line and area chart | 2025–2030; Target (amber, dashed) and With options (teal); headroom between them shaded teal at 12%; end labels; markers |
| Biggest lever | Text box + 3 small cards | Text as mockup; tiles 129 t (ovens), 58 t (solar) on #E6F6F4 teal, 625 t (flour) on #FEF3E2 dark amber |

## 4. Acceptance checks (all must pass before done)
1. A check table of every KPI against `kpi_reference.csv`, `target.csv` and `uncertainty.csv`: all OK.
2. Screenshot of each page compared side by side with its mockup; layout, colours, order and
   labels match. Fix and repeat until they do.
3. The fictional badge and footer notes appear on all 5 pages.
4. No visual uses red except costs (page 4).
