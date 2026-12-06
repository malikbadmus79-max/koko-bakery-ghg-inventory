"""Measures and calculated columns of the KokoBakeryGHG model (written by apply_model.py through the
Power BI Modeling MCP).

Every number on the dashboard is one of these measures; nothing is typed into the report. Text measures
format numbers exactly as the approved mockups (src/mockups.py) do. Display folders follow the pages.
Chart measures that need a label other than their value use a dynamic format string (FMT_EXPR), e.g.
"625 (34%)". Bar colours come from colour measures (hex text) used as field-value fill rules.
The upfront cost "≈ ₦95m" on page 4 is the capex column of fact_abatement plus the implied solar capex
(₦10.5m a year ÷ the capital recovery factor), as in docs/phase4_reduction.md.
"""

MEASURE_TABLE = "_Measures"
F, L, MO, U, AB, TP, KT = ("fact_emissions_monthly", "dim_line", "dim_month", "fact_uncertainty", "fact_abatement",
                           "fact_target_path", "kpi_target")
AMBER, GREY, TEAL, SLATE, DARK_AMBER, RED = "#F59E0B", "#CBD5E1", "#0D9488", "#475569", "#B45309", "#DC2626"
MINUS = "−"

M = []          # (name, folder, formatString or None, description, dax, formatStringExpression or None)


def add(name, folder, fmt, desc, dax, fmt_expr=None):
    M.append((name, folder, fmt, desc, dax.strip(), fmt_expr.strip() if fmt_expr else None))


C0, P0, P1, P2, P3, P4 = ("0 Common", "1 Overview", "2 Scopes 1 and 2", "3 Scope 3", "4 Data quality",
                          "5 Reduction and target")


def t_(v):          # "432 t"
    return f'FORMAT ( {v}, "#,0" ) & " t"'


def pct(v):         # "24%"
    return f'FORMAT ( {v}, "0%" )'


def unc(item, col):
    return f'CALCULATE ( MAX ( {U}[{col}] ), {U}[item] = "{item}" )'


def kt(item):
    return f'CALCULATE ( MAX ( {KT}[value] ), {KT}[item] = "{item}" )'


def line_val(line, col):
    return f'CALCULATE ( MAX ( {L}[{col}] ), REMOVEFILTERS ( {L} ), {L}[line] = "{line}" )'


def label_points(base, fmt):
    """Show `base` only in the highest and lowest month (line chart end/extreme labels)."""
    # every month evaluated without the visual's month filter (the chart also groups by the month key it sorts on)
    each = f"VAR _m = {MO}[month] RETURN CALCULATE ( {base}, REMOVEFILTERS ( {MO} ), {MO}[month] = _m )"
    return (f"VAR _v = {base}\n"
            f"VAR _mx = MAXX ( ALL ( {MO}[month] ), {each} )\n"
            f"VAR _mn = MINX ( ALL ( {MO}[month] ), {each} )\n"
            f"RETURN IF ( HASONEVALUE ( {MO}[month] ) && ( _v = _mx || _v = _mn ), _v )")


def max_colour(base, axis_col, hi=AMBER, lo=GREY):
    """Amber for the largest bar in the visual, grey for the rest (spec: amber only on the item the visual is about)."""
    return (f"VAR _v = {base}\nVAR _mx = MAXX ( ALLSELECTED ( {axis_col} ), {base} )\n"
            f'RETURN IF ( _v = _mx, "{hi}", "{lo}" )')


# ---------------- common ----------------
add("Total tCO2e", C0, "#,0", "All emissions in the current filter, tCO2e.", f"SUM ( {F}[tCO2e] )")
for s in (1, 2, 3):
    add(f"Scope {s} tCO2e", C0, "#,0", f"Scope {s} emissions, tCO2e.",
        f'CALCULATE ( [Total tCO2e], {L}[scope] = "Scope {s}" )')
add("Scope 1+2 tCO2e", C0, "#,0", "Scope 1 and 2 emissions, tCO2e.",
    f'CALCULATE ( [Total tCO2e], {L}[scope] IN {{ "Scope 1", "Scope 2" }} )')
add("All tCO2e", C0, "#,0", "Inventory total, ignoring line and month filters.",
    f"CALCULATE ( [Total tCO2e], REMOVEFILTERS ( {L} ), REMOVEFILTERS ( {MO} ) )")
add("Share of Total", C0, "0%", "Current filter as a share of the inventory total.",
    "DIVIDE ( [Total tCO2e], [All tCO2e] )")
add("Loaves", C0, "#,0", "Loaves produced.", f"SUM ( {MO}[loaves] )")
add("kg per loaf", C0, "0.00", "All scopes, kg CO2e per loaf.", "DIVIDE ( [Total tCO2e] * 1000, [Loaves] )")
add("kg per kg bread", C0, "0.00", "All scopes, kg CO2e per kg of bread (600 g loaf, docs/assumptions.md).",
    "DIVIDE ( [Total tCO2e] * 1000, [Loaves] * 0.6 )")
add("Scope 1+2 kg per loaf", C0, "0.000", "Scopes 1 and 2, kg CO2e per loaf.",
    "DIVIDE ( [Scope 1+2 tCO2e] * 1000, [Loaves] )")
for s in (1, 2, 3):
    add(f"Scope {s} Share", C0, "0%", f"Scope {s} share of the total.", f"DIVIDE ( [Scope {s} tCO2e], [All tCO2e] )")
    add(f"Scope {s} Share Rest", C0, "0%", "1 minus the share (track of the share bar).", f"1 - [Scope {s} Share]")
add("Uncertainty Low Total", C0, "#,0", "2.5th percentile of the total, Monte Carlo.", unc("Total", "p2.5"))
add("Uncertainty High Total", C0, "#,0", "97.5th percentile of the total, Monte Carlo.", unc("Total", "p97.5"))
add("Target Base t", C0, "#,0", "Scope 1+2 base year 2025 (fact_target_path).",
    f"CALCULATE ( SUM ( {TP}[target_path_t] ), REMOVEFILTERS ( {TP} ), {TP}[year] = 2025 )")
add("Target 2030 t", C0, "#,0", "Scope 1+2 target for 2030 (fact_target_path).",
    f"CALCULATE ( SUM ( {TP}[target_path_t] ), REMOVEFILTERS ( {TP} ), {TP}[year] = 2030 )")
add("Target Needed t", C0, "#,0", "Cut needed by 2030, tCO2e.", "[Target Base t] - [Target 2030 t]")
add("Options Scope 1+2 t", C0, "#,0", "Scope 1+2 cut of all costed options (outputs/target.csv).",
    kt("options_scope12_cut_t"))
add("Options Scope 1+2 %", C0, "0", "Scope 1+2 cut of all costed options, % of 2025 (outputs/target.csv).",
    kt("options_scope12_cut_%"))
add("With Options 2030 t", C0, "#,0", "Scope 1+2 in 2030 with all costed options.",
    "[Target Base t] - [Options Scope 1+2 t]")

# ---------------- page 0: overview ----------------
add("P0 Hero Value", P0, None, "", 'FORMAT ( [All tCO2e], "#,0" )')
add("P0 Hero Range", P0, None, "",
    '"95% range " & FORMAT ( [Uncertainty Low Total], "#,0" ) & "–" & FORMAT ( [Uncertainty High Total], "#,0" ) & " t"')
add("P0 Hero Per Loaf", P0, None, "", 'FORMAT ( CALCULATE ( [kg per loaf], REMOVEFILTERS () ), "0.00" ) & " kg"')
add("P0 Hero Per Kg", P0, None, "", 'FORMAT ( CALCULATE ( [kg per kg bread], REMOVEFILTERS () ), "0.00" ) & " kg"')
for s in (1, 2, 3):
    add(f"P0 S{s} Value", P0, None, "", t_(f"[Scope {s} tCO2e]"))
    add(f"P0 S{s} Share", P0, None, "", pct(f"[Scope {s} Share]"))
add("Split Gap", P0, "#,0", "3 px gap between the segments of the hero split bar (366.4 px bar, 2 gaps).",
    "[All tCO2e] * 3 / 360.4")
add("Source tCO2e", P0, "#,0", "Emissions by source; label 'value (share)'.", "[Total tCO2e]",
    'VAR _s = [Share of Total]\nRETURN "#,0"" (" & IF ( _s < 0.005, "<1%", FORMAT ( _s, "0%" ) ) & ")"""')
add("Source Bar Colour", P0, None, "Amber for the largest source, grey for the rest.",
    max_colour("[Total tCO2e]", f"{L}[source_group]"))
add("P0 Insight Ingredients", P0, None, "",
    pct(f'CALCULATE ( [Share of Total], {L}[category] = "Cat. 1 Purchased goods" )'))
add("P0 Insight L2", P0, None, "",
    pct(f'CALCULATE ( [Share of Total], {L}[source_group] = "Wheat flour" )') +
    ' & "; the bakery\'s own fuel and power are " & ' +
    pct('DIVIDE ( [Scope 1+2 tCO2e], [All tCO2e] )') + ' & "."')
add("P0 Target Cut", P0, None, "", f'"{MINUS}" & FORMAT ( 1 - DIVIDE ( [Target 2030 t], [Target Base t] ), "0%" )')
add("P0 Target Path", P0, None, "",
    'FORMAT ( [Target Base t], "#,0" ) & " t → " & FORMAT ( [Target 2030 t], "#,0" ) & " t"')
add("P0 Options Cut", P0, None, "", f'"{MINUS}" & FORMAT ( [Options Scope 1+2 %], "0" ) & "%"')
add("P0 Needed Label", P0, None, "", '"needed " & FORMAT ( [Target Needed t], "#,0" ) & " t ▲"')
add("P0 Options Label", P0, None, "", '"options " & FORMAT ( [Options Scope 1+2 t], "#,0" ) & " t"')
add("Bar Needed", P0, "#,0", "Progress bar, teal up to the needed cut (less half the marker).",
    "[Target Needed t] - [Bar Marker] / 2")
add("Bar Marker", P0, "#,0", "Progress bar, 2 px amber marker at the needed cut (372 px bar).",
    "[Options Scope 1+2 t] * 2 / 372.3")
add("Bar Rest", P0, "#,0", "Progress bar, teal from the marker to the options total.",
    "[Options Scope 1+2 t] - [Target Needed t] - [Bar Marker] / 2")
add("Benchmark kg per kg", P0, "0.00",
    "Kòkò (all scopes per kg of bread) vs Agribalyse 3.2 French sliced bread (benchmark table).",
    "VAR _k = SELECTEDVALUE ( benchmark[label] )\n"
    "RETURN IF ( _k = \"Kòkò Bakery (Nigeria)\", CALCULATE ( [kg per kg bread], REMOVEFILTERS () ), "
    "MAX ( benchmark[kg_co2e_per_kg] ) )")
add("Benchmark Colour", P0, None, "Amber for Kòkò, grey for the reference.",
    'IF ( SELECTEDVALUE ( benchmark[label] ) = "Kòkò Bakery (Nigeria)", "#F59E0B", "#CBD5E1" )')
add("Monthly Label Points", P0, "#,0", "Monthly total only in the highest and lowest month.",
    label_points("[Total tCO2e]", "#,0"))

# ---------------- page 1: Scopes 1 and 2 ----------------
add("P1 S12 Value", P1, None, "", t_("[Scope 1+2 tCO2e]"))
add("P1 S12 Sub", P1, None, "", '"tCO2e · " & FORMAT ( DIVIDE ( [Scope 1+2 tCO2e], [All tCO2e] ), "0%" ) & " of the total"')
add("Scope 1+2 Share", P1, "0%", "", "DIVIDE ( [Scope 1+2 tCO2e], [All tCO2e] )")
add("Scope 1+2 Share Rest", P1, "0%", "", "1 - [Scope 1+2 Share]")
add("P1 Diesel Value", P1, None, "", f'FORMAT ( {line_val("1.1", "activity")} / 1000, "#,0.0" ) & "k L"')
add("P1 Grid Value", P1, None, "", f'FORMAT ( {line_val("2.1", "activity")} / 1000, "#,0" ) & " MWh"')
add("P1 Grid Sub", P1, None, "", f'FORMAT ( {line_val("2.1", "factor")}, "0.000" ) & " kg CO2e/kWh (direct)"')
add("P1 Per Loaf Value", P1, None, "", 'FORMAT ( CALCULATE ( [Scope 1+2 kg per loaf], REMOVEFILTERS () ), "0.00" ) & " kg"')
for nm, grp in (("Diesel", "Diesel, ovens and generator"), ("Grid", "Grid electricity"), ("Vehicle", "Vehicle fuel"),
                ("Refrigerants", "Refrigerant leaks")):
    add(f"S12 {nm}", P1, "#,0", f"{grp}, tCO2e (stacked column series).",
        f'CALCULATE ( [Total tCO2e], {L}[source_group] = "{grp}" )')
add("Generator Diesel Share", P1, "0%", "Generator share of stationary diesel (load model, diesel_split).",
    f'DIVIDE ( CALCULATE ( SUM ( diesel_split[load_model_litres] ), diesel_split[part] = "Generator" ), '
    f'{line_val("1.1", "activity")} )')
add("Diesel Generator t", P1, "#,0", "", f'CALCULATE ( [Total tCO2e], REMOVEFILTERS ( {L} ), {L}[line] = "1.1" ) * [Generator Diesel Share]')
add("Diesel Ovens t", P1, "#,0", "", f'CALCULATE ( [Total tCO2e], REMOVEFILTERS ( {L} ), {L}[line] = "1.1" ) * ( 1 - [Generator Diesel Share] )')
add("P1 Ovens Label", P1, None, "", '"Ovens " & FORMAT ( [Diesel Ovens t], "#,0" ) & " t (" & FORMAT ( 1 - [Generator Diesel Share], "0%" ) & ")"')
add("P1 Generator Label", P1, None, "", '"Generator " & FORMAT ( [Diesel Generator t], "#,0" ) & " t (" & FORMAT ( [Generator Diesel Share], "0%" ) & ")"')
add("Line Activity", P1, None, "Activity and unit of one inventory line.",
    f'IF ( HASONEVALUE ( {L}[line] ), FORMAT ( MAX ( {L}[activity] ), "#,0" ) & " " & MAX ( {L}[unit] ) )')
add("Line Factor", P1, None, "Emission factor of one line (no decimals from 100).",
    f'VAR _f = MAX ( {L}[factor] )\nRETURN IF ( HASONEVALUE ( {L}[line] ), IF ( _f >= 100, FORMAT ( _f, "#,0" ), FORMAT ( _f, "0.000" ) ) )')
add("Line t", P1, None, "Emissions of one line, one decimal.", 'FORMAT ( [Total tCO2e], "#,0.0" )')
add("S12 Per Loaf Label Points", P1, "0.000", "Scope 1+2 per loaf only in the highest and lowest month.",
    label_points("[Scope 1+2 kg per loaf]", "0.000"))

# ---------------- page 2: Scope 3 ----------------
add("P2 S3 Value", P2, None, "", t_("[Scope 3 tCO2e]"))
add("P2 S3 Sub", P2, None, "", 'FORMAT ( [Scope 3 Share], "0%" ) & " of the total"')
add("Cat1 tCO2e", P2, "#,0", "Cat. 1 Purchased goods, tCO2e.", f'CALCULATE ( [Total tCO2e], {L}[category] = "Cat. 1 Purchased goods" )')
add("Cat1 Share of S3", P2, "0%", "", "DIVIDE ( [Cat1 tCO2e], [Scope 3 tCO2e] )")
add("Cat1 Share of S3 Rest", P2, "0%", "", "1 - [Cat1 Share of S3]")
add("P2 PG Value", P2, None, "", t_("[Cat1 tCO2e]"))
add("P2 PG Sub", P2, None, "", 'FORMAT ( [Cat1 Share of S3], "0%" ) & " of Scope 3"')
add("P2 Flour Value", P2, None, "",
    f'FORMAT ( DIVIDE ( CALCULATE ( [Total tCO2e], {L}[source] = "Wheat flour" ) * 1000, [Loaves] ), "0.00" ) & " kg"')
add("P2 Cats Value", P2, None, "Scope 3 categories screened (all 15, plan section 3).", '"15 of 15"')
add("P2 Cats Sub", P2, None, "",
    f'FORMAT ( CALCULATE ( DISTINCTCOUNT ( {L}[category] ), {L}[scope] = "Scope 3" ), "0" ) & " included · 2 excluded below 1% or zero"')
add("Value t", P2, "#,0", "Emissions; label without decimals from 10 t, one decimal below.", "[Total tCO2e]",
    'IF ( ABS ( [Total tCO2e] ) < 10, "#,0.0", "#,0" )')
add("Category Bar Colour", P2, None, "", max_colour("[Total tCO2e]", f"{L}[category]"))
add("Ingredient Bar Colour", P2, None, "", max_colour("[Total tCO2e]", f"{L}[source_pg]"))
add("Factor Used", P2, "0.00", "Factor used for the ingredient (dim_line[factor]).",
    f"VAR _l = SELECTEDVALUE ( factor_ranges[line] )\nRETURN CALCULATE ( MAX ( {L}[factor] ), REMOVEFILTERS ( {L} ), {L}[line] = _l )")
add("Factor Low", P2, "0.00", "", "MAX ( factor_ranges[low] )")
add("Factor High", P2, "0.00", "Published range top; label 'low–high'.", "MAX ( factor_ranges[high] )",
    'VAR _lo = MAX ( factor_ranges[low] )\nVAR _hi = MAX ( factor_ranges[high] )\n'
    'RETURN """" & FORMAT ( _lo, "General Number" ) & "–" & FORMAT ( _hi, "General Number" ) & """"')
add("Factor Row", P2, "0", "Row position of the ingredient for the dot overlay (4 = top).", "5 - MAX ( factor_ranges[sort] )")

# ---------------- page 3: data quality ----------------
for k, col in (("Reliability", "dq_reliability"), ("Completeness", "dq_completeness"), ("Time", "dq_time"),
               ("Geography", "dq_geography"), ("Technology", "dq_technology")):
    add(f"DQ {k}", P3, "0", f"Data-quality score, {k.lower()} (1 best to 5 worst).", f"MAX ( {L}[{col}] )")
    add(f"DQ {k} Colour", P3, None, "", f'SWITCH ( [DQ {k}], 1, "#CCFBF1", 2, "#E0F2F1", 3, "#FEF3C7", 4, "#FDE68A", 5, "#FCA5A5" )')
add("DQ Mean", P3, "0.0", "Mean data-quality score of one line.", f"MAX ( {L}[dq_mean] )")
add("DQ Mean by Scope", P3, "0.0", "Unweighted mean of dq_mean over the lines of a scope.", f"AVERAGE ( {L}[dq_mean] )")
add("Scope Colour", P3, None, "", f'SWITCH ( SELECTEDVALUE ( {L}[scope] ), "Scope 1", "{SLATE}", "Scope 2", "{TEAL}", "{AMBER}" )')
add("Unc Low %", P3, "0%", "2.5th percentile vs central.", f"DIVIDE ( MAX ( {U}[p2.5] ), MAX ( {U}[central] ) ) - 1")
add("Unc High %", P3, "0%", "97.5th percentile vs central.", f"DIVIDE ( MAX ( {U}[p97.5] ), MAX ( {U}[central] ) ) - 1")
add("Unc Centre", P3, "0%", "Central estimate on the % axis (0); label 'low–high t'.", "0",
    f'"""" & FORMAT ( MAX ( {U}[p2.5] ), "#,0" ) & "–" & FORMAT ( MAX ( {U}[p97.5] ), "#,0" ) & " t"""')
add("Unc Colour", P3, None, "",
    f'SWITCH ( SELECTEDVALUE ( {U}[item] ), "Scope 1", "{SLATE}", "Scope 2", "{TEAL}", "Scope 3", "{AMBER}", "#0F172A" )')
add("P3 Total Text", P3, None, "", 'FORMAT ( [All tCO2e], "#,0" ) & " t"')

# ---------------- page 4: reduction and target ----------------
add("Avoided t", P4, "#,0", "All costed options, tCO2e avoided a year.", f"SUM ( {AB}[tCO2e_avoided] )")
add("Avoided Share", P4, "0%", "", "DIVIDE ( [Avoided t], [All tCO2e] )")
add("Avoided Share Rest", P4, "0%", "", "1 - [Avoided Share]")
add("P4 Avoided Value", P4, None, "", t_("[Avoided t]"))
add("P4 Avoided Sub", P4, None, "", '"a year · " & FORMAT ( [Avoided Share], "0%" ) & " of the total"')
add("P4 Saving Value", P4, None, "", f'"₦" & FORMAT ( - SUM ( {AB}[annual_cost_ngn_m] ), "#,0" ) & "m"')
add("Solar Implied Capex m", P4, "0.0",
    "Implied solar capex, ₦m: ₦10.5m a year of equipment cost in the Hidden Power Plant LCOE ÷ the capital recovery "
    "factor at 15% over the solar life in fact_abatement (10 years) (docs/phase4_reduction.md, section 2).",
    f'VAR _r = 0.15\nVAR _n = CALCULATE ( MAX ( {AB}[life_years] ), {AB}[option] = "Solar + battery to replace the generator" )\n'
    "VAR _crf = _r / ( 1 - ( 1 + _r ) ^ ( - _n ) )\nRETURN 10.5 / _crf")
add("Upfront Capex m", P4, "0.0", "Capex of all options, ₦m: capex column of fact_abatement plus the implied solar capex.",
    f"SUM ( {AB}[capex_ngn_m] ) + [Solar Implied Capex m]")
add("P4 Upfront Value", P4, None, "", '"≈ ₦" & FORMAT ( [Upfront Capex m], "#,0" ) & "m"')
add("Options Saving Count", P4, "0", "", f"COUNTROWS ( FILTER ( {AB}, {AB}[ngn_per_tCO2e] < 0 ) )")
add("P4 Count Value", P4, None, "", 'FORMAT ( [Options Saving Count], "0" ) & " of " & FORMAT ( COUNTROWS ( ' + AB + ' ), "0" )')
add("Count Share", P4, "0%", "", f"DIVIDE ( [Options Saving Count], COUNTROWS ( {AB} ) )")
add("Count Share Rest", P4, "0%", "", "1 - [Count Share]")
add("Cost per t", P4, '+#,0,"k";-#,0,"k"', "₦ per tCO2e avoided (label in ₦ thousand).", f"SUM ( {AB}[ngn_per_tCO2e] )")
add("Cost Colour", P4, None, "Teal (85%) saves money, red (70%) costs money, blended on white.",
    'IF ( [Cost per t] < 0, "#31A49A", "#E76767" )')
add("Avoided Label Bar", P4, "0", "Constant bar for the right-hand column; label = tCO2e avoided.", "1",
    f'"""" & FORMAT ( SUM ( {AB}[tCO2e_avoided] ), "0" ) & """"')
add("Path Target", P4, "#,0", "Target path, −4.2% a year.", f"SUM ( {TP}[target_path_t] )")
add("Path Options", P4, "#,0", "Linear path to 2030 with all costed options.",
    f"VAR _y = SELECTEDVALUE ( {TP}[year] )\nRETURN IF ( NOT ISBLANK ( _y ), [Target Base t] - [Options Scope 1+2 t] * ( _y - 2025 ) / 5 )")
add("Path Start", P4, "#,0", "2025 point; label '2025: 503 t'.",
    f"IF ( SELECTEDVALUE ( {TP}[year] ) = 2025, [Target Base t] )",
    '"""2025: " & FORMAT ( [Target Base t], "#,0" ) & " t"""')
add("Path Target End", P4, "#,0", "2030 target point; label 'Target 397 t'.",
    f"IF ( SELECTEDVALUE ( {TP}[year] ) = 2030, [Target 2030 t] )",
    '"""Target " & FORMAT ( [Target 2030 t], "#,0" ) & " t"""')
add("Path Options End", P4, "#,0", "2030 point with options; label 'With options 358 t'.",
    f"IF ( SELECTEDVALUE ( {TP}[year] ) = 2030, [With Options 2030 t] )",
    '"""With options " & FORMAT ( [With Options 2030 t], "#,0" ) & " t"""')
add("P4 Headroom", P4, None, "", '"Headroom " & FORMAT ( [Target 2030 t] - [With Options 2030 t], "#,0" ) & " t"')
add("Ovens Avoided t", P4, "#,0", "Oven efficiency plus the switch to LPG.",
    f'CALCULATE ( [Avoided t], {AB}[option] IN {{ "Oven efficiency (scheduling, burner tuning)", "Oven fuel switch: diesel to LPG" }} )')
add("P4 Ovens Tile", P4, None, "", t_("[Ovens Avoided t]"))
add("P4 Solar Tile", P4, None, "", t_(f'CALCULATE ( [Avoided t], {AB}[option] = "Solar + battery to replace the generator" )'))
add("P4 Flour Tile", P4, None, "", t_(f'CALCULATE ( [Total tCO2e], {L}[source_group] = "Wheat flour" )'))
add("P4 Lever L1", P4, None, "", '" Efficiency then a switch to LPG avoid "')
add("P4 Generator Share", P4, None, "", pct("[Generator Diesel Share]"))
add("P4 Flour Share", P4, None, "", pct(f'CALCULATE ( [Share of Total], {L}[source_group] = "Wheat flour" )'))

# ---- layout helpers: no new numbers, only ways to draw the existing ones as in the mockups ----
LH = "9 Layout helpers"
add("Zero", LH, "0", "Floor of the shaded area under the monthly lines.", "0")
# Row labels drawn as data labels of a full-width invisible bar, so they are left-aligned like the mockups and
# share the row positions of the bar chart beside them.
_label_cols = [f"{L}[source_group]", f"{L}[category]", f"{L}[source_pg]", f"{L}[scope]", "benchmark[label]",
               "factor_ranges[ingredient]", "fact_uncertainty[item]", f"{AB}[option_short]"]
add("Row Label", LH, None, "1 per row; the format string shows the row's name.", "1",
    "VAR _t = SWITCH ( TRUE (), " + ", ".join(f"ISINSCOPE ( {c} ), SELECTEDVALUE ( {c} )" for c in _label_cols)
    + ' )\nRETURN """" & SUBSTITUTE ( _t, """", """""" ) & """"')
for _s in ("S1", "S2", "S3"):   # scope chip next to each bar (page 0): one series per scope, so each has its colours
    add(f"Chip {_s}", LH, f'"{_s}"', f"1 when the row is {_s}; shown as the chip text.",
        f'IF ( SELECTEDVALUE ( {L}[chip] ) = "{_s}", 1 )')
add("Factor Span", LH, None, "High minus low of the published factor range (the grey bar after an invisible low).",
    "[Factor High] - [Factor Low]",
    'VAR _lo = MAX ( factor_ranges[low] )\nVAR _hi = MAX ( factor_ranges[high] )\n'
    'RETURN """" & FORMAT ( _lo, "General Number" ) & "–" & FORMAT ( _hi, "General Number" ) & """"')
add("Unc Label Pad", LH, None, "Invisible bar from the upper end of the range to the axis end (+90%); carries the 'low–high t' label.",
    "0.9 - [Unc High %]",
    '"""" & FORMAT ( MAX ( fact_uncertainty[p2.5] ), "#,0" ) & "–" & FORMAT ( MAX ( fact_uncertainty[p97.5] ), "#,0" ) & " t"""')
add("Factor Label Pad", LH, None, "Invisible bar from the top of the range to the axis end (7.8); carries the 'low–high' label.",
    "7.8 - [Factor High]",
    'VAR _lo = MAX ( factor_ranges[low] )\nVAR _hi = MAX ( factor_ranges[high] )\n'
    'RETURN """" & FORMAT ( _lo, "General Number" ) & "–" & FORMAT ( _hi, "General Number" ) & """"')
add("Split Gap 2", LH, "#,0", "Second 3 px gap in the hero scope bar.", "[Split Gap]")
add("Unc Row", LH, "0", "Row order of the uncertainty chart (Scope 1 at the top).",
    'SWITCH ( SELECTEDVALUE ( fact_uncertainty[item] ), "Scope 1", 4, "Scope 2", 3, "Scope 3", 2, "Total", 1 )')
add("Monthly Label Inner", LH, "#,0", "White centre of the ring markers (highest and lowest month).", "[Monthly Label Points]")
add("S12 Per Loaf Label Inner", LH, "0.000", "White centre of the ring markers (highest and lowest month).",
    "[S12 Per Loaf Label Points]")
add("Path Target Marker", LH, "#,0", "Marker at 2030 on the target line.",
    "IF ( SELECTEDVALUE ( fact_target_path[year] ) = 2030, [Target 2030 t] )")
add("Path Options Marker", LH, "#,0", "Marker at 2030 on the with-options line.",
    "IF ( SELECTEDVALUE ( fact_target_path[year] ) = 2030, [With Options 2030 t] )")
add("Path Start Marker", LH, "#,0", "Marker at 2025.", "IF ( SELECTEDVALUE ( fact_target_path[year] ) = 2025, [Target Base t] )")
# uncertainty ranges on a 0..1.2 axis standing for −30%..+90%: invisible offset, the range in the row's colour (one
# series per row, so each has a fixed colour), then the label pad
add("Unc Offset", LH, "0%", "Invisible bar from the axis start (−30%) to the lower end of the range.", "[Unc Low %] + 0.3")
for _i in ("Scope 1", "Scope 2", "Scope 3", "Total"):
    add(f"Unc Span {_i}", LH, "0%", f"The 95% range of {_i} (high minus low), only on its own row.",
        f'IF ( SELECTEDVALUE ( fact_uncertainty[item] ) = "{_i}", [Unc High %] - [Unc Low %] )')
add("Cost per t k", LH, '+#,0"k";-#,0"k";0"k"', "Cost per t in ₦ thousand, for the bar labels.", "DIVIDE ( [Cost per t], 1000 )")

MEASURES = M

# Calculated column: rank of each line by emissions (sorts the data-quality table, largest first)
CALC_COLUMNS = [
    {"tableName": L, "name": "emissions_rank", "dataType": "Int64",
     "expression": f"RANKX ( ALL ( {L} ), CALCULATE ( SUM ( {F}[tCO2e] ) ), , DESC, DENSE )"},
]
SORT_BY = {(L, "source_dq"): "emissions_rank"}
