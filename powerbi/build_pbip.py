"""Write the Power BI Project powerbi/KokoBakeryGHG.pbip: TMDL semantic model, PBIR report shell, theme.

Data: the CSVs in data/powerbi/ (written by src/export_powerbi.py) are loaded through one Power Query text
parameter, ProjectFolder. Power Query cannot resolve paths relative to the .pbip file, so ProjectFolder
holds the absolute path of this repository (with a trailing backslash) and every table reads
ProjectFolder & "data\\powerbi\\<table>.csv". On another machine change only ProjectFolder
(Transform data > Edit parameters) and refresh, or re-run this script there.

Three small static tables are added: benchmark (Agribalyse 3.2 French bread, docs/factor_register.md), diesel_split (load-model generator litres, docs/phase3_results.md) and
factor_ranges (published factor ranges for page 2, docs/dashboard_spec.md). Measures are added afterwards
by apply_model.py through the Power BI Modeling MCP; existing measures are kept unless --fresh.
Run with Power BI Desktop closed.  Usage: python powerbi/build_pbip.py [--fresh]
"""
from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data" / "powerbi"
NAME = "KokoBakeryGHG"
SM = HERE / f"{NAME}.SemanticModel"
RP = HERE / f"{NAME}.Report"
THEME_SRC = HERE / "theme" / "koko.json"
THEME_NAME = "koko.json"
# Power BI Desktop's base theme, as saved by Desktop 2.153 in the nigeria-hidden-power-plant project
BASE_THEME = Path(r"C:/Users/badmu/Downloads/nigeria-hidden-power-plant/powerbi/report/HiddenPowerPlant.Report/"
                  r"StaticResources/SharedResources/BaseThemes/CY26SU04.json")

CSV_TABLES = ["fact_emissions_monthly", "dim_line", "dim_month", "fact_uncertainty", "fact_abatement",
              "fact_target_path", "kpi_reference", "kpi_target"]
# kpi_target is outputs/target.csv: the Scope 1+2 cut of the costed options (options_scope12_cut_t) exists only there
CSV_PATH = {t: ("data", "powerbi", f"{t}.csv") for t in CSV_TABLES} | {"kpi_target": ("outputs", "target.csv")}
STATIC_TABLES = ["diesel_split", "factor_ranges", "benchmark"]
TABLES = CSV_TABLES + STATIC_TABLES
FORCE_TEXT = {"month", "line", "scope"}            # keys and codes that look numeric
RENAME = {"kpi_reference": {"Unnamed: 0": "item"}, "kpi_target": {"Unnamed: 0": "item"}}
# M expressions of the old column names. outputs/target.csv has an empty first header (pandas reads it as
# "Unnamed: 0"); Power Query gives it no usable name, so that column is renamed by position.
M_RENAME = {"kpi_reference": {'"Unnamed: 0"': "item"}, "kpi_target": {"Table.ColumnNames(Promoted){0}": "item"}}
RELATIONSHIPS = [("fact_emissions_monthly", "line", "dim_line", "line"),
                 ("fact_emissions_monthly", "month", "dim_month", "month")]
SORT_BY = {("dim_month", "month_name"): "month", ("dim_line", "source"): "line"}

# Display columns added in Power Query (labels as on the approved mockups; no numbers change)
SHORT_OPTION = {
    "Thinner bread bags (6 g to 5 g)": "Thinner bread bags", "Cut unsold bread from 3% to 2%": "Less unsold bread",
    "Oven efficiency (scheduling, burner tuning)": "Oven efficiency",
    "Recipe: sugar from 10% to 8% of flour": "Less sugar in recipe",
    "Oven fuel switch: diesel to LPG": "Ovens: diesel to LPG",
    "Solar + battery to replace the generator": "Solar for generator",
    "Delivery route planning": "Route planning", "Refrigerant leak checks": "Refrigerant leak checks",
    "Electric tricycles (6)": "Electric tricycles"}
EXTRA_M = {
    "dim_line": [
        ('chip', '"S" & Text.End([scope], 1)', "type text"),
        ('source_dq', 'Text.Start(Text.Replace(Text.Replace([source], " (lifecycle minus direct)", ""), '
                      '" (provisional)", " (prov.)"), 38)', "type text"),
        ('source_pg', 'Text.Replace([source], " (proxy factor)", " (proxy)")', "type text"),
    ],
    "fact_abatement": [
        ('option_short', "Record.FieldOrDefault(Labels, [option], [option])", "type text"),
    ],
}

LF = "\n"


def gid() -> str:
    return str(uuid.uuid4())


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def q(name: str) -> str:
    """TMDL object name, quoted when needed."""
    return name if name.replace("_", "").isalnum() and not name[0].isdigit() else "'" + name.replace("'", "''") + "'"


def col_type(name: str, s: pd.Series) -> tuple[str, str, str | None]:
    """(TMDL dataType, M type, formatString)."""
    if name in FORCE_TEXT:
        return "string", "type text", None
    if name == "month_start":
        return "dateTime", "type date", "Short Date"
    if pd.api.types.is_integer_dtype(s):
        return "int64", "Int64.Type", "0"
    if pd.api.types.is_float_dtype(s):
        return "double", "type number", None
    return "string", "type text", None


def column_block(name: str, dt: str, fmt: str | None) -> list[str]:
    lines = [f"\tcolumn {q(name)}", f"\t\tdataType: {dt}"]
    if fmt:
        lines.append(f"\t\tformatString: {fmt}")
    lines += [f"\t\tlineageTag: {gid()}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {name}", "",
              "\t\tannotation SummarizationSetBy = User", ""]
    return lines


def partition(t: str, m: list[str]) -> list[str]:
    return [f"\tpartition {t} = m", "\t\tmode: import", "\t\tsource ="] + [f"\t\t\t\t{x}" for x in m] + \
        ["", "\tannotation PBI_ResultType = Table", ""]


def csv_table(t: str) -> str:
    path = ROOT.joinpath(*CSV_PATH[t])
    df = pd.read_csv(path, dtype={c: str for c in FORCE_TEXT})
    df = df.rename(columns=RENAME.get(t, {}))
    raw_cols = list(pd.read_csv(path, nrows=0).columns)
    lines = [f"table {t}", f"\tlineageTag: {gid()}", ""]
    mtypes = []
    for c in df.columns:
        dt, mt, fmt = col_type(c, df[c])
        mtypes.append(f'{{"{c}", {mt}}}')
        lines += column_block(c, dt, fmt)
    for c, _, mt in EXTRA_M.get(t, []):
        lines += column_block(c, "string", None)
    m = ["let"]
    if t == "fact_abatement":
        rec = ", ".join(f'#"{k}" = "{v}"' for k, v in SHORT_OPTION.items())
        m.append(f"    Labels = [{rec}],")
    rel = "\\".join(CSV_PATH[t])
    m += [f'    Source = Csv.Document(File.Contents(ProjectFolder & "{rel}"), '
          f'[Delimiter=",", Columns={len(raw_cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
          '    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),']
    step = "Promoted"
    if t in RENAME:
        ren = ", ".join(f'{{{a}, "{b}"}}' for a, b in M_RENAME[t].items())
        m.append(f"    Renamed = Table.RenameColumns({step}, {{{ren}}}),")
        step = "Renamed"
    m.append(f'    Typed = Table.TransformColumnTypes({step}, {{{", ".join(mtypes)}}}, "en-US"),')
    step = "Typed"
    for i, (c, expr, mt) in enumerate(EXTRA_M.get(t, [])):
        m.append(f'    Added{i} = Table.AddColumn({step}, "{c}", each {expr}, {mt}),')
        step = f"Added{i}"
    m[-1] = m[-1].rstrip(",")
    m += ["in", f"    {step}"]
    return LF.join(lines + partition(t, m))


def static_table(t: str, cols: list[tuple[str, str]], rows: list[tuple], doc: str) -> str:
    lines = [f"/// {doc}", f"table {t}", f"\tlineageTag: {gid()}", ""]
    for c, kind in cols:
        lines += column_block(c, {"text": "string", "number": "double", "int": "int64"}[kind], None)
    mt = {"text": "type text", "number": "type number", "int": "Int64.Type"}
    def lit(v):
        return "null" if v is None else (f'"{v}"' if isinstance(v, str) else repr(v))
    body = ", ".join("{" + ", ".join(lit(v) for v in r) + "}" for r in rows)
    names = ", ".join(f'"{c}"' for c, _ in cols)
    types = ", ".join(f'{{"{c}", {mt[k]}}}' for c, k in cols)
    m = ["let",
         f"    Source = #table({{{names}}}, {{{body}}}),",
         f"    Typed = Table.TransformColumnTypes(Source, {{{types}}})",
         "in", "    Typed"]
    return LF.join(lines + partition(t, m))


DIESEL_SPLIT = static_table(
    "diesel_split", [("part", "text"), ("load_model_litres", "number"), ("sort", "int")],
    [("Ovens", None, 1), ("Generator", 17287.5, 2)],
    "Load-model split of stationary diesel (docs/phase3_results.md, section 2; src/reduction.py): the generator "
    "used 17,287.5 L; the ovens used the rest of line 1.1.")
FACTOR_RANGES = static_table(
    "factor_ranges", [("ingredient", "text"), ("line", "text"), ("low", "number"), ("high", "number"),
                      ("sort", "int")],
    [("Wheat flour", "3.1a", 0.79, 1.57, 1), ("Sugar", "3.1b", 0.75, 3.2, 2), ("Margarine", "3.1c", 2.0, 6.65, 3),
     ("Fresh yeast (proxy)", "3.1d", 0.5, 3.0, 4)],
    "Published ranges of ingredient factors, kg CO2e/kg (docs/dashboard_spec.md, page 2). The value used is "
    "dim_line[factor] for the same line.")

BENCHMARK = static_table(
    "benchmark", [("label", "text"), ("kg_co2e_per_kg", "number"), ("sort", "int")],
    [("Kòkò Bakery (Nigeria)", None, 1), ("French sliced bread", 1.55, 2)],
    "Page 0 benchmark: Agribalyse 3.2 sliced white bread, France, 1.55 kg CO2e/kg (docs/factor_register.md, "
    "docs/phase3_results.md). Kòkò's value is a measure (all scopes per kg of bread).")

MEASURES_SHELL = """/// Holds the model's measures. No data.
table _Measures
\tlineageTag: {tag}

\tcolumn _
\t\tisHidden
\t\tlineageTag: {tag2}
\t\tisNameInferred
\t\tsourceColumn: [_]

\tpartition _Measures = calculated
\t\tmode: import
\t\tsource = ROW("_", BLANK())

\tannotation PBI_Id = {tag3}
"""


def platform(kind: str) -> str:
    return json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": kind, "displayName": NAME},
        "config": {"version": "2.0", "logicalId": gid()}}, indent=2)


def add_sort_by(text: str, col: str, by: str) -> str:
    anchor = f"\tcolumn {q(col)}\n\t\tdataType: string\n"
    assert anchor in text, col
    return text.replace(anchor, anchor + f"\t\tsortByColumn: {q(by)}\n", 1)


def main(fresh: bool) -> None:
    folder = str(ROOT).replace("/", "\\").rstrip("\\") + "\\"
    defn = SM / "definition"
    old = defn / "tables" / "_Measures.tmdl"
    keep_measures = old.read_text(encoding="utf-8") if old.exists() and not fresh else None

    write(HERE / f"{NAME}.pbip", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True}}, indent=2))

    # ---- semantic model
    if not (SM / ".platform").exists():
        write(SM / ".platform", platform("SemanticModel"))
    write(SM / "definition.pbism", json.dumps({"version": "4.2", "settings": {}}, indent=2))
    write(defn / "database.tmdl", "database\n\tcompatibilityLevel: 1601\n\n")
    write(defn / "cultures" / "en-US.tmdl", "cultureInfo en-US\n\n")
    write(defn / "expressions.tmdl", LF.join([
        "/// Absolute path of the koko-bakery-ghg-inventory folder, with a trailing backslash. Every table reads "
        "ProjectFolder & \"data\\powerbi\\<table>.csv\". The only value to change on another machine.",
        f'expression ProjectFolder = "{folder}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        f"\tlineageTag: {gid()}", "", "\tannotation PBI_ResultType = Text", ""]))
    write(defn / "model.tmdl", LF.join([
        "model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: en-GB", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
        f"annotation PBI_QueryOrder = {json.dumps(['ProjectFolder'] + TABLES)}", "",
        'annotation PBI_ProTooling = ["MCP-PBIModeling","DevMode"]', ""]
        + [f"ref table {t}" for t in TABLES + ["_Measures"]] + ["", "ref cultureInfo en-US", ""]))
    texts = {t: csv_table(t) for t in CSV_TABLES}
    texts["diesel_split"], texts["factor_ranges"], texts["benchmark"] = DIESEL_SPLIT, FACTOR_RANGES, BENCHMARK
    for (t, c), by in SORT_BY.items():
        texts[t] = add_sort_by(texts[t], c, by)
    for t, text in texts.items():
        write(defn / "tables" / f"{t}.tmdl", text)
    write(defn / "tables" / "_Measures.tmdl", keep_measures or MEASURES_SHELL.format(tag=gid(), tag2=gid(), tag3=gid()))
    write(defn / "relationships.tmdl", LF.join(
        [LF.join([f"relationship {gid()}", f"\tfromColumn: {f}.{fc}", f"\ttoColumn: {t}.{tc}", ""])
         for f, fc, t, tc in RELATIONSHIPS]))

    # ---- report shell (pages are written by build_pages.py)
    if not (RP / ".platform").exists():
        write(RP / ".platform", platform("Report"))
    write(RP / "definition.pbir", json.dumps(
        {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}}, indent=2))
    rd = RP / "definition"
    write(rd / "version.json", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0"}, indent=2))
    imp = {"visual": "2.8.0", "report": "3.2.0", "page": "2.3.1"}
    rj = rd / "report.json"
    items = []
    if rj.exists():   # keep image resources registered by build_pages.py
        old_rep = json.loads(rj.read_text(encoding="utf-8"))
        items = [i for p in old_rep.get("resourcePackages", []) if p["name"] == "RegisteredResources"
                 for i in p["items"] if i["name"] != THEME_NAME]
    write(rj, json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.2.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY26SU04", "reportVersionAtImport": imp, "type": "SharedResources"},
            "customTheme": {"name": THEME_NAME, "reportVersionAtImport": imp, "type": "RegisteredResources"}},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY26SU04", "path": "BaseThemes/CY26SU04.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": THEME_NAME, "path": THEME_NAME, "type": "CustomTheme"}] + items}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}}, indent=2))
    base = RP / "StaticResources" / "SharedResources" / "BaseThemes" / "CY26SU04.json"
    if not base.exists():
        base.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BASE_THEME, base)
    res = RP / "StaticResources" / "RegisteredResources"
    res.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(THEME_SRC, res / THEME_NAME)
    pages = rd / "pages"
    if not (pages / "pages.json").exists():
        pid = "p0_overview"
        write(pages / "pages.json", json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [pid], "activePageName": pid}, indent=2))
        write(pages / pid / "page.json", json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": pid, "displayName": "Overview", "displayOption": "FitToPage", "height": 720, "width": 1280},
            indent=2))
    print("PBIP written:", HERE / f"{NAME}.pbip")


if __name__ == "__main__":
    main("--fresh" in sys.argv)
