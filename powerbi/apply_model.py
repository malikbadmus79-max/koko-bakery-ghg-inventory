"""Apply model_spec.py to the open KokoBakeryGHG model through the Power BI Modeling MCP, then write the KPI
check table (docs/dashboard_check.md).

Check: every number shown on the dashboard is evaluated as a DAX measure in the open model and compared with
(a) an independent pandas recomputation from the source files (outputs/summary.csv = kpi_reference.csv,
outputs/target.csv, outputs/uncertainty.csv = fact_uncertainty.csv, and data/powerbi/ for chart values) and
(b) the text on the approved mockup (figures/mockups/, design v3). Exit code 1 on any mismatch.
Usage: python powerbi/apply_model.py [--check-only] [--no-refresh]
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import model_spec as spec  # noqa: E402
from mcp_client import PBI  # noqa: E402

PBI_DATA, OUT = ROOT / "data" / "powerbi", ROOT / "outputs"
OPTS = {"continueOnError": False, "useTransaction": True}
TABLES = ["fact_emissions_monthly", "dim_line", "dim_month", "fact_uncertainty", "fact_abatement", "fact_target_path",
          "kpi_reference", "kpi_target", "diesel_split", "factor_ranges", "benchmark"]
MI = "−"


def refresh(p: PBI) -> None:
    for t in TABLES:   # one call per table: a multi-table call refreshed only the first table
        p.call("table_operations", operation="RefreshWithXMLA", refreshType="Full", references=[{"name": t}])
    print("refreshed:", len(TABLES), "tables")


def apply(p: PBI) -> None:
    cols = p.call("column_operations", operation="List")["data"]
    have = {(t["tableName"], c["name"]) for t in cols for c in t["columns"]}
    for c in spec.CALC_COLUMNS:
        op = "Update" if (c["tableName"], c["name"]) in have else "Create"
        print(f"calc column {op}:", c["name"], p.call("column_operations", operation=op, definitions=[c],
                                                     options=OPTS).get("message"))
    p.call("table_operations", operation="RefreshWithXMLA", refreshType="Calculate", references=[{"name": "dim_line"}])
    sort = [{"tableName": t, "name": c, "sortByColumn": s} for (t, c), s in spec.SORT_BY.items()]
    p.call("column_operations", operation="Update", definitions=sort, options=OPTS)

    listed = p.call("measure_operations", operation="List").get("data") or []
    names = {m["name"] for t in listed for m in t.get("measures", [])} if listed and "measures" in listed[0] \
        else {m.get("name") for m in listed}
    create, update = [], []
    for name, folder, fmt, desc, dax, fmt_expr in spec.MEASURES:
        m = {"tableName": spec.MEASURE_TABLE, "name": name, "expression": dax, "displayFolder": folder,
             "description": desc or None}
        if fmt_expr:   # a measure may have a static or a dynamic format string, not both
            m["formatStringExpression"] = fmt_expr
        else:
            m["formatString"] = fmt
        (update if name in names else create).append(m)
    # update only measures changed since the last run (cache of applied definitions); --update-all forces all
    cache_f = HERE / ".applied_measures.json"
    try:
        cache = {} if "--update-all" in sys.argv else json.loads(cache_f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    update = [m for m in update if cache.get(m["name"]) != m]
    for op, defs in (("Create", create), ("Update", update)):
        for i in range(0, len(defs), 40):
            if defs[i:i + 40]:
                r = p.call("measure_operations", operation=op, definitions=defs[i:i + 40], options=OPTS)
                print(f"measures {op}: {len(defs[i:i + 40])}", r.get("message"))
    p.call("table_operations", operation="RefreshWithXMLA", refreshType="Calculate", references=[{"name": "_Measures"}])
    cache.update({m["name"]: m for m in create + update})
    cache_f.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------- expected values (pandas, mockup rules) ----------------
def f0(v):
    return f"{v:,.0f}"


def expected() -> list[tuple]:
    """(page, item, measure or DAX, expected text, mockup text, source)."""
    f = pd.read_csv(PBI_DATA / "fact_emissions_monthly.csv", dtype={"line": str})
    d = pd.read_csv(PBI_DATA / "dim_line.csv", dtype={"line": str})
    m = pd.read_csv(PBI_DATA / "dim_month.csv")
    ab = pd.read_csv(PBI_DATA / "fact_abatement.csv")
    ref = pd.read_csv(OUT / "summary.csv", index_col=0).value
    tg = pd.read_csv(OUT / "target.csv", index_col=0).value
    un = pd.read_csv(OUT / "uncertainty.csv").set_index("item")
    fl = f.merge(d, on="line")
    tot = ref["Total"]
    s12 = ref["Scope 1"] + ref["Scope 2"]
    grp = fl.groupby("source_group").tCO2e.sum()
    cat = fl[fl.scope == "Scope 3"].groupby("category").tCO2e.sum()
    mon = fl.groupby("month").tCO2e.sum()
    s12m = fl[fl.scope != "Scope 3"].groupby("month").tCO2e.sum() * 1000 / m.set_index("month").loaves
    gen_share = 17287.5 / d.set_index("line").loc["1.1", "activity"]
    diesel_t = fl[fl.line == "1.1"].tCO2e.sum()
    ach = tg["base_2025_scope12_t"] - tg["options_scope12_cut_t"]
    crf = 0.15 / (1 - 1.15 ** -10)
    upfront = ab.capex_ngn_m.sum() + 10.5 / crf
    S, T, U, A, D = "summary.csv", "target.csv", "uncertainty.csv", "fact_abatement.csv", "fact_emissions_monthly + dim_line"
    rows = [
        # page 0
        ("0", "Total emissions", "P0 Hero Value", f0(tot), "1,828", S),
        ("0", "95% range", "P0 Hero Range", f"95% range {f0(un.loc['Total', 'p2.5'])}–{f0(un.loc['Total', 'p97.5'])} t",
         "95% range 1,741–2,434 t", U),
        ("0", "Per loaf", "P0 Hero Per Loaf", f"{ref['kgCO2e per loaf (all scopes)']:.2f} kg", "0.97 kg", S),
        ("0", "Per kg of bread", "P0 Hero Per Kg", f"{ref['kgCO2e per kg bread (all scopes)']:.2f} kg", "1.62 kg", S),
        ("0", "Scope 1", "P0 S1 Value", f"{f0(ref['Scope 1'])} t", "432 t", S),
        ("0", "Scope 2", "P0 S2 Value", f"{f0(ref['Scope 2'])} t", "71 t", S),
        ("0", "Scope 3", "P0 S3 Value", f"{f0(ref['Scope 3'])} t", "1,325 t", S),
        ("0", "Scope 1 share", "P0 S1 Share", f"{ref['Scope 1'] / tot:.0%}", "24%", S),
        ("0", "Scope 2 share", "P0 S2 Share", f"{ref['Scope 2'] / tot:.0%}", "4%", S),
        ("0", "Scope 3 share", "P0 S3 Share", f"{ref['Scope 3'] / tot:.0%}", "72%", S),
        ("0", "Insight: ingredients share", "P0 Insight Ingredients",
         f"{fl[fl.category == 'Cat. 1 Purchased goods'].tCO2e.sum() / tot:.0%}", "63%", D),
        ("0", "Insight: flour and own fuel/power", "P0 Insight L2",
         f"{grp['Wheat flour'] / tot:.0%}; the bakery's own fuel and power are {s12 / tot:.0%}.",
         "34%; the bakery's own fuel and power are 28%.", f"{D}; {S}"),
        ("0", "2030 target cut", "P0 Target Cut", f"{MI}{1 - tg['target_2030_scope12_t'] / tg['base_2025_scope12_t']:.0%}",
         f"{MI}21%", T),
        ("0", "Base to target", "P0 Target Path",
         f"{f0(tg['base_2025_scope12_t'])} t → {f0(tg['target_2030_scope12_t'])} t", "503 t → 397 t", T),
        ("0", "Possible with options", "P0 Options Cut", f"{MI}{tg['options_scope12_cut_%']:.0f}%", f"{MI}29%", T),
        ("0", "Needed cut", "P0 Needed Label", f"needed {f0(tg['required_cut_t'])} t ▲", "needed 106 t ▲", T),
        ("0", "Options cut", "P0 Options Label", f"options {f0(tg['options_scope12_cut_t'])} t", "options 145 t", T),
        ("0", "Benchmark, Kòkò", 'FORMAT([kg per kg bread], "0.00")', f"{ref['kgCO2e per kg bread (all scopes)']:.2f}",
         "1.62", S),
        ("0", "Monthly total, highest", 'FORMAT(MAXX(VALUES(dim_month[month]), [Total tCO2e]), "#,0")',
         f0(mon.max()), "159", D),
        ("0", "Monthly total, lowest", 'FORMAT(MINX(VALUES(dim_month[month]), [Total tCO2e]), "#,0")',
         f0(mon.min()), "138", D),
        # page 1
        ("1", "Scopes 1 + 2", "P1 S12 Value", f"{f0(s12)} t", "503 t", S),
        ("1", "Scopes 1 + 2 sub", "P1 S12 Sub", f"tCO2e · {s12 / tot:.0%} of the total", "tCO2e · 28% of the total", S),
        ("1", "Stationary diesel", "P1 Diesel Value", f"{d.set_index('line').loc['1.1', 'activity'] / 1000:,.1f}k L",
         "143.7k L", "dim_line.csv"),
        ("1", "Grid electricity", "P1 Grid Value", f"{d.set_index('line').loc['2.1', 'activity'] / 1000:,.0f} MWh",
         "193 MWh", "dim_line.csv"),
        ("1", "Grid factor", "P1 Grid Sub", f"{d.set_index('line').loc['2.1', 'factor']:.3f} kg CO2e/kWh (direct)",
         "0.366 kg CO2e/kWh (direct)", "dim_line.csv"),
        ("1", "Per loaf, Scopes 1+2", "P1 Per Loaf Value", f"{ref['kgCO2e per loaf (Scope 1+2)']:.2f} kg", "0.27 kg", S),
        ("1", "Diesel: ovens", "P1 Ovens Label", f"Ovens {f0(diesel_t * (1 - gen_share))} t ({1 - gen_share:.0%})",
         "Ovens 340 t (88%)", "dim_line.csv; load model 17,287.5 L (phase3_results.md)"),
        ("1", "Diesel: generator", "P1 Generator Label", f"Generator {f0(diesel_t * gen_share)} t ({gen_share:.0%})",
         "Generator 47 t (12%)", "dim_line.csv; load model 17,287.5 L (phase3_results.md)"),
        ("1", "Per loaf by month, highest", 'FORMAT(MAXX(VALUES(dim_month[month]), [Scope 1+2 kg per loaf]), "0.000")',
         f"{s12m.max():.3f}", "0.298", D),
        ("1", "Per loaf by month, lowest", 'FORMAT(MINX(VALUES(dim_month[month]), [Scope 1+2 kg per loaf]), "0.000")',
         f"{s12m.min():.3f}", "0.255", D),
        # page 2
        ("2", "Scope 3", "P2 S3 Value", f"{f0(ref['Scope 3'])} t", "1,325 t", S),
        ("2", "Scope 3 sub", "P2 S3 Sub", f"{ref['Scope 3'] / tot:.0%} of the total", "72% of the total", S),
        ("2", "Purchased goods", "P2 PG Value", f"{f0(cat['Cat. 1 Purchased goods'])} t", "1,150 t", D),
        ("2", "Purchased goods sub", "P2 PG Sub", f"{cat['Cat. 1 Purchased goods'] / ref['Scope 3']:.0%} of Scope 3",
         "87% of Scope 3", f"{D}; {S}"),
        ("2", "Flour per loaf", "P2 Flour Value",
         f"{fl[fl.source == 'Wheat flour'].tCO2e.sum() * 1000 / m.loaves.sum():.2f} kg", "0.33 kg", D),
        ("2", "Categories screened", "P2 Cats Value", "15 of 15", "15 of 15", "inventory_plan.md"),
        ("2", "Categories sub", "P2 Cats Sub", f"{cat.size} included · 2 excluded below 1% or zero",
         "7 included · 2 excluded below 1% or zero", D),
        # page 3
        ("3", "Total in text", "P3 Total Text", f"{f0(tot)} t", "1,828 t", S),
    ]
    for s, mock in (("Scope 1", "417–444 t"), ("Scope 2", "63–88 t"), ("Scope 3", "1,235–1,928 t"),
                    ("Total", "1,741–2,434 t")):
        rows.append(("3", f"95% range, {s}",
                     f'CALCULATE(FORMAT(MAX(fact_uncertainty[p2.5]), "#,0") & "–" & FORMAT(MAX(fact_uncertainty[p97.5]), "#,0") & " t", fact_uncertainty[item] = "{s}")',
                     f"{f0(un.loc[s, 'p2.5'])}–{f0(un.loc[s, 'p97.5'])} t", mock, U))
    dqs = d.groupby("scope").dq_mean.mean()
    for s, mock in (("Scope 1", "1.6"), ("Scope 2", "2.0"), ("Scope 3", "2.4")):
        rows.append(("3", f"Mean data quality, {s}", f'CALCULATE(FORMAT([DQ Mean by Scope], "0.0"), dim_line[scope] = "{s}")',
                     f"{round(dqs[s], 2):.1f}", mock, "dim_line.csv"))
    rows += [
        # page 4
        ("4", "Emissions avoided", "P4 Avoided Value", f"{f0(ab.tCO2e_avoided.sum())} t", "284 t", f"{A}; {T}"),
        ("4", "Avoided sub", "P4 Avoided Sub", f"a year · {tg['options_all_scopes_cut_t'] / tot:.0%} of the total",
         "a year · 16% of the total", f"{T}; {S}"),
        ("4", "Net saving", "P4 Saving Value", f"₦{f0(-ab.annual_cost_ngn_m.sum())}m", "₦101m", A),
        ("4", "Upfront cost", "P4 Upfront Value", f"≈ ₦{f0(upfront)}m", "≈ ₦95m",
         "capex column of fact_abatement (₦42m) + solar ₦10.5m/yr ÷ CRF(15%, 10 yr) 0.1993 = ₦52.7m "
         "(phase4_reduction.md, section 2)"),
        ("4", "Options that save money", "P4 Count Value", f"{(ab.ngn_per_tCO2e < 0).sum()} of {len(ab)}", "7 of 9", A),
        ("4", "Pathway start", '"2025: " & FORMAT([Target Base t], "#,0") & " t"',
         f"2025: {f0(tg['base_2025_scope12_t'])} t", "2025: 503 t", T),
        ("4", "Pathway target", '"Target " & FORMAT([Target 2030 t], "#,0") & " t"',
         f"Target {f0(tg['target_2030_scope12_t'])} t", "Target 397 t", T),
        ("4", "Pathway with options", '"With options " & FORMAT([With Options 2030 t], "#,0") & " t"',
         f"With options {f0(ach)} t", "With options 358 t", T),
        ("4", "Headroom", "P4 Headroom", f"Headroom {f0(tg['target_2030_scope12_t'] - ach)} t", "Headroom 39 t", T),
        ("4", "Lever: ovens", "P4 Ovens Tile",
         f"{f0(ab[ab.option.str.startswith('Oven')].tCO2e_avoided.sum())} t", "129 t", A),
        ("4", "Lever: solar", "P4 Solar Tile",
         f"{f0(ab[ab.option.str.startswith('Solar')].tCO2e_avoided.sum())} t", "58 t", A),
        ("4", "Lever: flour", "P4 Flour Tile", f"{f0(grp['Wheat flour'])} t", "625 t", D),
        ("4", "Generator share of diesel", "P4 Generator Share", f"{gen_share:.0%}", "12%", "phase3_results.md"),
        ("4", "Flour share", "P4 Flour Share", f"{grp['Wheat flour'] / tot:.0%}", "34%", D),
    ]
    # chart values: every bar label
    share = lambda v: "<1%" if v / tot < 0.005 else f"{v / tot:.0%}"  # noqa: E731
    mock0 = {"Wheat flour": "625 (34%)", "Diesel, ovens and generator": "387 (21%)", "Sugar": "253 (14%)",
             "Margarine": "163 (9%)", "Fuel and grid upstream": "118 (6%)", "Grid electricity": "71 (4%)",
             "Yeast": "67 (4%)", "Vehicle fuel": "38 (2%)", "Bread bags": "34 (2%)", "Bread waste": "24 (1%)",
             "Commuting and travel": "21 (1%)", "Supplier transport": "13 (1%)", "Salt": "9 (<1%)",
             "Refrigerant leaks": "7 (<1%)"}
    for g, v in grp.sort_values(ascending=False).items():
        rows.append(("0", f"Bar: {g}",
                     f'CALCULATE(FORMAT([Total tCO2e], "#,0") & " (" & IF([Share of Total] < 0.005, "<1%", FORMAT([Share of Total], "0%")) & ")", dim_line[source_group] = "{g}")',
                     f"{f0(v)} ({share(v)})", mock0.get(g, "-"), D))
    fmt_t = lambda v: f"{v:,.1f}" if abs(v) < 10 else f"{v:,.0f}"  # noqa: E731
    mock2 = {"Cat. 1 Purchased goods": "1,150", "Cat. 3 Fuel and energy": "118", "Cat. 5 Waste": "24",
             "Cat. 7 Commuting": "20", "Cat. 4 Upstream transport": "13", "Cat. 6 Business travel": "0.9",
             "Cat. 12 End of life": "0.1"}
    for c, v in cat.sort_values(ascending=False).items():
        rows.append(("2", f"Bar: {c}", f'CALCULATE(IF(ABS([Total tCO2e]) < 10, FORMAT([Total tCO2e], "#,0.0"), FORMAT([Total tCO2e], "#,0")), dim_line[category] = "{c}")',
                     fmt_t(v), mock2.get(c, "-"), D))
    ing = fl[fl.category == "Cat. 1 Purchased goods"].groupby("source").tCO2e.sum()
    mock2b = {"Wheat flour": "625", "Sugar": "253", "Margarine": "163", "Fresh yeast (proxy factor)": "67",
              "LDPE bread bags": "33", "Salt": "8.7"}
    for c, v in ing.sort_values(ascending=False).items():
        rows.append(("2", f"Bar: {c}", f'CALCULATE(IF(ABS([Total tCO2e]) < 10, FORMAT([Total tCO2e], "#,0.0"), FORMAT([Total tCO2e], "#,0")), dim_line[source] = "{c}")',
                     fmt_t(v), mock2b.get(c, "-"), D))
    mock4 = {"Thinner bread bags": ("-1,009k", "6"), "Less unsold bread": ("-702k", "25"),
             "Oven efficiency": ("-395k", "42"), "Less sugar in recipe": ("-367k", "51"),
             "Ovens: diesel to LPG": ("-345k", "87"), "Solar for generator": ("-288k", "57"),
             "Route planning": ("-279k", "3"), "Refrigerant leak checks": ("+86k", "3"),
             "Electric tricycles": ("+395k", "10")}
    short = dict(zip(ab.option, ab.option.map(lambda o: __import__("build_pbip").SHORT_OPTION[o])))
    for r in ab.sort_values("ngn_per_tCO2e").itertuples():
        s = short[r.option]
        rows.append(("4", f"Bar: {s}",
                     f'CALCULATE(FORMAT([Cost per t], "+#,0,k;-#,0,k") & " | " & FORMAT(SUM(fact_abatement[tCO2e_avoided]), "0"), fact_abatement[option_short] = "{s}")',
                     f"{r.ngn_per_tCO2e / 1000:+,.0f}k | {r.tCO2e_avoided:.0f}", " | ".join(mock4[s]), A))
    return rows


MOCKUP_ERRATA = {
    "Lever: solar": "the mockup tile shows \"58 t\", a literal typed into `src/mockups.py` (Biggest lever card) and "
                    "`docs/phase4_reduction.md` (finding 2). The data (`fact_abatement.csv`, solar option) is "
                    "57.47 t, which rounds to 57 t; the same mockup's own bar label for this option says 57. The "
                    "dashboard shows the data value, 57 t.",
}


def check(p: PBI) -> bool:
    rows = expected()
    exprs = []
    for k, (_, _, m, *_r) in enumerate(rows):
        e = f"[{m}]" if not any(ch in m for ch in "([\"") else m
        exprs.append(f'"c{k}", {e}')
    got = {}
    for i in range(0, len(exprs), 30):
        r = p.dax("EVALUATE ROW(" + ", ".join(exprs[i:i + 30]) + ")")[0]
        got.update(r)
    ok_all, table = True, []
    for k, (page, item, m, exp, mock, src) in enumerate(rows):
        v = str(got.get(f"c{k}", "")).replace("k | ", "k | ")
        v = v.replace(" ", "")
        ok = v == exp and (mock == "-" or v == mock)
        if not ok and v == exp and item in MOCKUP_ERRATA:   # data agrees; the mockup has a hard-coded typo
            table.append((page, item, v, exp, mock, src, "OK vs data; mockup differs (note 1)"))
            continue
        ok_all &= ok
        table.append((page, item, v, exp, mock, src, "OK" if ok else "MISMATCH"))
    lines = [
        "# Dashboard KPI check",
        "",
        f"Run {date.today().isoformat()} by `python powerbi/apply_model.py --check-only` against the open "
        "`powerbi/KokoBakeryGHG.pbip` model (Power BI Modeling MCP).",
        "",
        "Each number shown on the five pages is evaluated as a DAX measure in the model and compared with an "
        "independent pandas recomputation from the source file (`outputs/summary.csv` = `kpi_reference.csv`, "
        "`outputs/target.csv`, `outputs/uncertainty.csv` = `fact_uncertainty.csv`, and `data/powerbi/` for chart "
        "values) and with the text on the approved mockup (`figures/mockups/`, design v3). OK = all three agree.",
        "",
        "| Page | Item | Dashboard (DAX) | Recomputed (pandas) | Mockup | Source | Result |",
        "|---|---|---|---|---|---|---|",
    ] + [f"| {a} | {b} | {c} | {d_} | {e} | {f_} | {g} |" for a, b, c, d_, e, f_, g in table] + [
        "",
        f"**{sum(t[-1] == 'OK' for t in table)} of {len(table)} checks OK; "
        f"{sum(t[-1].startswith('OK vs data') for t in table)} agree with the data but not with a mockup literal "
        f"(note 1); {sum(t[-1] == 'MISMATCH' for t in table)} mismatches.**",
        "",
        *[f"Note 1 ({k}): {v}" for k, v in MOCKUP_ERRATA.items()],
        "",
        "Chart labels: Page 4 bar labels show ₦ thousand per tCO2e (rounded) and the tCO2e avoided in the right-hand "
        "column. Page 2 bar labels use one decimal below 10 t. Shares below 0.5% show as <1%.",
        "",
    ]
    (ROOT / "docs" / "dashboard_check.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    w = max(len(t[1]) for t in table)
    for t in table:
        print(f"[{t[-1][:8]:8}] p{t[0]} {t[1]:<{w}}  {t[2]}" + ("" if t[-1] == "OK" else f"   expected {t[3]!r} mockup {t[4]!r}"))
    print(f"\n{sum(t[-1] == 'OK' for t in table)}/{len(table)} checks OK -> docs/dashboard_check.md")
    return ok_all


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = PBI()
    try:
        if "--check-only" not in sys.argv:
            if "--no-refresh" not in sys.argv:
                refresh(p)
            apply(p)
        good = check(p)
    finally:
        p.close()
    sys.exit(0 if good else 1)
