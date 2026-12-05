# Amendments log

Changes to the frozen plan, recorded before the affected step is run.

| ID | Date | Section | Change | Reason |
|---|---|---|---|---|
| A1 | 2026-12-05 | 3 (Boundaries: GWPs) | Combustion CH4 uses the AR6 **non-fossil** value (27.0), not the fossil value (29.8). The fossil value applies only to fossil fugitive sources (none expected). | The GHG Protocol GWP table (v2.0, Aug 2024) states that non-fossil methane values should be used for stationary and mobile combustion. Found in Phase 1, before any data were generated. Effect on results: very small (CH4 is a minor share of combustion emissions). |
| A2 | 2026-12-05 | 4 (Scope 2 factor rule) | Scope 2 now uses the direct-combustion grid estimate (E2, 0.366 kg CO2e/kWh). The upstream part of Ember's lifecycle factor (0.058 kg/kWh, 11.3 t) moves to Scope 3 category 3 as a new line (3.3d). | The GHG Protocol places upstream (well-to-tank) emissions of purchased electricity in Scope 3 category 3, not Scope 2. **Made after the Phase 3 results**, so it is disclosed here: the total (1,828.1 t) is unchanged; Scope 2 falls from 82.2 t to 70.8 t and Scope 3 rises by the same amount. The direct estimate relies on an assumed 35% fleet efficiency (range 30–45%), reflected in its uncertainty range. |
