"""Write the 5 report pages (PBIR JSON) of the Kòkò Bakery dashboard to match the approved mockups
(figures/mockups/page0-4.png, design v3; docs/dashboard_spec.md).

Positions and sizes are the mockup's own element boxes (powerbi/layout/<page>.json, CSS px at 1280 x 720,
extracted by powerbi/extract_layout.py). Every number on a page is a DAX measure (powerbi/model_spec.py); static
text is the mockup's wording. Font sizes: Power BI pt = CSS px x 0.75; text widths are measured with the
Segoe UI fonts installed with Windows, so text that follows a measure starts where the measure text ends.

Run with Power BI Desktop closed:  python powerbi/build_pages.py
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPORT = HERE / "KokoBakeryGHG.Report"
MODEL_DEF = HERE / "KokoBakeryGHG.SemanticModel" / "definition"
RES = REPORT / "StaticResources" / "RegisteredResources"
STAGING = HERE / "pbir_staging" / "definition"
PAGES_DIR = STAGING / "pages"
DATA = ROOT / "data" / "powerbi"

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
PAGE_SCHEMA = f"{SCHEMA}/page/2.1.0/schema.json"
PAGES_SCHEMA = f"{SCHEMA}/pagesMetadata/1.0.0/schema.json"
VC_SCHEMA = f"{SCHEMA}/visualContainer/2.8.0/schema.json"

# ---------------- design tokens (docs/dashboard_spec.md section 1; src/mockups.py) ----------------
W, H = 1280, 720
BG, CARD, BORDER = "#F2F4F7", "#FFFFFF", "#E8ECF1"
NAVY, INK, MUTED, AMBER, DAMBER, SLATE, TEAL = "#0F1B2D", "#0F172A", "#64748B", "#F59E0B", "#B45309", "#475569", "#0D9488"
LIGHT, GRID, GREY4 = "#CBD5E1", "#E2E8F0", "#94A3B8"
TINT = {SLATE: "#EEF1F5", TEAL: "#E6F6F4", DAMBER: "#FEF3E2", AMBER: "#FEF3E2", INK: "#EEF1F5"}
ICON_COL = {INK: NAVY}          # KPI icons: ink values use a navy icon
CHIP = {"S1": ("#EEF1F5", SLATE), "S2": ("#DDF4F1", "#0F766E"), "S3": ("#FEF3E2", DAMBER)}
FONTS = {"r": "'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif",
         "s": "'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif",
         "b": "'Segoe UI Bold', wf_segoe-ui_bold, helvetica, arial, sans-serif"}
TTF = {"r": "segoeui.ttf", "s": "seguisb.ttf", "b": "segoeuib.ttf"}
NOTE = "Fictional company · synthetic data · methods and factors are real · no assurance claimed"
PAGES = [("p0_overview", "Overview", "home", "OVERVIEW", "Kòkò Bakery's carbon footprint, 2025",
          "Scopes 1, 2 and 3 · GHG Protocol Corporate Standard · operational control",
          "Sources: inventory_lines.csv; Agribalyse 3.2; GHG Protocol. Totals may not add due to rounding.", 699.0),
         ("p1_scope12", "Scopes 1 & 2", "flame", "SCOPES 1 & 2", "Scopes 1 and 2: the bakery's own fuel and power",
          "Monthly emissions from receipts and bills",
          "July electricity is an estimate (missing bill). Diesel use = purchases − 300 L rise in tank stock.", 704.3),
         ("p2_scope3", "Scope 3", "link", "SCOPE 3", "Scope 3: the value chain", "Ingredients drive the footprint",
          "Excluded: Cat. 9 downstream transport (about 8 t, 0.4%); Cat. 2 capital goods (none in 2025). "
          "Cat. 3 includes upstream grid emissions (amendment A2).", 699.0),
         ("p3_quality", "Data quality", "shield", "DATA QUALITY", "Data quality and uncertainty",
          "How far the numbers can be trusted",
          "Data-quality indicators follow the GHG Protocol Scope 3 Standard. Monte Carlo seed 2025.", 699.0),
         ("p4_reduction", "Reduction & target", "trend", "REDUCTION & TARGET", "Reduction options and the 2030 target",
          "Seven of nine options save money",
          "Costs annualised at a 15% real rate; indicative 2025 prices, not quotes. "
          "Target 1.5°C-aligned in rate, not SBTi-validated.", 699.0)]

# Power BI draws a text box's first line about this far right of / below the visual's top-left corner
# (calibrated on screenshots; see compare.py)
TX, TY = 4.0, 6.0


def pt(px: float) -> float:
    return round(px * 0.75, 2)


def weight(w) -> str:
    return "r" if int(w) < 550 else ("s" if int(w) < 700 else "b")


_font_cache: dict = {}


def tw(text: str, px: float, wt: str = "r") -> float:
    """Rendered width in CSS px of Segoe UI text (fonts installed with Windows)."""
    key = (wt, round(px * 4) / 4)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(TTF[wt], int(round(px * 8)))   # 8x for sub-pixel precision
    return _font_cache[key].getlength(text) / 8


def spaced(s: str) -> str:
    """Letter-spaced capitals (mockup: letter-spacing .14em) with thin spaces."""
    return " ".join(s)


# ---------------- expression helpers ----------------
def lit_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return f"{v}L"
    if isinstance(v, float):
        return f"{v}D"
    return "'" + str(v).replace("'", "''") + "'"


def lit(v):
    return {"expr": {"Literal": {"Value": lit_value(v)}}}


def color(h):
    return {"solid": {"color": lit(h)}}


def props(**kw):
    out = {}
    for k, v in kw.items():
        if isinstance(v, str) and v.startswith("#") and len(v) in (4, 7):
            out[k] = color(v)
        elif isinstance(v, dict):
            out[k] = v
        else:
            out[k] = lit(v)
    return out


def measure(name, source=None):
    ref = {"Source": source} if source else {"Entity": "_Measures"}
    return {"Measure": {"Expression": {"SourceRef": ref}, "Property": name}}


def mexpr(name):
    return {"expr": measure(name)}


def column(table, col):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}}


def proj(field, query_ref, display=None):
    p = {"field": field, "queryRef": query_ref, "nativeQueryRef": query_ref.split(".", 1)[1]}
    if display:
        p["displayName"] = display
    return p


def m_proj(name, display=None):
    return proj(measure(name), f"_Measures.{name}", display)


def c_proj(table, col, display=None):
    return proj(column(table, col), f"{table}.{col}", display)


def meta(name):
    return {"metadata": f"_Measures.{name}"}


def all_points(series=None):
    sel = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}
    if series:
        sel["metadata"] = f"_Measures.{series}"
    return sel


def fill_rule(m, series=None):
    """Bar colour from a measure that returns a hex colour (conditional formatting by field value)."""
    return {"properties": {"fill": {"solid": {"color": mexpr(m)}}}, "selector": all_points(series)}


def resource(item):
    return {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1,
                                             "ItemName": item}}}


def in_filter(name, table, col, values):
    return {"name": name, "field": column(table, col), "type": "Categorical",
            "filter": {"Version": 2, "From": [{"Name": "d", "Entity": table, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": col}}],
                           "Values": [[{"Literal": {"Value": lit_value(v)}}] for v in values]}}}]},
            "howCreated": "User"}


def top_n_filter(name, table, col, m, n):
    return {
        "name": name, "field": column(table, col), "type": "TopN",
        "filter": {"Version": 2, "From": [
            {"Name": "subquery", "Expression": {"Subquery": {"Query": {
                "Version": 2,
                "From": [{"Name": "d", "Entity": table, "Type": 0}, {"Name": "m", "Entity": "_Measures", "Type": 0}],
                "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": col}, "Name": "field"}],
                "OrderBy": [{"Direction": 2, "Expression": measure(m, source="m")}],
                "Top": n}}}, "Type": 2},
            {"Name": "d", "Entity": table, "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": col}}],
                "Table": {"SourceRef": {"Source": "subquery"}}}}}]},
        "howCreated": "User"}


# ---------------- containers ----------------
class Page:
    def __init__(self):
        self.v: list[dict] = []
        self._n: dict[str, int] = {}

    def name(self, base):
        k = self._n.get(base, 0)
        self._n[base] = k + 1
        return base if k == 0 else f"{base}{k}"

    floor = 0                      # index just above the latest card / background image

    def add(self, base, x, y, w, h, visual, filter_config=None, low=False):
        """low=True stacks the visual just above the latest card or background image (under the card's text):
        used for thin bars drawn as taller charts with masks."""
        h = min(h, H - y)          # text boxes are a little taller than their text; keep them on the canvas
        vc = {"$schema": VC_SCHEMA, "name": self.name(base),
              "position": {"x": round(x, 1), "y": round(y, 1), "z": 0, "height": round(h, 1), "width": round(w, 1),
                           "tabOrder": 0},
              "visual": visual}
        if filter_config:
            vc["filterConfig"] = {"filters": filter_config}
        if low:
            self.v.insert(self.floor, vc)
            self.floor += 1
        else:
            self.v.append(vc)
            if base in ("card", "heroBg", "insightBg"):
                self.floor = len(self.v)
        return vc


def chrome(bg=None, border=None, radius=0.0, shadow=False, pad=(0, 0, 0, 0)):
    out = {
        "background": [{"properties": props(show=bg is not None, color=bg or CARD, transparency=0.0)}],
        "border": [{"properties": props(show=border is not None, color=border or BORDER, radius=float(radius),
                                        width=1.0)}],
        "dropShadow": [{"properties": props(show=False)}],
        "visualHeader": [{"properties": props(show=False)}],
        "padding": [{"properties": props(top=float(pad[0]), bottom=float(pad[1]), left=float(pad[2]),
                                         right=float(pad[3]))}],
        "title": [{"properties": props(show=False)}],
        "subTitle": [{"properties": props(show=False)}],
    }
    if shadow:   # mockup: 0 6px 18px -6px rgba(15,23,42,.08)
        out["dropShadow"] = [{"properties": props(show=True, color=INK, transparency=93.0, position="Outer",
                                                  preset="Custom", shadowSpread=0.0, shadowBlur=10.0, angle=90.0,
                                                  shadowDistance=3.0)}]
    return out


def box(pg, x, y, w, h, bg, radius=0.0, border=None, shadow=False, base="box", low=False):
    """A filled rectangle (text box with a background and no text). Boxes under 24 px tall are svg images instead:
    a text box that short shows a scrollbar."""
    if h < 24 and border is None and not shadow:
        item = f"rect_{bg.lstrip('#').lower()}_{w:g}x{h:g}_r{radius:g}.svg".replace(".", "p", 0)
        if item not in _resources:
            (RES / item).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * 4:g}" height="{h * 4:g}" '
                                    f'viewBox="0 0 {w:g} {h:g}" preserveAspectRatio="none"><rect width="{w:g}" '
                                    f'height="{h:g}" rx="{radius:g}" fill="{bg}"/></svg>', encoding="utf-8")
            _resources.add(item)
        return image(pg, x, y, w, h, item, base=base, scaling="Fill", low=low)
    visual = {"visualType": "textbox",
              "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [
                  {"value": " ", "textStyle": {"fontSize": "1pt"}}]}]}}]},     # 1 pt: no scrollbar in short boxes
              "visualContainerObjects": chrome(bg, border, radius, shadow)}
    return pg.add(base, x, y, w, h, visual, low=low)


def card(pg, x, y, w, h):
    return box(pg, x, y, w, h, CARD, 12.0, BORDER, shadow=True, base="card")


def run(text, px, wt="r", col=INK):
    return {"value": text, "textStyle": {"fontFamily": FONTS[wt], "fontSize": f"{pt(px)}pt", "color": col}}


def text(pg, x, y, runs, w=None, lines=1, align="left", base="txt", lh=1.4):
    """Static text; (x, y) = top-left of the mockup's text line. runs: [(text, px, weight, colour), ...]."""
    px = max(r[1] for r in runs)
    width = w if w is not None else sum(tw(r[0], r[1], r[2]) for r in runs) + 8
    if align == "right":          # x is the right edge
        x = x - width
    elif align == "center":       # x is the centre
        x = x - width / 2
    paras = [{"textRuns": [run(t, p_, wt, c) for t, p_, wt, c in runs], "horizontalTextAlignment": align}]
    visual = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paras}}]},
              "visualContainerObjects": chrome()}
    return pg.add(base, x - TX, y - TY, width + 2 * TX, math.ceil(px * lh * lines) + 2 * TY, visual)


def mtext(pg, x, y, m, px, wt="r", col=INK, sample="", align="left", on=CARD, base="m", filters=None, w=None):
    """Measure text (multi-row card without labels). sample = the mockup's text, for the width."""
    width = w if w is not None else tw(sample, px, wt) + 10
    if align == "right":
        x = x - width + 10
    if callable(on):   # image background: use its colour under the text
        on = on(x + width / 2, y + px * 0.7)
    style = props(color=col, fontSize=pt(px), fontFamily=FONTS[wt])
    visual = {
        "visualType": "multiRowCard",
        "query": {"queryState": {"Values": {"projections": [m_proj(m)]}}},
        "objects": {
            "dataLabels": [{"properties": style}],
            "cardTitle": [{"properties": style}],
            "categoryLabels": [{"properties": props(show=False)}],
            "card": [{"properties": props(outline="None", barShow=False, barWeight=0.0, cardPadding=0.0,
                                          cardBackground=on)}],
        },
        "visualContainerObjects": chrome(),
    }
    return pg.add(base, x - TX, y - TY, width + 2 * TX, math.ceil(px * 1.4) + 2 * TY + 4, visual, filters)


def image(pg, x, y, w, h, item, base="img", scaling="Fit", low=False):
    visual = {"visualType": "image",
              "objects": {"general": [{"properties": {"imageUrl": resource(item)}}],
                          "imageScaling": [{"properties": props(imageScalingType=scaling)}]},
              "visualContainerObjects": chrome()}
    return pg.add(base, x, y, w, h, visual, low=low)


def flow(pg, x, y, items, base="flow", on=CARD):
    """Lay text pieces left to right like inline HTML. items: (kind, content, px, weight, colour, sample, gap_after)
    kind 't' = static text, 'm' = measure (content = measure name, sample = its mockup text), 'sw' = swatch box
    (content = colour, px = size). Returns the x after the last item."""
    for kind, content, px, wt, col, sample, gap in items:
        if kind == "t":
            text(pg, x, y, [(content, px, wt, col)], base=base)
            x += tw(content, px, wt)
        elif kind == "m":
            mtext(pg, x, y, content, px, wt, col, sample, on=on, base=base)
            x += tw(sample, px, wt)
        else:
            swatch(pg, x, y + (px * 1.3 - px) / 2 + 1, px, content)
            x += px
        x += gap
    return x


def paragraph(pg, x, y, w, tokens, px, line_h, base="para", on=CARD):
    """Wrapped paragraph mixing static runs and measure values, as in the mockups' text cards.
    tokens: (text_or_measure, weight, colour, sample or None). Static text on one line is one text box (with bold
    and regular runs); each measure is its own visual placed right after the text before it."""
    words = []          # (kind, content, wt, col, sample, width, trailing_space)
    for content, wt, col, sample in tokens:
        if sample is not None:
            words.append(("m", content, wt, col, sample, tw(sample, px, wt), False))
            continue
        parts = content.split(" ")
        for i, part in enumerate(parts):
            if part == "" and i not in (0, len(parts) - 1):
                continue
            words.append(("t", part, wt, col, None, tw(part, px, wt), i < len(parts) - 1))
    space = tw(" ", px, "r")
    lines, cur, cx = [], [], 0.0
    for wd in words:
        need = wd[5]
        if cur and cx + need > w and wd[1] != "":
            lines.append(cur)
            cur, cx = [], 0.0
        cur.append(wd)
        cx += need + (space if wd[6] else 0)
    lines.append(cur)
    for li, line in enumerate(lines):
        ly = y + li * line_h
        cx = x
        seg: list = []
        seg_x = cx

        def flush():
            nonlocal seg
            if seg:
                runs = []
                for k, (t_, wt_, col_, sp) in enumerate(seg):
                    s_ = t_ + (" " if sp and k < len(seg) - 1 else "")
                    if runs and runs[-1][2] == wt_ and runs[-1][3] == col_:
                        runs[-1] = (runs[-1][0] + s_, px, wt_, col_)
                    else:
                        runs.append((s_, px, wt_, col_))
                text(pg, seg_x, ly, runs, base=base)
                seg = []

        for kind, content, wt, col, sample, width, sp in line:
            if kind == "t":
                if not seg:
                    seg_x = cx
                seg.append((content, wt, col, sp))
                cx += width + (space if sp else 0)
            else:
                flush()
                mtext(pg, cx, ly, content, px, wt, col, sample, on=on, base=base)
                cx += width
        flush()


# ---------------- charts ----------------
MIN_SIDE = 66.0   # Power BI draws its placeholder icon instead of a chart whose plot is smaller (50 px fails,
                  # 66 px renders); padding does not help, the plot itself must be this big
OUTER_PAD = 0.1   # Power BI's category axis: row step = plot / (rows - inner padding + 2 x 0.1) (measured on screen)


def axis_off(**cat):
    return {"categoryAxis": [{"properties": props(show=False, showAxisTitle=False, **cat)}],
            "valueAxis": [{"properties": props(show=False, showAxisTitle=False, gridlineShow=False)}],
            "legend": [{"properties": props(show=False)}]}


def bar_chart(pg, x, y, w, h, cat, series, end, start=0.0, vtype="clusteredBarChart", fills=None, labels=None,
              padding=38.0, sort=None, tooltips=(), filters=None, base="bars", extra=None, low=False, rows=None):
    """Horizontal bars with hidden axes; the plot fills the box so rows line up with neighbouring charts.
    cat: (table, column); series: [measure, ...]; fills: [rule, ...]; labels: list of label property entries."""
    query = {"Category": {"projections": [c_proj(*cat)]},
             "Y": {"projections": [m_proj(s) for s in series]}}
    if sort and "Measure" in sort[0]:   # a sort measure must be in the query, or Power BI ignores the sort
        sm = sort[0]["Measure"]["Property"]
        if sm not in series and sm not in tooltips:
            tooltips = tuple(tooltips) + (sm,)
    if tooltips:
        query["Tooltips"] = {"projections": [m_proj(t) for t in tooltips]}
    qs = {"queryState": query}
    if sort:
        field, direction = sort
        qs["sortDefinition"] = {"sort": [{"field": field, "direction": direction}], "isDefaultSort": False}
    objects = axis_off(innerPadding=float(padding))
    objects["valueAxis"] = [{"properties": props(show=False, showAxisTitle=False, gridlineShow=False,
                                                 start=float(start), end=float(end))}]
    objects["dataPoint"] = fills or []
    objects["labels"] = labels or [{"properties": props(show=False)}]
    if extra:
        objects.update(extra)
    if w < MIN_SIDE:     # widen to the right; the axis end grows with it so the bars keep their pixel length
        end = start + (end - start) * MIN_SIDE / w
        objects["valueAxis"][0]["properties"]["end"] = lit(float(end))
        w = MIN_SIDE
    if rows:   # rows exactly h / rows apart, bars (1 - padding) of a row thick, as laid out in the mockup
        p, pi = h / rows, padding / 100
        y = y + p / 2 - OUTER_PAD * p - (1 - pi) * p / 2
        h = p * (rows - pi + 2 * OUTER_PAD)
    assert h >= MIN_SIDE or low, (base, "plot too short for Power BI; use thin_bar", h)
    visual = {"visualType": vtype, "query": qs, "objects": objects, "visualContainerObjects": chrome()}
    return pg.add(base, x, y, w, h, visual, filters, low=low)


def thin_bar(pg, x, y, w, h, cat, series, fills, under=CARD, filters=None, base="thin", start=0.0, end=1.0,
             vtype="hundredPercentStackedBarChart", mask=True, floor=None, ceil=None, pad=0.0):
    """A bar thinner than Power BI will draw: the chart is MIN_SIDE tall, centred on the bar, with no padding
    between bars, and two masks (the colour underneath, or slices of the background image) leave only the bar's
    own strip visible. Stacked just above the card so the card's text stays on top.
    under: colour, or (image item, image x, image y) for a generated background image.
    mask=False: no masks; the bar's inner padding makes it h thick (for neighbouring rows, whose masks would overlap)."""
    ch = MIN_SIDE
    cy = y + h / 2 - ch / 2
    if not mask:     # one row: bar = (1 - p) x plot height (measured: no outer padding with a single row)
        p = 1 - h / ch
        return bar_chart(pg, x, cy, w, ch, cat, series, end=end, start=start, vtype=vtype, padding=round(p * 100, 1),
                         fills=fills, filters=filters, base=base)
    bar_chart(pg, x, cy, w, ch, cat, series, end=end, start=start, vtype=vtype, padding=pad, fills=fills,
              filters=filters, base=base, low=True)
    bottom = min(cy + ch + 1, floor) if floor else cy + ch + 1     # floor: keep the mask inside the card
    top = max(cy - 1, ceil) if ceil else cy - 1
    for my, mh in ((top, y - top), (y + h, bottom - (y + h))):
        if isinstance(under, tuple):
            image(pg, x - 1, my, w + 2, mh, bg_slice(*under, x - 1, my, w + 2, mh), base="mask", scaling="Fill",
                  low=True)
        else:
            box(pg, x - 1, my, w + 2, mh, under, base="mask", low=True)


def label_props(px, wt="r", col=INK, pos="OutsideEnd", series=None, **kw):
    e = {"properties": props(show=True, color=col, fontSize=pt(px), fontFamily=FONTS[wt], labelPosition=pos,
                             labelDisplayUnits=1.0, **kw)}
    if series:
        e["selector"] = meta(series)
    return e


def only_labels(series, hidden, px, wt, col, pos):
    """Data labels on one series only: Power BI needs the global switch on, then hides the others per series."""
    return ([label_props(px, wt, col, pos), label_props(px, wt, col, pos, series)]
            + [{"properties": props(showSeries=False), "selector": meta(s)} for s in hidden])


def row_labels(pg, x, y, w, h, cat, px=11.5, wt="r", col=INK, sort=None, tooltips=(), filters=None, padding=10.0,
               rows=None):
    """Row names as data labels at the base of full-width invisible bars (left-aligned, same rows as the chart
    next to them)."""
    return bar_chart(pg, x, y, w, h, cat, ["Row Label"], end=1.0, padding=padding, sort=sort, tooltips=tooltips,
                     filters=filters, rows=rows, fills=[{"properties": {"fill": color(CARD)}}],
                     labels=[label_props(px, wt, col, "InsideBase")], base="rowLabels")


def share_bar(pg, x, y, w, share, rest, col, floor=None):
    """4 px share bar under a KPI value: 100% stacked bar, track #EEF1F5."""
    return thin_bar(pg, x, y, w, 4, ("kpi_reference", "item"), [share, rest],
                    fills=[{"properties": {"fill": color(col)}, "selector": meta(share)},
                           {"properties": {"fill": color("#EEF1F5")}, "selector": meta(rest)}],
                    filters=[in_filter("fOne", "kpi_reference", "item", ["Total"])], base="shareBar", floor=floor, pad=50.0)   # thinner bar: stays inside the card


def line_chart(pg, x, y, w, h, cat, series, start, end, styles, labels=None, error=None, sort=None, base="line",
               filters=None):
    """series: [(measure, colour)]; styles: [lineStyles entries]."""
    qs = {"queryState": {"Category": {"projections": [c_proj(*cat)]},
                         "Y": {"projections": [m_proj(s) for s, _ in series]}}}
    if sort:
        qs["sortDefinition"] = {"sort": [{"field": sort, "direction": "Ascending"}], "isDefaultSort": False}
    objects = axis_off()
    objects["valueAxis"] = [{"properties": props(show=False, showAxisTitle=False, gridlineShow=False,
                                                 start=float(start), end=float(end))}]
    objects["dataPoint"] = [{"properties": {"fill": color(c)}, "selector": meta(s)} for s, c in series]
    objects["lineStyles"] = styles
    objects["labels"] = labels or [{"properties": props(show=False)}]
    if error:
        objects["error"] = error
    if h < MIN_SIDE:     # grow upwards; the axis end grows with it so the line keeps its pixel position
        a = MIN_SIDE - h
        objects["valueAxis"][0]["properties"]["end"] = lit(float(end + a * (end - start) / h))
        y, h = y - a, MIN_SIDE
    assert w >= MIN_SIDE, (base, w)
    visual = {"visualType": "lineChart", "query": qs, "objects": objects, "visualContainerObjects": chrome()}
    return pg.add(base, x, y, w, h, visual, filters)


def error_band(series, upper, lower, col, transparency=88.0):
    """Shaded band between two measures on a line (Power BI error bars, shading only)."""
    return [{"properties": props(enabled=True, barShow=False, shadeShow=True, shadeMatchSeriesColor=False,
                                 shadeColor=col, shadeTransparency=float(transparency), markerShow=False,
                                 labelShow=False, tooltipShow=False), "selector": meta(series)},
            {"properties": {"errorRange": {"kind": "ErrorRange", "explicit": {
                "isRelative": lit(False), "lowerBound": mexpr(lower), "upperBound": mexpr(upper)}}},
             "selector": {"data": [{"dataViewWildcard": {"matchingOption": 0}}], **meta(series), "highlightMatching": 1}}]


def table(pg, x, y, w, h, cols, px=10.5, header=True, pad=5.0, filters=None, sort=None, base="table", values_wt="r",
          grid_col=CARD, grid_w=0.0, header_bold=True):
    """cols: [(kind, field, display, width, align, font colour, back-colour measure or None)]"""
    projs, widths, fmt, back = [], [], [], []
    for kind, field, disp, wd, al, fc, bc in cols:
        pr = c_proj(*field, disp) if kind == "c" else m_proj(field, disp)
        projs.append(pr)
        sel = {"metadata": pr["queryRef"]}
        widths.append({"properties": props(value=float(wd)), "selector": sel})
        f = {"alignment": lit(al)}
        if fc:
            f["fontColor"] = color(fc)
        fmt.append({"properties": f, "selector": sel})
        if bc:
            back.append({"properties": {"backColor": {"solid": {"color": mexpr(bc)}}},
                         "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": pr["queryRef"]}})
    qs = {"queryState": {"Values": {"projections": projs}}}
    if sort:
        qs["sortDefinition"] = {"sort": [{"field": sort, "direction": "Ascending"}], "isDefaultSort": False}
    visual = {
        "visualType": "tableEx", "query": qs,
        "objects": {
            "columnHeaders": [{"properties": props(fontColor=MUTED if header else CARD, backColor=CARD, fontSize=pt(px),
                                                   fontFamily=FONTS["s" if header_bold else "r"], wordWrap=False,
                                                   outline="None")}],
            "values": [{"properties": props(fontColor=INK, backColor=CARD, backColorSecondary=CARD,
                                            fontColorSecondary=INK, fontSize=pt(px), fontFamily=FONTS[values_wt],
                                            wordWrap=False, outline="None")}] + back,
            "grid": [{"properties": props(gridHorizontal=grid_w > 0, gridHorizontalColor=grid_col,
                                          gridHorizontalWeight=float(grid_w), gridVertical=grid_w > 0,
                                          gridVerticalColor=grid_col, gridVerticalWeight=float(grid_w),
                                          rowPadding=float(pad), outlineColor=CARD, outlineWeight=0.0,
                                          textSize=pt(px))}],
            "total": [{"properties": props(totals=False)}],
            "columnWidth": widths,
            "columnFormatting": fmt,
        },
        "visualContainerObjects": chrome(),
    }
    return pg.add(base, x, y, w, h, visual, filters)


# ---------------- generated images ----------------
def _icon_paths() -> dict:
    """ICON paths of the approved design, read from src/mockups.py without running it (running it re-renders
    the mockups)."""
    import ast
    tree = ast.parse((ROOT / "src" / "mockups.py").read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "ICON")
    return ast.literal_eval(node.value)


ICON_PATHS = _icon_paths()


def _svg_icon(name, col, sw=1.8):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
            f'stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ICON_PATHS[name]}"/></svg>')


_resources: set[str] = set()


def icon(pg, x, y, s, name, col, sw=1.8):
    item = f"ic_{name}_{col.lstrip('#').lower()}{'' if sw == 1.8 else '_' + str(sw).replace('.', '')}.svg"
    if item not in _resources:
        (RES / item).write_text(_svg_icon(name, col, sw), encoding="utf-8")
        _resources.add(item)
    return image(pg, x, y, s, s, item, base="icon")


def ring(pg, cx, cy, col):
    item = f"ring_{col.lstrip('#').lower()}.svg"
    if item not in _resources:
        (RES / item).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">'
                                f'<circle cx="7" cy="7" r="5" fill="#FFFFFF" stroke="{col}" stroke-width="2.5"/></svg>',
                                encoding="utf-8")
        _resources.add(item)
    return image(pg, cx - 7, cy - 7, 14, 14, item, base="ring")


def swatch(pg, x, y, s, col):
    """Legend square (an svg: text boxes this small render grey)."""
    item = f"sw_{col.lstrip('#').lower()}.svg"
    if item not in _resources:
        (RES / item).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">'
                                f'<rect width="20" height="20" rx="4.5" fill="{col}"/></svg>', encoding="utf-8")
        _resources.add(item)
    return image(pg, x, y, s, s, item, base="sw", scaling="Fill")


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def write_png_backgrounds():
    """Hero card (navy, soft amber glow top right) and the key-insight card (navy gradient), rounded corners."""
    s = 4
    # hero 402.4 x 123.3: radial glow centre (352.4, 30), rgba(245,158,11,.22) fading to 0 at 77 px
    w, h = 402, 123
    img = Image.new("RGBA", (w * s, h * s), _rgb(NAVY) + (255,))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy, r = 352.4 * s, 30 * s, 110 * s
    for k in range(200, 0, -1):
        t = k / 200
        a = max(0.0, 1 - t / 0.7) * 0.22 if t <= 0.7 else 0.0
        if a > 0:
            gd.ellipse([cx - r * t, cy - r * t, cx + r * t, cy + r * t], fill=_rgb(AMBER) + (int(a * 255),))
    glow = glow.filter(ImageFilter.GaussianBlur(6 * s))
    img = Image.alpha_composite(img, glow)
    _round(img, 12 * s).resize((w * 2, h * 2), Image.LANCZOS).save(RES / "hero_bg.png")
    # key insight 402.3 x 82.3: linear-gradient(135deg, #0F1B2D, #1B2B44)
    w, h = 402, 82
    img = Image.new("RGBA", (w * s, h * s))
    a0, a1 = _rgb(NAVY), _rgb("#1B2B44")
    px = img.load()
    for yy in range(h * s):
        for xx in range(0, w * s):
            t = (xx / (w * s) + yy / (h * s)) / 2
            px[xx, yy] = tuple(int(a0[i] + (a1[i] - a0[i]) * t) for i in range(3)) + (255,)
    _round(img, 12 * s).resize((w * 2, h * 2), Image.LANCZOS).save(RES / "insight_bg.png")
    _resources.update({"hero_bg.png", "insight_bg.png"})


def bg_slice(item, ox, oy, x, y, w, h):
    """Crop of a generated background image (placed at ox, oy; 2x pixels) for a mask at page box (x, y, w, h)."""
    img = Image.open(RES / item).convert("RGB")
    box_ = [round((x - ox) * 2), round((y - oy) * 2), round((x - ox + w) * 2), round((y - oy + h) * 2)]
    name = f"{Path(item).stem}_m{box_[0]}_{box_[1]}_{box_[2]}_{box_[3]}.png"
    img.crop(box_).save(RES / name)
    _resources.add(name)
    return name


def bg_at(item, ox, oy):
    """Colour of a generated background image (placed at ox, oy; 2x pixels) at a page position."""
    img = Image.open(RES / item).convert("RGB")

    def f(x, y):
        xx = min(img.width - 1, max(0, int((x - ox) * 2)))
        yy = min(img.height - 1, max(0, int((y - oy) * 2)))
        return "#%02X%02X%02X" % img.getpixel((xx, yy))
    return f


def _round(img, r):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], r, fill=255)
    img.putalpha(mask)
    return img


# ---------------- page furniture ----------------
SB_ACTIVE = "#2D2C29"          # rgba(245,158,11,.13) on navy
YR_BG, YR_BORDER = "#1B2638", "#222D3E"   # rgba(255,255,255,.05) / .08 on navy


def sidebar(pg, n):
    box(pg, 0, 0, 200, H, NAVY, base="sbBg")
    box(pg, 14, 20, 34, 34, AMBER, 9.0, base="sbMark")
    icon(pg, 21, 27, 20, "wheat", NAVY, 2)
    text(pg, 58, 21.5, [("Kòkò Bakery Ltd", 14.5, "b", "#FFFFFF")], base="sbTitle")
    text(pg, 58, 40.4, [("Fictional · Lagos", 10.5, "r", GREY4)], base="sbSub")
    for i, (name, label, ic, *_r) in enumerate(PAGES):
        y = 82 + 36 * i
        on = i == n
        if on:
            box(pg, 14, y, 172, 33, SB_ACTIVE, 8.0, base="sbActive")
            box(pg, 14, y, 3, 33, AMBER, 0.0, base="sbActiveBar")
        icon(pg, 24, y + 9, 15, ic, AMBER if on else GREY4)
        text(pg, 49, y + 9, [(label, 12.5, "s" if on else "r", "#FFFFFF" if on else LIGHT)], base="sbNavText")
        if not on:
            btn = {"visualType": "actionButton",
                   "objects": {"icon": [{"properties": props(show=False)}], "text": [{"properties": props(show=False)}],
                               "fill": [{"properties": props(show=False), "selector": {"id": s_}}
                                        for s_ in ("default", "hover", "press")],
                               "outline": [{"properties": props(show=False)}] + [
                                   {"properties": props(show=False), "selector": {"id": s_}}
                                   for s_ in ("default", "hover", "press")]},
                   "visualContainerObjects": {**chrome(), "visualLink": [{"properties": props(
                       show=True, type="PageNavigation", navigationSection=name)}]}}
            pg.add("sbNav", 14, y, 172, 33, btn)
    box(pg, 14, 590.5, 172, 72, YR_BG, 10.0, YR_BORDER, base="sbYear")
    text(pg, 27, 601.5, [("Inventory year 2025", 12, "b", "#FFFFFF")], base="sbYearT")
    text(pg, 27, 621.0, [("Base year 2025", 10, "r", GREY4)], base="sbYearT")
    text(pg, 27, 636.0, [("AR6 GWP-100 · op. control", 10, "r", GREY4)], base="sbYearT")
    text(pg, 14, 674.5, [("GHG Protocol · ISO 14064-1", 9.5, "r", MUTED)], base="sbFoot")
    text(pg, 14, 688.3, [("Built by Malik Badmus", 9.5, "r", MUTED)], base="sbFoot")


def header(pg, n):
    _, _, _, eyebrow, title, subtitle, foot, foot_y = PAGES[n]
    text(pg, 222, 13, [(spaced(eyebrow), 9.5, "b", DAMBER)], base="eyebrow")
    text(pg, 222, 25, [(title, 21, "b", INK)], base="title")
    text(pg, 222, 52, [(subtitle, 12, "r", MUTED)], base="subtitle")
    # fictional badge (right-aligned at x 1258, as in the mockup)
    bw = 11 + 13 + 6 + tw(NOTE, 10.5) + 11
    bx = 1258 - bw
    box(pg, bx, 44, bw, 23, "#FEF3C7", 11.5, "#FDE68A", base="badge")
    icon(pg, bx + 12, 49, 13, "shield", DAMBER)
    text(pg, bx + 31, 49, [(NOTE, 10.5, "r", "#92400E")], base="badgeText")
    # footer note
    text(pg, 222, foot_y, [(foot, 9.5, "r", MUTED)], base="footer")


def card_title(pg, x, y, title, em=""):
    runs = [(title, 12.5, "s", INK)] + ([(" " + em, 12.5, "r", MUTED)] if em else [])
    text(pg, x, y, runs, base="cardTitle")


def kpi(pg, x, y, w, h, label, ic, col, value_m, value_s, sub, sub_sample=None, pill=None, share=None):
    """KPI card: icon tile, label, optional share pill, value, sub-line, optional 4 px share bar.
    sub: measure name if sub_sample is given, else static text. pill: (measure, sample). share: (share, rest)."""
    card(pg, x, y, w, h)
    box(pg, x + 15, y + 12, 26, 26, TINT[col], 7.0, base="kpiTile")
    icon(pg, x + 20, y + 17, 16, ic, ICON_COL.get(col, col))
    text(pg, x + 49, y + 18, [(label, 11, "s", MUTED)], base="kpiLabel")
    if pill:
        pw = tw(pill[1], 10.5, "b") + 16
        px_ = x + w - 15 - pw
        box(pg, px_, y + 16.5, pw, 17, TINT[col], 8.5, base="kpiPill")
        mtext(pg, px_ + 8, y + 18.5, pill[0], 10.5, "b", col, pill[1], on=TINT[col], base="kpiPillT")
    mtext(pg, x + 15, y + 44, value_m, 27, "b", col, value_s, base="kpiValue")
    if sub_sample is not None:
        mtext(pg, x + 15, y + 75.3, sub, 10.5, "r", MUTED, sub_sample, base="kpiSub")
    else:
        text(pg, x + 15, y + 75.3, [(sub, 10.5, "r", MUTED)], base="kpiSub")
    if share:
        share_bar(pg, x + 15, y + 96.3, w - 30, share[0], share[1], NAVY if col == INK else col, floor=y + h - 1)


def month_axis(pg, xs, y, idx=(0, 3, 6, 9, 11)):
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for i in idx:
        text(pg, xs[i], y, [(names[i], 10, "r", MUTED)], align="center", base="monthLabel")


def spark(pg, sx, sy, w, h, vals, total_m, points_m, inner_m, col, lo, hi):
    """Sparkline as in the mockups (svg at sx, sy; points 8 px in from the sides, 14 px from the top, 20 px from
    the bottom): line, flat shaded area, ring markers with labels at the highest and lowest month."""
    n = len(vals)
    step = (w - 16) / (n - 1)
    cw = step * n                       # categorical axis: points at the middle of 12 equal slots
    x0 = sx + 8 - step / 2
    line_chart(pg, x0, sy + 14 - 2, cw, h - 34 + 4, ("dim_month", "month_name"),
               [(total_m, col), (points_m, col), (inner_m, "#FFFFFF")],
               start=lo - (hi - lo) * 2 / (h - 34), end=hi + (hi - lo) * 2 / (h - 34),
               styles=[{"properties": props(strokeWidth=2.0, showMarker=False, lineStyle="solid"),
                        "selector": meta(total_m)},
                       {"properties": props(strokeWidth=0.0, showMarker=True, markerShape="circle", markerSize=5.0),
                        "selector": meta(points_m)},
                       {"properties": props(strokeWidth=0.0, showMarker=True, markerShape="circle", markerSize=2.5),
                        "selector": meta(inner_m)}],
               labels=[label_props(10, "s", INK, "Above"),
                       {"properties": props(showSeries=False), "selector": meta(total_m)},
                       {"properties": props(showSeries=True), "selector": meta(points_m)},
                       {"properties": props(showSeries=False), "selector": meta(inner_m)}],
               error=error_band(total_m, total_m, "Zero", col, 90.0),
               sort=column("dim_month", "month"), base="spark")
    return [sx + 8 + i * step for i in range(n)]


# ---------------- data used for layout only (axis ends, row counts); every shown number is a measure ----------------
F = pd.read_csv(DATA / "fact_emissions_monthly.csv", dtype={"line": str})
D = pd.read_csv(DATA / "dim_line.csv", dtype={"line": str})
MO = pd.read_csv(DATA / "dim_month.csv")
FL = F.merge(D, on="line")
MONTHLY = FL.groupby("month").tCO2e.sum().reindex(MO.month).values
_U = pd.read_csv(DATA / "fact_uncertainty.csv").set_index("item")
UNC = [(_U.at[i, "p2.5"] / _U.at[i, "central"] - 1, _U.at[i, "p97.5"] / _U.at[i, "central"] - 1)
       for i in ("Scope 1", "Scope 2", "Scope 3", "Total")]   # whisker cap positions (layout of the current data)
S12M = (FL[FL.scope != "Scope 3"].groupby("month").tCO2e.sum().reindex(MO.month).values * 1000 / MO.loaves.values)


# ---------------- pages ----------------
def page0(pg):
    # hero
    image(pg, 222, 77, 402.4, 123.3, "hero_bg.png", base="heroBg", scaling="Fill")
    text(pg, 240, 88, [(spaced("TOTAL EMISSIONS · 2025"), 10, "b", AMBER)], base="heroLabel")
    on = bg_at("hero_bg.png", 222, 77)
    mtext(pg, 240, 102, "P0 Hero Value", 33, "b", "#FFFFFF", "1,828", on=on, base="heroValue")
    text(pg, 240 + tw("1,828", 33, "b") + 5, 118, [("tCO2e", 14, "r", GREY4)], base="heroUnit")
    sp = tw(" ", 11)
    flow(pg, 240, 139.3, [
        ("m", "P0 Hero Range", 11, "r", LIGHT, "95% range 1,741–2,434 t", sp * 2),
        ("t", "·", 11, "r", LIGHT, None, sp * 2),
        ("m", "P0 Hero Per Loaf", 11, "b", "#FFFFFF", "0.97 kg", sp),
        ("t", "per loaf", 11, "r", LIGHT, None, sp * 2),
        ("t", "·", 11, "r", LIGHT, None, sp * 2),
        ("m", "P0 Hero Per Kg", 11, "b", "#FFFFFF", "1.62 kg", sp),
        ("t", "per kg of bread", 11, "r", LIGHT, None, 0)], base="heroSub", on=on)
    thin_bar(pg, 240, 161.3, 366.4, 8, ("kpi_reference", "item"),
             ["Scope 1 tCO2e", "Split Gap", "Scope 2 tCO2e", "Split Gap 2", "Scope 3 tCO2e"],
             fills=[{"properties": {"fill": color(c)}, "selector": meta(s)} for s, c in
                    (("Scope 1 tCO2e", "#8394AD"), ("Split Gap", on(423, 165)), ("Scope 2 tCO2e", "#2DD4BF"),
                     ("Split Gap 2", on(423, 165)), ("Scope 3 tCO2e", AMBER))],
             under=("hero_bg.png", 222, 77),
             filters=[in_filter("fOne", "kpi_reference", "item", ["Total"])], base="heroSplit")
    sp = tw(" ", 10.5)
    items = []
    for k, (c, n_, v, s_) in enumerate((("#8394AD", "Scope 1", "432 t", "24%"), ("#2DD4BF", "Scope 2", "71 t", "4%"),
                                        (AMBER, "Scope 3", "1,325 t", "72%"))):
        items += [("sw", c, 8, None, None, None, 5), ("t", n_, 10.5, "r", LIGHT, None, sp),
                  ("m", f"P0 S{k + 1} Value", 10.5, "b", "#FFFFFF", v, sp),
                  ("m", f"P0 S{k + 1} Share", 10.5, "r", LIGHT, s_, 14)]
    flow(pg, 240, 176.3, items, base="heroLeg", on=on)
    # scope cards
    for k, (x, col, ic, sub, val, share) in enumerate((
            (634.4, SLATE, "flame", "Direct · fuel and refrigerants", "432 t", "24%"),
            (845.6, TEAL, "bolt", "Grid electricity · location-based", "71 t", "4%"),
            (1056.8, DAMBER, "link", "Value chain · ingredients lead", "1,325 t", "72%"))):
        kpi(pg, x, 77, 201.2, 123.3, f"Scope {k + 1}", ic, col, f"P0 S{k + 1} Value", val, sub,
            pill=(f"P0 S{k + 1} Share", share), share=(f"Scope {k + 1} Share", f"Scope {k + 1} Share Rest"))
    # emissions by source: row names | scope chips | bars
    card(pg, 222, 210.3, 623.6, 478.7)
    card_title(pg, 237, 223.3, "Emissions by source", "· tCO2e, 2025 · chip = scope")
    n = 15
    pitch, top = 27.3, 264.9 - 27.3 / 2
    srt = (measure("Total tCO2e"), "Descending")
    cat = ("dim_line", "source_group")
    row_labels(pg, 237, top, 156, n * pitch, cat, rows=n, sort=srt, tooltips=("Total tCO2e",))
    bar_chart(pg, 393, top, 24, n * pitch, cat, ["Chip S1", "Chip S2", "Chip S3"], end=1.0, vtype="barChart",
              padding=round((1 - 16 / pitch) * 100, 1), rows=n, sort=srt, tooltips=("Total tCO2e",),
              fills=[{"properties": {"fill": color(CHIP[s][0])}, "selector": meta(f"Chip {s}")} for s in CHIP],
              labels=[label_props(9.5, "b", INK, "InsideCenter")]     # per-series labels need the global switch on
              + [label_props(9.5, "b", CHIP[s][1], "InsideCenter", f"Chip {s}") for s in CHIP], base="chips")
    bar_chart(pg, 427, top, 400, n * pitch, cat, ["Source tCO2e"], end=625.0 * 400 / 310,
              padding=round((1 - 16.9 / pitch) * 100, 1), rows=n, sort=srt, fills=[fill_rule("Source Bar Colour")],
              labels=[label_props(11.5, "s", INK, "OutsideEnd")], base="sourceBars")
    # key insight
    image(pg, 855.6, 210.3, 402.3, 82.3, "insight_bg.png", base="insightBg", scaling="Fill")
    icon(pg, 869.6, 222.3, 12, "bolt", AMBER, 2.2)
    text(pg, 887.6, 222.3, [(spaced("KEY INSIGHT"), 10, "b", AMBER)], base="insightLabel")
    paragraph(pg, 869.6, 243.8, 374.3, [
        ("Ingredients are ", "r", "#FFFFFF", None), ("P0 Insight Ingredients", "b", AMBER, "63%"),
        (" of the footprint. Wheat flour alone is ", "r", "#FFFFFF", None),
        ("P0 Insight L2", "r", "#FFFFFF", "34%; the bakery's own fuel and power are 28%.")],
        13.5, 19.2, base="insight", on=bg_at("insight_bg.png", 855.6, 210.3))
    # 2030 target
    card(pg, 855.6, 302.6, 402.3, 120)
    card_title(pg, 870.6, 315.6, "2030 target", "· Scopes 1 and 2")
    mtext(pg, 870.6, 338.6, "P0 Target Cut", 22, "b", INK, "−21%")
    mtext(pg, 870.6, 364.6, "P0 Target Path", 10.5, "r", MUTED, "503 t → 397 t")
    x2 = 870.6 + max(tw("−21%", 22, "b"), tw("503 t → 397 t", 10.5)) + 22
    mtext(pg, x2, 339.6, "P0 Options Cut", 22, "b", TEAL, "−29%")
    text(pg, x2, 365.6, [("possible with costed options", 10.5, "r", MUTED)])
    segs = ["Bar Needed", "Bar Marker", "Bar Rest"]
    thin_bar(pg, 870.6, 387.6, 372.3, 6, ("kpi_reference", "item"), segs,
             fills=[{"properties": {"fill": color(c)}, "selector": meta(s)} for s, c in zip(segs, (TEAL, AMBER, TEAL))],
             filters=[in_filter("fOne", "kpi_reference", "item", ["Total"])], base="targetBar")
    mx = 870.6 + 372.3 * 106 / 145          # marker position (layout of the current data; the bar is data-driven)
    box(pg, mx - 1, 383.6, 2, 14, AMBER, base="targetMarker")   # the taller tick over the bar's amber segment
    mtext(pg, mx + 6, 400.6, "P0 Needed Label", 10, "s", DAMBER, "needed 106 t ▲", align="right")
    mtext(pg, 1242.9, 400.6, "P0 Options Label", 10, "r", MUTED, "options 145 t", align="right")
    # benchmark
    card(pg, 855.6, 432.6, 402.3, 113)
    card_title(pg, 870.6, 445.6, "Benchmark", "· kg CO2e per kg of bread (Agribalyse 3.2, France)")
    # one thin bar per row (a 2-row chart 50 px tall is too small for Power BI); value labels as measure cards
    end = 1.62 * 220 / 130
    for k, (lab, v, sample) in enumerate((("Kòkò Bakery (Nigeria)", 1.62, "1.62"), ("French sliced bread", 1.55, "1.55"))):
        yc = 485.4 + k * 25                        # row centres (mockup 970.8 and 1020.8 at 2x)
        f = [in_filter("fB", "benchmark", "label", [lab])]
        text(pg, 870.6, yc - 8.5, [(lab, 11.5, "r", INK)], base="benchLabel")
        thin_bar(pg, 1030.6, yc - 8, 220, 16, ("benchmark", "label"), ["Benchmark kg per kg"], end=end,
                 vtype="clusteredBarChart", fills=[fill_rule("Benchmark Colour")], filters=f, base="benchBar",
                 ceil=None if k == 0 else yc - 12.5, floor=yc + 12.5 if k == 0 else None)
        mtext(pg, 1030.6 + 220 * v / end + 8, yc - 8.5, "Benchmark kg per kg", 11.5, "s", INK, sample, filters=f,
              base="benchValue")
    # monthly total
    card(pg, 855.6, 555.6, 402.3, 133.4)
    card_title(pg, 870.6, 568.6, "Monthly total", "· tCO2e, all scopes")
    xs = spark(pg, 870.6, 591.6, 380, 60, MONTHLY, "Total tCO2e", "Monthly Label Points", "Monthly Label Inner", NAVY,
               MONTHLY.min() * 0.9, MONTHLY.max() * 1.06)
    month_axis(pg, xs, 636.6)


def page1(pg):
    x0, w = 222, 251.5
    xs = [x0 + k * (w + 10) for k in range(4)]
    kpi(pg, xs[0], 77, w, 113.3, "Scopes 1 + 2", "flame", INK, "P1 S12 Value", "503 t", "P1 S12 Sub",
        "tCO2e · 28% of the total", share=("Scope 1+2 Share", "Scope 1+2 Share Rest"))
    kpi(pg, xs[1], 77, w, 113.3, "Stationary diesel", "drop", SLATE, "P1 Diesel Value", "143.7k L", "ovens and generator")
    kpi(pg, xs[2], 77, w, 113.3, "Grid electricity", "bolt", TEAL, "P1 Grid Value", "193 MWh", "P1 Grid Sub",
        "0.366 kg CO2e/kWh (direct)")
    kpi(pg, xs[3], 77, w, 113.3, "Per loaf, Scopes 1+2", "loaf", INK, "P1 Per Loaf Value", "0.27 kg", "CO2e per loaf")
    # monthly stacked columns (svg 237, 236.3, 572 x 378: y axis 34 px, x labels 22 px, 8 px top)
    card(pg, 222, 200.3, 607.2, 494)
    card_title(pg, 237, 213.3, "Monthly Scope 1 and 2 emissions", "· tCO2e by source")
    series = [("S12 Diesel", SLATE), ("S12 Grid", TEAL), ("S12 Vehicle", GREY4), ("S12 Refrigerants", DAMBER)]
    tot = FL[FL.scope != "Scope 3"].groupby("month").tCO2e.sum().max() * 1.15
    visual = {
        "visualType": "columnChart",
        "query": {"queryState": {"Category": {"projections": [c_proj("dim_month", "month_name")]},
                                 "Y": {"projections": [m_proj(s) for s, _ in series]}},
                  "sortDefinition": {"sort": [{"field": column("dim_month", "month"), "direction": "Ascending"}],
                                     "isDefaultSort": False}},
        "objects": {
            "categoryAxis": [{"properties": props(show=True, showAxisTitle=False, labelColor=MUTED, fontSize=pt(10.5),
                                                  fontFamily=FONTS["r"], innerPadding=40.0)}],
            "valueAxis": [{"properties": props(show=True, showAxisTitle=False, start=0.0, end=float(tot),
                                               labelColor=MUTED, fontSize=pt(10.5), fontFamily=FONTS["r"],
                                               labelDisplayUnits=1.0, gridlineShow=True, gridlineColor=GRID,
                                               gridlineStyle="solid", gridlineThickness=1.0)}],
            "legend": [{"properties": props(show=False)}],
            "dataPoint": [{"properties": {"fill": color(c)}, "selector": meta(s)} for s, c in series],
            "labels": [{"properties": props(show=False)}],
            "totals": [{"properties": props(show=True, color=INK, fontSize=pt(9.5), fontFamily=FONTS["r"],
                                            labelDisplayUnits=1.0, labelPrecision=0)}],
        },
        "visualContainerObjects": chrome(),
    }
    pg.add("monthlyCols", 237, 236.3, 572, 378, visual)
    sp = tw(" ", 10.5)
    items = []
    for s, c in series:
        lab = {"S12 Diesel": "Diesel, ovens and generator", "S12 Grid": "Grid electricity",
               "S12 Vehicle": "Vehicle fuel", "S12 Refrigerants": "Refrigerants"}[s]
        items += [("sw", c, 9, None, None, None, 5), ("t", lab, 10.5, "r", MUTED, None, 14)]
    flow(pg, 237, 622.3, items, base="legend")
    # where the diesel goes
    card(pg, 839.2, 200.3, 418.8, 127)
    card_title(pg, 854.2, 213.3, "Where the diesel goes")
    thin_bar(pg, 854.2, 244.3, 390, 26, ("kpi_reference", "item"), ["Diesel Ovens t", "Diesel Generator t"],
             fills=[{"properties": {"fill": color(SLATE)}, "selector": meta("Diesel Ovens t")},
                    {"properties": {"fill": color(GREY4)}, "selector": meta("Diesel Generator t")}],
             filters=[in_filter("fOne", "kpi_reference", "item", ["Total"])], base="dieselSplit")
    mtext(pg, 854.2, 277.3, "P1 Ovens Label", 11, "s", INK, "Ovens 340 t (88%)")
    mtext(pg, 1244.2, 277.3, "P1 Generator Label", 11, "s", INK, "Generator 47 t (12%)", align="right")
    text(pg, 854.2, 294.3, [("Load-model estimate: receipts record both together", 10, "r", MUTED)])
    # inventory lines: two tables (the t column is semibold); rows 25 px apart
    card(pg, 839.2, 337.3, 418.8, 357)
    card_title(pg, 854.2, 350.3, "Inventory lines", "· activity × factor")
    flt = [in_filter("fS12", "dim_line", "scope", ["Scope 1", "Scope 2"])]
    srt = column("dim_line", "line")
    # the semibold t column: a second table under the first (same rows: source + t), its source column hidden
    # beneath the main table, which draws source, activity and factor in regular weight
    table(pg, 854.2, 372.3, 392, 172, [("c", ("dim_line", "source"), "Source", 347.5, "Left", CARD, None),
                                       ("m", "Line t", "t", 40.0, "Left", INK, None)],
          filters=flt, base="linesT", values_wt="s", pad=4.0)
    table(pg, 854.2, 372.3, 349, 172, [
        ("c", ("dim_line", "source"), "Source", 184.0, "Left", INK, None),
        ("m", "Line Activity", "Activity", 79.5, "Left", MUTED, None),
        ("m", "Line Factor", "kg CO2e/unit", 84.0, "Left", MUTED, None)], filters=flt, base="linesTable", pad=4.0)
    # per loaf by month
    card_title(pg, 854.2, 558.3, "Scopes 1+2 per loaf", "· kg CO2e by month")
    xs = spark(pg, 854.2, 581.3, 390, 96, S12M, "Scope 1+2 kg per loaf", "S12 Per Loaf Label Points",
               "S12 Per Loaf Label Inner", SLATE, S12M.min() * 0.9, S12M.max() * 1.06)
    month_axis(pg, xs, 662.3)


def page2(pg):
    x0, w = 222, 251.5
    xs = [x0 + k * (w + 10) for k in range(4)]
    kpi(pg, xs[0], 77, w, 113.3, "Scope 3", "link", DAMBER, "P2 S3 Value", "1,325 t", "P2 S3 Sub", "72% of the total",
        share=("Scope 3 Share", "Scope 3 Share Rest"))
    kpi(pg, xs[1], 77, w, 113.3, "Purchased goods", "box", INK, "P2 PG Value", "1,150 t", "P2 PG Sub", "87% of Scope 3",
        share=("Cat1 Share of S3", "Cat1 Share of S3 Rest"))
    kpi(pg, xs[2], 77, w, 113.3, "Flour per loaf", "wheat", AMBER, "P2 Flour Value", "0.33 kg",
        "CO2e, largest single source")
    kpi(pg, xs[3], 77, w, 113.3, "Categories screened", "list", INK, "P2 Cats Value", "15 of 15", "P2 Cats Sub",
        "7 included · 2 excluded below 1% or zero")
    # Scope 3 by category (rows 28.57 px; bars from x 437; 1,150 t = 188 px)
    card(pg, 222, 200.3, 513, 263)
    card_title(pg, 237, 213.3, "Scope 3 by GHG Protocol category", "· tCO2e")
    pitch, n = 200 / 7, 7
    top = 255.6 - pitch / 2
    cat = ("dim_line", "category")
    flt = [in_filter("fS3", "dim_line", "scope", ["Scope 3"])]
    srt = (measure("Total tCO2e"), "Descending")
    row_labels(pg, 237, top, 196, n * pitch, cat, rows=n, sort=srt, tooltips=("Total tCO2e",), filters=flt)
    bar_chart(pg, 437, top, 278, n * pitch, cat, ["Value t"], end=1150 * 278 / 188,
              padding=round((1 - 17.7 / pitch) * 100, 1), rows=n, sort=srt, fills=[fill_rule("Category Bar Colour")],
              labels=[label_props(11.5, "s", INK, "OutsideEnd")], filters=flt, base="catBars")
    # factor choice: names | grey range bar (invisible low + span + label pad) | amber dot (scatter overlay)
    card(pg, 222, 473.3, 513, 215.7)
    card_title(pg, 237, 486.3, "Factor choice matters", "· kg CO2e per kg, used value and published range")
    gx = lambda v: 387 + v * 300 / 7        # noqa: E731  (mockup scale: 0 at x 387, 7 = 300 px)
    for v in (0, 2, 4, 6):
        box(pg, gx(v), 513.3, 1, 124, GRID, base="grid")
        text(pg, gx(v), 643.3, [(str(v), 10, "r", MUTED)], align="center", base="gridLabel")
    fsrt = (measure("Factor Row"), "Descending")
    fcat = ("factor_ranges", "ingredient")
    row_labels(pg, 237, 512.3, 140, 120, fcat, px=11, rows=4, sort=fsrt, tooltips=("Factor Row",))
    end = 7.8
    bar_chart(pg, gx(0), 512.3, gx(end) - gx(0), 120, fcat, ["Factor Low", "Factor Span", "Factor Label Pad"],
              end=end, vtype="barChart", padding=round((1 - 7 / 30) * 100, 1), rows=4, sort=fsrt, tooltips=("Factor Row",),
              fills=[{"properties": {"fill": color(CARD)}, "selector": meta("Factor Low")},
                     {"properties": {"fill": color(LIGHT)}, "selector": meta("Factor Span")},
                     {"properties": {"fill": color(CARD)}, "selector": meta("Factor Label Pad")}],
              labels=only_labels("Factor Label Pad", ["Factor Low", "Factor Span"], 10, "r", MUTED, "InsideBase"),
              base="factorRange")
    for k, (ing, hi, sample) in enumerate((("Wheat flour", 1.57, "0.79–1.57"), ("Sugar", 3.2, "0.75–3.2"),
                                          ("Margarine", 6.65, "2–6.65"), ("Fresh yeast (proxy)", 3.0, "0.5–3"))):
        mtext(pg, gx(hi) + 7, 512.3 + 15 + 30 * k - 7.5, "Factor Label Pad", 10, "r", MUTED, sample,
              filters=[in_filter("fF", "factor_ranges", "ingredient", [ing])], base="factorLabel")
    visual = {
        "visualType": "scatterChart",
        "query": {"queryState": {"Category": {"projections": [c_proj(*fcat)]},
                                 "X": {"projections": [m_proj("Factor Used")]},
                                 "Y": {"projections": [m_proj("Factor Row")]}}},
        "objects": {
            "categoryAxis": [{"properties": props(show=False, showAxisTitle=False, start=0.0, end=end,
                                                  gridlineShow=False)}],
            "valueAxis": [{"properties": props(show=False, showAxisTitle=False, start=0.5, end=4.5,
                                               gridlineShow=False)}],
            "legend": [{"properties": props(show=False)}],
            "dataPoint": [{"properties": {"fill": color(AMBER)}}],
            "categoryLabels": [{"properties": props(show=False)}],
        },
        "visualContainerObjects": chrome(),
    }
    pg.add("factorDots", gx(0), 512.3, gx(end) - gx(0), 120, visual)
    text(pg, 237, 661.3, [("Dot = value used · bar = range across Agribalyse, Poore & Nemecek and palm oil", 10.5, "r",
                           MUTED)])
    # purchased goods by ingredient (rows 49.33 px; bars from x 930; 625 t = 218 px)
    card(pg, 745, 200.3, 513, 488.7)
    card_title(pg, 760, 213.3, "Purchased goods", "· tCO2e by ingredient and packaging")
    pitch, n = 296 / 6, 6
    top = 266 - pitch / 2
    cat = ("dim_line", "source_pg")
    flt = [in_filter("fCat1", "dim_line", "category", ["Cat. 1 Purchased goods"])]
    row_labels(pg, 760, top, 166, n * pitch, cat, rows=n, sort=srt, tooltips=("Total tCO2e",), filters=flt)
    bar_chart(pg, 930, top, 308, n * pitch, cat, ["Value t"], end=625 * 308 / 218,
              padding=round((1 - 20 / pitch) * 100, 1), rows=n, sort=srt, fills=[fill_rule("Ingredient Bar Colour")],
              labels=[label_props(11.5, "s", INK, "OutsideEnd")], filters=flt, base="ingBars")
    text(pg, 760, 556.3, [("Factors: Agribalyse 3.2 (flour, margarine, salt), Poore & Nemecek (cane sugar 3.2), UK 2025 "
                           "(LDPE). Yeast uses a proxy. Geography is the weakest data-quality score: no Nigerian "
                           "ingredient factors exist.", 10.5, "r", MUTED)], w=483, lines=3, lh=1.5)


def page3(pg):
    # data-quality heatmap: two tables (Mean is semibold), rows 28.2 px, white 2 px gaps between cells
    card(pg, 222, 77, 570, 612)
    card_title(pg, 237, 90, "Data quality by inventory line", "· 1 best to 5 worst · 16 largest lines")
    flt = [top_n_filter("fTop16", "dim_line", "source_dq", "Total tCO2e", 16)]
    dims = [("Reliability", 62.9), ("Completeness", 90.0), ("Time", 35.5), ("Geography", 70.7), ("Technology", 74.6)]
    cols = [("c", ("dim_line", "source_dq"), "Line", 165.2, "Left", INK, None)]
    cols += [("m", f"DQ {d}", d, wd, "Center", INK, f"DQ {d} Colour") for d, wd in dims]
    srt = column("dim_line", "source_dq")
    table(pg, 237, 112, 541, 500, [("c", ("dim_line", "source_dq"), "Line", 498.9, "Left", CARD, None),
                                   ("m", "DQ Mean", "Mean", 39.1, "Center", INK, None)],
          filters=flt, sort=srt, pad=6.0, grid_col=CARD, grid_w=2.0, values_wt="s", base="dqMean")
    table(pg, 237, 112, 500.5, 500, cols, filters=flt, sort=srt, pad=6.0, grid_col=CARD, grid_w=2.0, base="dqTable")
    text(pg, 237, 593, [("Geography is weakest for ingredients (French or global factors); transport and commuting rest "
                         "on assumed distances.", 10.5, "r", MUTED)], w=540, lines=2, lh=1.25)
    # 95% uncertainty range (0% at x 943.75; 20 points = 62.75 px)
    card(pg, 802, 77, 456, 268)
    card_title(pg, 817, 90, "95% uncertainty range", "· Monte Carlo, 10,000 runs")
    ux = lambda v: 943.75 + v * 313.75     # noqa: E731  (v as a fraction)
    usrt = (measure("Unc Row"), "Descending")
    ucat = ("fact_uncertainty", "item")
    start, end = -0.3, 0.9     # axis 0..1.2 stands for -30%..+90%: offset, the range (one series per row), pad
    spans = [(f"Unc Span {i}", c) for i, c in (("Scope 1", SLATE), ("Scope 2", TEAL), ("Scope 3", AMBER),
                                                ("Total", INK))]
    segs = ["Unc Offset"] + [s for s, _ in spans] + ["Unc Label Pad"]
    bar_chart(pg, ux(start), 124, ux(end) - ux(start), 152, ucat, segs, start=0.0, end=end - start, vtype="barChart",
              padding=round((1 - 3 / 38) * 100, 1), rows=4, sort=usrt, tooltips=("Unc Row",),
              fills=[{"properties": {"fill": color(c)}, "selector": meta(s)} for s, c in
                     [("Unc Offset", CARD)] + spans + [("Unc Label Pad", CARD)]],
              labels=only_labels("Unc Label Pad", segs[:-1], 10, "r", MUTED, "InsideBase"), base="uncBars")
    # row names and grid after the bars: the white offset bars would cover them
    row_labels(pg, 817, 124, 92, 152, ucat, px=11, wt="s", rows=4, sort=usrt, tooltips=("Unc Row",))
    for v in (-0.2, 0.0, 0.2, 0.4):
        box(pg, ux(v), 123, 1, 160, GREY4 if v == 0 else GRID, base="grid")
        text(pg, ux(v), 290, [(f"{v * 100:+.0f}%", 11, "r", MUTED)], align="center", base="gridLabel")
    for k, col in enumerate((SLATE, TEAL, AMBER, INK)):     # whisker caps at both ends of each range
        lo, hi = UNC[k]
        for v in (lo, hi):
            box(pg, ux(v) - 1, 143 + 38 * k - 6, 2, 12, col, base="cap")
    for k, col in enumerate((SLATE, TEAL, AMBER, NAVY)):   # centre (0%) of each row: ring in the row's colour
        ring(pg, ux(0) + 0.5, 143 + 38 * k, col)
    # range labels: measure cards (dynamic format strings) right of each range (Power BI hides inside labels
    # taller than a 3 px bar); x from the current data, like the caps
    for k, (it, sample) in enumerate((("Scope 1", "417–444 t"), ("Scope 2", "63–88 t"), ("Scope 3", "1,235–1,928 t"),
                                      ("Total", "1,741–2,434 t"))):
        mtext(pg, ux(UNC[k][1]) + 8, 143 + 38 * k - 8, "Unc Label Pad", 10, "r", MUTED, sample,
              filters=[in_filter("fU", "fact_uncertainty", "item", [it])], base="uncLabel")
    # what the range means
    card(pg, 802, 355, 456, 334)
    card_title(pg, 817, 368, "What the range means")
    paragraph(pg, 817, 392, 426, [
        ("The total is ", "r", INK, None), ("more likely above ", "b", INK, None), ("P3 Total Text", "r", INK, "1,828 t"),
        (" than below it: alternative factors for flour, palm-based margarine and Lagos dumpsites are higher. "
         "Scope 1 is the most certain part (±4%). Excel and Python agree on every line.", "r", INK, None)],
        12, 18.6, base="rangeText")
    card_title(pg, 817, 460.8, "Mean data quality by scope", "· lower is better")
    pitch = 86 / 3
    dq = D.groupby("scope").dq_mean.mean().round(2)
    ssrt = (column("dim_line", "scope"), "Ascending")
    row_labels(pg, 817, 488.8, 90, 86, ("dim_line", "scope"), rows=3, sort=ssrt)
    bar_chart(pg, 907, 488.8, 310, 86, ("dim_line", "scope"), ["DQ Mean by Scope"], end=float(dq.max()) * 310 / 220,
              padding=round((1 - 17.8 / pitch) * 100, 1), rows=3, sort=ssrt, fills=[fill_rule("Scope Colour")],
              labels=[label_props(11.5, "s", INK, "OutsideEnd", labelPrecision=1)], base="dqScope")


def page4(pg):
    x0, w = 222, 251.5
    xs = [x0 + k * (w + 10) for k in range(4)]
    kpi(pg, xs[0], 77, w, 113.3, "Emissions avoided", "leaf", TEAL, "P4 Avoided Value", "284 t", "P4 Avoided Sub",
        "a year · 16% of the total", share=("Avoided Share", "Avoided Share Rest"))
    kpi(pg, xs[1], 77, w, 113.3, "Net saving", "coin", TEAL, "P4 Saving Value", "₦101m", "a year, 2025 prices")
    kpi(pg, xs[2], 77, w, 113.3, "Upfront cost", "box", INK, "P4 Upfront Value", "≈ ₦95m",
        "incl. solar (implied from cost model)")
    kpi(pg, xs[3], 77, w, 113.3, "Options that save money", "check", INK, "P4 Count Value", "7 of 9", "teal bars below",
        share=("Count Share", "Count Share Rest"))
    # options ranked by cost (0 at x 636.04; 1,000k = 192.31 px; rows 40 px)
    card(pg, 222, 200.3, 623.6, 488.7)
    card_title(pg, 237, 213.3, "Reduction options ranked by cost", "· ₦ thousand per tCO2e · right column: tCO2e "
                                                                    "avoided a year")
    zx, k2 = 636.04, 0.19231 / 1000
    cx = lambda v: zx + v * k2           # noqa: E731
    srt = (measure("Cost per t"), "Ascending")
    cat = ("fact_abatement", "option_short")
    box(pg, zx - 0.5, 236.3, 1, 362, GREY4, base="zeroLine")
    row_labels(pg, 237, 236.3, 150, 360, cat, rows=9, sort=srt, tooltips=("Cost per t",))
    s0, s1 = -1_300_000, 800_000      # room for the "+395k" label
    bar_chart(pg, cx(s0), 236.3, cx(s1) - cx(s0), 360, cat, ["Cost per t k"], start=s0 / 1000, end=s1 / 1000,
              padding=round((1 - 18 / 40) * 100, 1), rows=9, sort=srt, fills=[fill_rule("Cost Colour")],
              labels=[label_props(10.5, "r", INK, "OutsideEnd")], base="costBars")
    bar_chart(pg, 765, 236.3, 32, 360, cat, ["Avoided Label Bar"], end=1.0, padding=10.0, rows=9, sort=srt,
              tooltips=("Cost per t",), fills=[{"properties": {"fill": color(CARD)}}],
              labels=[label_props(11, "s", INK, "InsideEnd")], base="avoidedCol")
    note = "₦ thousand per tCO2e avoided · negative = saves money"
    text(pg, zx, 610.3, [(note, 10, "r", MUTED)], align="center")
    # pathway (2025 at x 920.6, 42 px a year; 560 t at y 256.3, 260 t = 170 px)
    card(pg, 855.6, 200.3, 402.3, 285)
    card_title(pg, 870.6, 213.3, "Scope 1+2 pathway to 2030", "· tCO2e")
    py = lambda v: 256.3 + (560 - v) * 170 / 260    # noqa: E731
    for v in (350, 400, 450, 500, 550):
        box(pg, 920.6, py(v), 210, 1, GRID, base="grid")
        text(pg, 914.6, py(v) - 6.5, [(str(v), 10.5, "r", MUTED)], align="right", base="gridLabel")
    for i, yr in enumerate(range(2025, 2031)):
        text(pg, 920.6 + 42 * i, 434.3, [(str(yr), 10.5, "r", MUTED)], align="center", base="yearLabel")
    pseries = [("Path Target", AMBER), ("Path Options", TEAL), ("Path Start Marker", NAVY),
               ("Path Target Marker", AMBER), ("Path Options Marker", TEAL)]
    line_chart(pg, 920.6 - 21, py(560), 252, 170, ("fact_target_path", "year"), pseries, start=300.0, end=560.0,
               styles=[{"properties": props(strokeWidth=2.5, showMarker=False, lineStyle="dashed"),
                        "selector": meta("Path Target")},
                       {"properties": props(strokeWidth=2.5, showMarker=False, lineStyle="solid"),
                        "selector": meta("Path Options")}] +
                      [{"properties": props(strokeWidth=0.0, showMarker=True, markerShape="circle", markerSize=5.0),
                        "selector": meta(s)} for s in ("Path Start Marker", "Path Target Marker", "Path Options Marker")],
               error=error_band("Path Options", "Path Target", "Path Options", TEAL, 88.0),
               sort=column("fact_target_path", "year"), base="pathway")
    for m, col, x, y, sample, yr in (("Path Start", INK, 928.6, 275.8, "2025: 503 t", 2025),
                                     ("Path Target End", DAMBER, 1140.6, 356.8, "Target 397 t", 2030),
                                     ("Path Options End", TEAL, 1139.6, 382.5, "With options 358 t", 2030)):
        mtext(pg, x, y, m, 10.5, "s", col, sample,
              filters=[in_filter("fYear", "fact_target_path", "year", [yr])], base="pathLabel")
    sp = tw(" ", 10.5)
    flow(pg, 870.6, 459.3, [("sw", AMBER, 9, None, None, None, 5), ("t", "Target, −4.2% a year", 10.5, "r", MUTED, None, 14),
                            ("sw", TEAL, 9, None, None, None, 5), ("t", "With all costed options", 10.5, "r", MUTED, None, 14),
                            ("sw", "#CDEDEA", 9, None, None, None, 5),
                            ("m", "P4 Headroom", 10.5, "r", MUTED, "Headroom 39 t", 0)], base="legend")
    # biggest lever
    card(pg, 855.6, 495.3, 402.3, 193.7)
    card_title(pg, 870.6, 508.3, "Biggest lever")
    paragraph(pg, 870.6, 532.3, 372.3, [
        ("The ovens. ", "b", INK, None), ("Efficiency then a switch to LPG avoid ", "r", INK, None),
        ("P4 Ovens Tile", "b", INK, "129 t"),
        (" a year and save money. Solar helps, but covers only the generator's ", "r", INK, None),
        ("P4 Generator Share", "r", INK, "12%"), (" of diesel. Flour (", "r", INK, None),
        ("P4 Flour Share", "r", INK, "34%"), (") needs supplier data.", "r", INK, None)], 12, 18.6, base="lever")
    for x, m, sample, col, bg, sub in ((870.6, "P4 Ovens Tile", "129 t", TEAL, "#E6F6F4", "ovens: efficiency + LPG"),
                                       (997.4, "P4 Solar Tile", "57 t", TEAL, "#E6F6F4", "solar for the generator"),
                                       (1124.2, "P4 Flour Tile", "625 t", DAMBER, "#FEF3E2", "flour: needs supplier data")):
        box(pg, x, 599.1, 118.8, 66, bg, 9.0, base="tile")
        mtext(pg, x + 10, 608.1, m, 19, "b", col, sample, on=bg, base="tileValue")
        text(pg, x + 10, 632.1, [(sub, 10, "r", MUTED)], w=98.8, lines=2, lh=1.2, base="tileSub")


BUILDERS = [page0, page1, page2, page3, page4]


# ---------------- write ----------------
def page_json(name, display):
    return {"$schema": PAGE_SCHEMA, "name": name, "displayName": display, "displayOption": "FitToPage",
            "height": H, "width": W,
            "objects": {"background": [{"properties": {"color": color(BG), "transparency": lit(0.0)}}],
                        "outspace": [{"properties": {"color": color(BG), "transparency": lit(0.0)}}]}}


def write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def register_resources():
    rj = REPORT / "definition" / "report.json"
    rep = json.loads(rj.read_text(encoding="utf-8"))
    pkg = next(p for p in rep["resourcePackages"] if p["name"] == "RegisteredResources")
    keep = [i for i in pkg["items"] if i["type"] != "Image" or i["name"] in _resources]
    have = {i["name"] for i in keep}
    pkg["items"] = keep + [{"name": n, "path": n, "type": "Image"} for n in sorted(_resources) if n not in have]
    rj.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for f in RES.iterdir():               # drop images no page uses any more
        if f.suffix in (".svg", ".png") and f.name not in _resources:
            f.unlink()


def main() -> None:
    RES.mkdir(parents=True, exist_ok=True)
    write_png_backgrounds()
    if STAGING.parent.exists():
        shutil.rmtree(STAGING.parent)
    write(PAGES_DIR / "pages.json", {"$schema": PAGES_SCHEMA, "pageOrder": [p[0] for p in PAGES],
                                     "activePageName": PAGES[0][0]})
    for n, ((name, display, *_r), build) in enumerate(zip(PAGES, BUILDERS)):
        write(PAGES_DIR / name / "page.json", page_json(name, display))
        pg = Page()
        sidebar(pg, n)
        header(pg, n)
        build(pg)
        for k, vc in enumerate(pg.v):          # stacking order = order added
            vc["position"]["z"] = (k + 1) * 10
            vc["position"]["tabOrder"] = (k + 1) * 10
            p_ = vc["position"]
            assert -0.5 <= p_["x"] and p_["x"] + p_["width"] <= W + 0.5, (display, vc["name"], "x", p_)
            assert -0.5 <= p_["y"] and p_["y"] + p_["height"] <= H + 0.5, (display, vc["name"], "y", p_)
            write(PAGES_DIR / name / "visuals" / vc["name"] / "visual.json", vc)
        print(f"{display}: {len(pg.v)} visuals")
    register_resources()
    import pbir_validate
    if pbir_validate.main([str(PAGES_DIR), "--model", str(MODEL_DEF)]):
        sys.exit("validation failed; report not changed")
    dest = REPORT / "definition" / "pages"
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(PAGES_DIR, dest)
    print(f"pages written: {len(PAGES)}; files: {sum(1 for _ in dest.rglob('*.json'))}")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    main()
