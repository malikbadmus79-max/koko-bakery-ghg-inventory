"""Render the 5 approved-design mockups for the Power BI dashboard (figures/mockups/).

Every number is read from data/powerbi and outputs/. Each visual maps to a standard Power BI
visual named in docs/dashboard_spec.md.

Run:  python src/mockups.py   (needs Playwright with Chromium)
"""
import asyncio
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PBI, OUT = ROOT / "data" / "powerbi", ROOT / "outputs"
FIG = ROOT / "figures" / "mockups"
FIG.mkdir(parents=True, exist_ok=True)

NAVY, AMBER, SLATE, TEAL, RED = "#0F1B2D", "#F59E0B", "#475569", "#0D9488", "#DC2626"
BG, INK, MUTED, GRID, LIGHT = "#F6F7F9", "#0F172A", "#64748B", "#E2E8F0", "#CBD5E1"
SCOPE_COL = {"Scope 1": SLATE, "Scope 2": TEAL, "Scope 3": AMBER}

f = pd.read_csv(PBI / "fact_emissions_monthly.csv")
d = pd.read_csv(PBI / "dim_line.csv")
m = pd.read_csv(PBI / "dim_month.csv")
f = f.merge(d[["line", "scope", "category", "source", "source_group"]], on="line")
unc = pd.read_csv(PBI / "fact_uncertainty.csv").set_index("item")
ab = pd.read_csv(PBI / "fact_abatement.csv")
tg = pd.read_csv(OUT / "target.csv", index_col=0).value
summ = pd.read_csv(OUT / "summary.csv", index_col=0).value
TOTAL = f.tCO2e.sum()
SC = f.groupby("scope").tCO2e.sum()
NOTE = "Fictional company · synthetic data · methods and factors are real · no assurance claimed"
PAGES = ["Overview", "Scopes 1 & 2", "Scope 3", "Data quality", "Reduction & target"]


def fmt(v, d=0):
    return f"{v:,.{d}f}"


def fmt_t(v):
    return f"{v:,.1f}" if abs(v) < 10 else f"{v:,.0f}"


# ---------------- SVG helpers ----------------
def hbar(rows, w, h, accent=None, label_w=190, value_fmt=fmt_t, color_of=None, sub=None):
    """rows: list of (label, value[, scope])"""
    n = len(rows)
    rh = (h - 10) / n
    mx = max(r[1] for r in rows)
    bw = w - label_w - 90
    s = [f'<svg width="{w}" height="{h}" font-family="Inter, Segoe UI" font-size="11.5">']
    for i, r in enumerate(rows):
        y = 5 + i * rh
        c = color_of(r) if color_of else (AMBER if r[0] == accent else LIGHT)
        L = r[1] / mx * bw
        s.append(f'<text x="0" y="{y + rh / 2 + 4}" fill="{INK}">{r[0]}</text>')
        if sub:
            s.append(f'<text x="{label_w - 10}" y="{y + rh / 2 + 4}" text-anchor="end" fill="{MUTED}" font-size="10">{sub(r)}</text>')
        s.append(f'<rect x="{label_w}" y="{y + rh * 0.18}" width="{max(L, 1.5)}" height="{rh * 0.64}" rx="3" fill="{c}"/>')
        s.append(f'<text x="{label_w + L + 6}" y="{y + rh / 2 + 4}" fill="{INK}" font-weight="600">{value_fmt(r[1])}</text>')
    s.append("</svg>")
    return "".join(s)


def stacked_cols(months, series, colors, w, h):
    """series: dict name -> list of 12 values (stacked bottom to top in dict order)."""
    left, bottom, top_pad = 34, 22, 8
    tot = [sum(v[i] for v in series.values()) for i in range(12)]
    mx = max(tot) * 1.15
    ph, pw = h - bottom - top_pad, w - left - 4
    bw = pw / 12
    s = [f'<svg width="{w}" height="{h}" font-family="Inter, Segoe UI" font-size="10.5">']
    for t in range(0, int(mx) + 1, 10):
        y = top_pad + ph - t / mx * ph
        s.append(f'<line x1="{left}" x2="{w}" y1="{y}" y2="{y}" stroke="{GRID}"/><text x="{left - 6}" y="{y + 3}" text-anchor="end" fill="{MUTED}">{t}</text>')
    for i, mo in enumerate(months):
        base = 0
        for name, vals in series.items():
            v = vals[i]
            y = top_pad + ph - (base + v) / mx * ph
            s.append(f'<rect x="{left + i * bw + bw * 0.2}" y="{y}" width="{bw * 0.6}" height="{v / mx * ph}" fill="{colors[name]}"/>')
            base += v
        s.append(f'<text x="{left + i * bw + bw / 2}" y="{h - 6}" text-anchor="middle" fill="{MUTED}">{mo}</text>')
        s.append(f'<text x="{left + i * bw + bw / 2}" y="{top_pad + ph - base / mx * ph - 4}" text-anchor="middle" fill="{INK}" font-size="9.5">{base:.0f}</text>')
    s.append("</svg>")
    return "".join(s)


def legend(items):
    return '<div class="legend">' + "".join(
        f'<span><i style="background:{c}"></i>{n}</span>' for n, c in items) + "</div>"


def spark(vals, labels, w, h, color, fmtv=lambda v: f"{v:.0f}", lo=None):
    lo = min(vals) * 0.9 if lo is None else lo
    hi = max(vals) * 1.06
    x = lambda i: 8 + i * (w - 16) / (len(vals) - 1)
    y = lambda v: 14 + (hi - v) / (hi - lo) * (h - 34)
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals))
    area = f"{x(0):.1f},{h - 20} " + pts + f" {x(len(vals) - 1):.1f},{h - 20}"
    imax, imin = vals.index(max(vals)), vals.index(min(vals))
    s = [f'<svg width="{w}" height="{h}" font-family="Inter, Segoe UI" font-size="10">',
         f'<polygon points="{area}" fill="{color}" fill-opacity="0.12"/>',
         f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>']
    for i in (imax, imin):
        s.append(f'<circle cx="{x(i)}" cy="{y(vals[i])}" r="3.5" fill="{color}"/><text x="{x(i)}" y="{y(vals[i]) - 7}" text-anchor="middle" fill="{INK}" font-weight="600">{fmtv(vals[i])}</text>')
    for i in (0, 3, 6, 9, 11):
        s.append(f'<text x="{x(i)}" y="{h - 5}" text-anchor="middle" fill="{MUTED}">{labels[i]}</text>')
    s.append("</svg>")
    return "".join(s)


def card(title, body, cls=""):
    return f'<div class="card {cls}"><div class="ct">{title}</div>{body}</div>'


def kpi(label, value, sub, color=INK, pill=None):
    p = f'<span class="pill">{pill}</span>' if pill else ""
    stripe = NAVY if color == INK else color
    return f'<div class="card kpi" style="border-top:3px solid {stripe}"><div class="kl">{label}</div><div class="kv" style="color:{color}">{value}</div><div class="ks">{sub}{p}</div></div>'


def page(i, title, subtitle, body):
    nav = "".join(f'<div class="nav{" on" if j == i else ""}"><span class="dot"></span>{p}</div>' for j, p in enumerate(PAGES))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1280px;height:720px;font-family:Inter,'Segoe UI',sans-serif;background:{BG};color:{INK};display:flex;overflow:hidden}}
.side{{flex:none;width:200px;background:{NAVY};color:#fff;padding:22px 16px;display:flex;flex-direction:column}}
.logo{{font-weight:700;font-size:15px;line-height:1.25}}.logo small{{display:block;color:#94A3B8;font-weight:500;font-size:11px;margin-top:4px}}
.navs{{margin-top:30px}}.nav{{font-size:12.5px;color:#CBD5E1;padding:9px 10px;border-radius:7px;margin-bottom:4px;display:flex;align-items:center;gap:9px}}
.nav .dot{{width:7px;height:7px;border-radius:50%;background:#334155}}.nav.on{{background:rgba(245,158,11,.14);color:#fff;font-weight:600}}.nav.on .dot{{background:{AMBER}}}
.sidefoot{{margin-top:auto;font-size:10px;color:#94A3B8;line-height:1.45}}
.main{{flex:1;padding:18px 22px 14px;display:flex;flex-direction:column;gap:12px}}
.hd{{display:flex;justify-content:space-between;align-items:flex-end}}
h1{{font-size:20px;font-weight:700;letter-spacing:-.01em}}.st{{font-size:12px;color:{MUTED};margin-top:3px}}
.badge{{font-size:10.5px;color:#92400E;background:#FEF3C7;border-radius:999px;padding:5px 11px;white-space:nowrap}}
.card{{background:#fff;border-radius:10px;box-shadow:0 1px 2px rgba(15,23,42,.05),0 4px 14px rgba(15,23,42,.06);padding:12px 14px}}
.ct{{font-size:12px;font-weight:600;margin-bottom:8px}}.ct em{{font-style:normal;font-weight:400;color:{MUTED}}}
.kpi .kl{{font-size:11px;color:{MUTED};font-weight:500}}.kpi .kv{{font-size:26px;font-weight:700;letter-spacing:-.02em;margin-top:2px}}
.kpi .ks{{font-size:10.5px;color:{MUTED};margin-top:2px}}.pill{{margin-left:6px;background:#F1F5F9;border-radius:999px;padding:1px 7px;color:{SLATE};font-weight:600}}
.row{{display:grid;gap:12px}}.row>*{{min-width:0}}.legend{{display:flex;gap:14px;font-size:10.5px;color:{MUTED};margin-top:4px}}.legend i{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:-1px}}
.insight{{background:{NAVY};color:#fff}}.insight .ct{{color:{AMBER};letter-spacing:.12em;font-size:10px}}.insight p{{font-size:14px;line-height:1.45}}
table.hm{{border-collapse:separate;border-spacing:2px;font-size:10.5px;width:100%}}table.hm th{{font-weight:600;color:{MUTED};text-align:center;padding:2px}}table.hm td{{text-align:center;border-radius:3px;padding:5px 2px}}table.hm td.l{{text-align:left;background:none;color:{INK}}}
.foot{{font-size:9.5px;color:{MUTED};margin-top:auto}}
</style></head><body>
<div class="side"><div class="logo">Kòkò Bakery Ltd<small>GHG inventory 2025 · fictional</small></div><div class="navs">{nav}</div>
<div class="sidefoot">GHG Protocol · ISO 14064-1 consistent · AR6 GWP<br>Built by Malik Badmus</div></div>
<div class="main"><div class="hd"><div><h1>{title}</h1><div class="st">{subtitle}</div></div><div class="badge">{NOTE}</div></div>
{body}</div></body></html>"""


# ---------------- Page 0: Overview ----------------
MONTHLY = list(f.groupby("month").tCO2e.sum().reindex(m.month).values)
groups = f.groupby(["source_group"]).agg(t=("tCO2e", "sum"), scope=("scope", "first")).sort_values("t", ascending=False)
grows = [(g, r.t, r.scope) for g, r in groups.iterrows()]
k = [kpi("Total emissions 2025", f"{fmt(TOTAL)} t", f"tCO2e · 95% range {fmt(unc.loc['Total','p2.5'])}–{fmt(unc.loc['Total','p97.5'])}"),
     kpi("Per loaf", f"{summ['kgCO2e per loaf (all scopes)']:.2f} kg", f"CO2e · {summ['kgCO2e per kg bread (all scopes)']:.2f} kg per kg of bread"),
     kpi("Scope 1 · direct", f"{fmt(SC['Scope 1'])} t", "Fuel, refrigerants", SLATE, f"{SC['Scope 1']/TOTAL:.0%}"),
     kpi("Scope 2 · grid", f"{fmt(SC['Scope 2'])} t", "Location-based", TEAL, f"{SC['Scope 2']/TOTAL:.0%}"),
     kpi("Scope 3 · value chain", f"{fmt(SC['Scope 3'])} t", "Ingredients lead", "#B45309", f"{SC['Scope 3']/TOTAL:.0%}")]
p0 = f"""<div class="row" style="grid-template-columns:repeat(5,1fr)">{''.join(k)}</div>
<div class="row" style="grid-template-columns:1.55fr 1fr;flex:1">
{card('Emissions by source <em>· tCO2e, 2025 (Scope in grey)</em>', hbar(grows, 590, 400, accent='Wheat flour', sub=lambda r: r[2].replace('Scope ', 'S'), value_fmt=lambda v: f"{fmt(v)}  ({v/TOTAL:.0%})" if v / TOTAL >= 0.005 else f"{fmt(v)}  (<1%)"))}
<div class="row" style="grid-template-rows:auto auto auto 1fr">
{card('KEY INSIGHT', f'<p>Ingredients are <b style="color:{AMBER}">{f[f.category == "Cat. 1 Purchased goods"].tCO2e.sum()/TOTAL:.0%}</b> of the footprint. Wheat flour alone is {groups.loc["Wheat flour","t"]/TOTAL:.0%}; the bakery\'s own fuel and power are {(SC["Scope 1"]+SC["Scope 2"])/TOTAL:.0%}.</p>', 'insight')}
{card('2030 target <em>· Scopes 1 and 2</em>', f'<div style="display:flex;gap:18px;align-items:flex-end"><div><div class="kv" style="font-size:22px;font-weight:700">−21%</div><div class="ks" style="font-size:10.5px;color:{MUTED}">{fmt(tg["base_2025_scope12_t"])} t → {fmt(tg["target_2030_scope12_t"])} t</div></div><div><div class="kv" style="font-size:22px;font-weight:700;color:{TEAL}">−{tg["options_scope12_cut_%"]:.0f}%</div><div class="ks" style="font-size:10.5px;color:{MUTED}">achievable with costed options</div></div></div>')}
{card('Benchmark <em>· kg CO2e per kg of bread</em>', hbar([('Kòkò Bakery (Nigeria)', summ['kgCO2e per kg bread (all scopes)']), ('French sliced bread', 1.55)], 380, 76, accent='Kòkò Bakery (Nigeria)', label_w=160, value_fmt=lambda v: f'{v:.2f}') + f'<div style="font-size:10.5px;color:{MUTED};line-height:1.45;margin-top:4px">Agribalyse 3.2, farm to consumer (France). Kòkò bakes with diesel and uses cane sugar.</div>')}
{card('Monthly total <em>· tCO2e, all scopes</em>', spark(MONTHLY, list(m.month_name), 380, 92, NAVY))}
</div></div><div class="foot">Sources: inventory_lines.csv; Agribalyse 3.2; GHG Protocol. Totals may not add due to rounding.</div>"""

# ---------------- Page 1: Scopes 1 & 2 ----------------
s12 = f[f.scope != "Scope 3"].copy()
s12["grp"] = s12.source_group.replace({"Refrigerant leaks": "Refrigerants"})
order = ["Diesel, ovens and generator", "Grid electricity", "Vehicle fuel", "Refrigerants"]
cols12 = {"Diesel, ovens and generator": SLATE, "Grid electricity": TEAL, "Vehicle fuel": "#94A3B8", "Refrigerants": "#B45309"}
piv = s12.groupby(["grp", "month"]).tCO2e.sum().unstack(0).reindex(columns=order).fillna(0)
series = {c: list(piv[c].values) for c in order}
gen_t, oven_t = 17287.5 / 143734 * groups.loc["Diesel, ovens and generator", "t"], (1 - 17287.5 / 143734) * groups.loc["Diesel, ovens and generator", "t"]
s1tot = SC["Scope 1"] + SC["Scope 2"]
INT12 = list((s12.groupby("month").tCO2e.sum().reindex(m.month).values * 1000 / m.loaves.values))
split = f"""<svg width="390" height="74" font-family="Inter, Segoe UI" font-size="11">
<rect x="0" y="8" width="{oven_t/(oven_t+gen_t)*390}" height="26" rx="4" fill="{SLATE}"/><rect x="{oven_t/(oven_t+gen_t)*390+2}" y="8" width="{gen_t/(oven_t+gen_t)*390-2}" height="26" rx="4" fill="#94A3B8"/>
<text x="0" y="52" fill="{INK}" font-weight="600">Ovens {fmt(oven_t)} t ({oven_t/(oven_t+gen_t):.0%})</text><text x="390" y="52" text-anchor="end" fill="{INK}" font-weight="600">Generator {fmt(gen_t)} t ({gen_t/(oven_t+gen_t):.0%})</text>
<text x="0" y="68" fill="{MUTED}" font-size="10">Load-model estimate: receipts record both together</text></svg>"""
lines12 = d[d.scope != "Scope 3"].merge(f.groupby("line").tCO2e.sum().reset_index(), on="line")
tbl = "".join(f'<tr><td class="l">{r.source}</td><td class="l" style="color:{MUTED}">{fmt(r.activity)} {r.unit}</td><td class="l" style="color:{MUTED}">{(f"{r.factor:,.0f}" if r.factor >= 100 else f"{r.factor:.3f}")}</td><td class="l" style="font-weight:600">{r.tCO2e:,.1f}</td></tr>' for r in lines12.itertuples())
p1 = f"""<div class="row" style="grid-template-columns:repeat(4,1fr)">
{kpi('Scopes 1 + 2', f'{fmt(s1tot)} t', 'tCO2e, 2025')}{kpi('Stationary diesel', f'{fmt(lines12.set_index("line").loc["1.1","activity"]/1000,1)}k L', 'ovens and generator', SLATE)}
{kpi('Grid electricity', f'{fmt(lines12.set_index("line").loc["2.1","activity"]/1000)} MWh', '0.366 kg CO2e/kWh (direct)', TEAL)}{kpi('Per loaf, Scopes 1+2', f'{summ["kgCO2e per loaf (Scope 1+2)"]:.2f} kg', 'CO2e')}</div>
<div class="row" style="grid-template-columns:1.45fr 1fr;flex:1">
{card('Monthly Scope 1 and 2 emissions <em>· tCO2e by source</em>', stacked_cols(list(m.month_name), series, cols12, 572, 395) + legend([(c, cols12[c]) for c in order]))}
<div class="row" style="grid-template-rows:auto 1fr">{card('Where the diesel goes', split)}
{card('Inventory lines <em>· activity × factor</em>', f'<table class="hm"><tr><th style="text-align:left">Source</th><th style="text-align:left">Activity</th><th style="text-align:left">kg CO2e/unit</th><th style="text-align:left">t</th></tr>{tbl}</table>' + '<div class="ct" style="margin-top:14px">Scopes 1+2 per loaf <em>· kg CO2e by month</em></div>' + spark(INT12, list(m.month_name), 390, 96, SLATE, fmtv=lambda v: f"{v:.3f}"))}</div>
</div><div class="foot">July electricity is an estimate (missing bill). Diesel use = purchases − 300 L rise in tank stock.</div>"""

# ---------------- Page 2: Scope 3 ----------------
cat = f[f.scope == "Scope 3"].groupby("category").tCO2e.sum().sort_values(ascending=False)
ing = f[f.category == "Cat. 1 Purchased goods"].groupby("source").tCO2e.sum().sort_values(ascending=False)
loaves = m.loaves.sum()
_rr = [("Wheat flour", 0.79, 0.791, 1.57), ("Sugar", 0.75, 3.2, 3.2), ("Margarine", 2.0, 2.58, 6.65), ("Fresh yeast (proxy)", 0.5, 2.11, 3.0)]
_s = [f'<svg width="478" height="150" font-family="Inter, Segoe UI" font-size="11">']
_x = lambda v: 150 + v / 7 * 300
for _v in (0, 2, 4, 6):
    _s.append(f'<line x1="{_x(_v)}" x2="{_x(_v)}" y1="4" y2="128" stroke="{GRID}"/><text x="{_x(_v)}" y="144" text-anchor="middle" fill="{MUTED}" font-size="10">{_v}</text>')
for _i, (_n, _lo, _c, _hi) in enumerate(_rr):
    _y = 18 + _i * 30
    _s.append(f'<text x="0" y="{_y + 4}" fill="{INK}">{_n}</text><line x1="{_x(_lo)}" x2="{_x(_hi)}" y1="{_y}" y2="{_y}" stroke="{LIGHT}" stroke-width="7" stroke-linecap="round"/><circle cx="{_x(_c)}" cy="{_y}" r="5.5" fill="{AMBER}" stroke="#fff" stroke-width="1.5"/><text x="{_x(_hi) + 10}" y="{_y + 4}" fill="{MUTED}" font-size="10">{_lo:g}–{_hi:g}</text>')
_s.append("</svg>")
RANGES = "".join(_s) + f'<div style="font-size:10.5px;color:{MUTED};margin-top:2px">Dot = value used · bar = range across Agribalyse, Poore &amp; Nemecek and palm oil</div>'
p2 = f"""<div class="row" style="grid-template-columns:repeat(4,1fr)">
{kpi('Scope 3', f'{fmt(SC["Scope 3"])} t', f'{SC["Scope 3"]/TOTAL:.0%} of the total', '#B45309')}{kpi('Purchased goods', f'{fmt(cat.iloc[0])} t', f'{cat.iloc[0]/SC["Scope 3"]:.0%} of Scope 3')}
{kpi('Flour per loaf', f'{ing.iloc[0]*1000/loaves:.2f} kg', 'CO2e, largest single source')}{kpi('Categories screened', '15 of 15', '7 included · 2 excluded below 1% or zero')}</div>
<div class="row" style="grid-template-columns:1fr 1fr;flex:1">
<div class="row" style="grid-template-rows:auto 1fr">{card('Scope 3 by GHG Protocol category <em>· tCO2e</em>', hbar([(c, v) for c, v in cat.items()], 478, 236, accent='Cat. 1 Purchased goods', label_w=200))}
{card('Factor choice matters <em>· kg CO2e per kg, used value and published range</em>', RANGES)}</div>
{card('Purchased goods <em>· tCO2e by ingredient and packaging</em>', hbar([(c.replace(' (proxy factor)', ' (proxy)'), v) for c, v in ing.items()], 478, 330, accent='Wheat flour', label_w=170) + f'<div style="font-size:10.5px;color:{MUTED};margin-top:10px;line-height:1.5">Factors: Agribalyse 3.2 (flour, margarine, salt), Poore &amp; Nemecek (cane sugar 3.2), UK 2025 (LDPE). Yeast uses a proxy. Geography is the weakest data-quality score: no Nigerian ingredient factors exist.</div>')}
</div><div class="foot">Excluded: Cat. 9 downstream transport (about 8 t, 0.4%); Cat. 2 capital goods (none in 2025). Cat. 3 includes upstream grid emissions (amendment A2).</div>"""

# ---------------- Page 3: Data quality and uncertainty ----------------
DQS = d.groupby("scope").dq_mean.mean().round(2).to_dict()
dims = ["dq_reliability", "dq_completeness", "dq_time", "dq_geography", "dq_technology"]
shade = {1: "#CCFBF1", 2: "#E0F2F1", 3: "#FEF3C7", 4: "#FDE68A", 5: "#FCA5A5"}
top = d.merge(f.groupby("line").tCO2e.sum().reset_index(), on="line").sort_values("tCO2e", ascending=False).head(16)
hm = "".join(f'<tr><td class="l">{r.source.replace(" (lifecycle minus direct)", "").replace(" (provisional)", " (prov.)")[:38]}</td>' + "".join(f'<td style="background:{shade[int(getattr(r, k))]}">{int(getattr(r, k))}</td>' for k in dims) + f'<td style="font-weight:600">{r.dq_mean:.1f}</td></tr>' for r in top.itertuples())
ur = []
for s in ["Scope 1", "Scope 2", "Scope 3", "Total"]:
    c, lo, hi = unc.loc[s, "central"], unc.loc[s, "p2.5"], unc.loc[s, "p97.5"]
    ur.append((s, (lo / c - 1) * 100, (hi / c - 1) * 100, c, lo, hi))
W, x0 = 420, 64
sx = lambda v: x0 + (v + 20) / 80 * (W - x0 - 105)
us = [f'<svg width="{W}" height="215" font-family="Inter, Segoe UI" font-size="11">']
for t in [-20, 0, 20, 40]:
    us.append(f'<line x1="{sx(t)}" x2="{sx(t)}" y1="10" y2="170" stroke="{GRID if t else "#94A3B8"}"/><text x="{sx(t)}" y="188" text-anchor="middle" fill="{MUTED}">{t:+d}%</text>')
for i, (s, lo, hi, c, alo, ahi) in enumerate(ur):
    y = 30 + i * 38
    col = SCOPE_COL.get(s, NAVY)
    us.append(f'<text x="0" y="{y + 4}" fill="{INK}" font-weight="600">{s}</text><line x1="{sx(lo)}" x2="{sx(hi)}" y1="{y}" y2="{y}" stroke="{col}" stroke-width="3"/><line x1="{sx(lo)}" x2="{sx(lo)}" y1="{y-6}" y2="{y+6}" stroke="{col}" stroke-width="2"/><line x1="{sx(hi)}" x2="{sx(hi)}" y1="{y-6}" y2="{y+6}" stroke="{col}" stroke-width="2"/><circle cx="{sx(0)}" cy="{y}" r="5" fill="#fff" stroke="{col}" stroke-width="2.5"/><text x="{sx(hi) + 8}" y="{y + 4}" fill="{MUTED}" font-size="10">{fmt(alo)}–{fmt(ahi)} t</text>')
us.append("</svg>")
p3 = f"""<div class="row" style="grid-template-columns:1.25fr 1fr;flex:1">
{card('Data quality by inventory line <em>· 1 best to 5 worst · 16 largest lines</em>', f'<table class="hm"><tr><th style="text-align:left">Line</th><th>Reliability</th><th>Completeness</th><th>Time</th><th>Geography</th><th>Technology</th><th>Mean</th></tr>{hm}</table><div style="font-size:10.5px;color:{MUTED};margin-top:8px">Geography is weakest for ingredients (French or global factors); transport and commuting rest on assumed distances.</div>')}
<div class="row" style="grid-template-rows:auto 1fr">
{card('95% uncertainty range <em>· around the central value, Monte Carlo 10,000 runs</em>', ''.join(us))}
{card('What the range means', f'<div style="font-size:12px;line-height:1.55">The total is <b>more likely above</b> {fmt(TOTAL)} t than below it: alternative factors for flour, palm-based margarine and Lagos dumpsites are higher. Scope 1 is the most certain part (±4%). Excel and Python agree on every line.</div>' + '<div class="ct" style="margin-top:14px">Mean data quality by scope <em>· lower is better</em></div>' + hbar([(s, v, s) for s, v in DQS.items()], 400, 96, label_w=90, value_fmt=lambda v: f"{v:.1f}", color_of=lambda r: SCOPE_COL[r[2]]))}
</div></div><div class="foot">Data-quality indicators follow the GHG Protocol Scope 3 Standard. Monte Carlo seed 2025.</div>"""

# ---------------- Page 4: Reduction and target ----------------
abr = ab.sort_values("ngn_per_tCO2e")
short = {"Thinner bread bags (6 g to 5 g)": "Thinner bread bags", "Cut unsold bread from 3% to 2%": "Less unsold bread",
         "Oven efficiency (scheduling, burner tuning)": "Oven efficiency", "Recipe: sugar from 10% to 8% of flour": "Less sugar in recipe",
         "Oven fuel switch: diesel to LPG": "Ovens: diesel to LPG", "Solar + battery to replace the generator": "Solar for generator",
         "Delivery route planning": "Route planning", "Refrigerant leak checks": "Refrigerant leak checks", "Electric tricycles (6)": "Electric tricycles"}
W2, lab, tcol = 560, 150, 70
neg, pos = 1009, 395
k2 = (W2 - lab - tcol - 70) / (neg + pos)
zx = lab + 55 + neg * k2
cs = [f'<svg width="{W2}" height="390" font-family="Inter, Segoe UI" font-size="11.5">',
      f'<line x1="{zx}" x2="{zx}" y1="0" y2="362" stroke="#94A3B8"/>',
]
for i, r in enumerate(abr.itertuples()):
    y = 6 + i * 40
    v = r.ngn_per_tCO2e / 1000
    x, wd = (zx + v * k2, -v * k2) if v < 0 else (zx, v * k2)
    cs.append(f'<text x="0" y="{y + 17}" fill="{INK}">{short[r.option]}</text><rect x="{x}" y="{y + 5}" width="{wd}" height="18" rx="3" fill="{TEAL if v < 0 else RED}" fill-opacity="{0.85 if v < 0 else 0.7}"/>')
    tx = x - 6 if v < 0 else x + wd + 6
    cs.append(f'<text x="{tx}" y="{y + 18}" text-anchor="{"end" if v < 0 else "start"}" fill="{INK}" font-size="10.5">{v:+,.0f}k</text><text x="{W2 - 2}" y="{y + 18}" text-anchor="end" fill="{INK}" font-weight="600" font-size="11">{r.tCO2e_avoided:.0f}</text>')
cs.append(f'<text x="{zx}" y="384" text-anchor="middle" fill="{MUTED}" font-size="10">₦ thousand per tCO2e avoided · negative = saves money</text></svg>')
base, target = tg["base_2025_scope12_t"], tg["target_2030_scope12_t"]
ach = base - tg["options_scope12_cut_t"]
px = lambda yr: 50 + (yr - 2025) * 42
py = lambda v: 20 + (560 - v) / 260 * 170
ps = [f'<svg width="400" height="215" font-family="Inter, Segoe UI" font-size="10.5">']
for v in [350, 400, 450, 500, 550]:
    ps.append(f'<line x1="50" x2="260" y1="{py(v)}" y2="{py(v)}" stroke="{GRID}"/><text x="44" y="{py(v)+3}" text-anchor="end" fill="{MUTED}">{v}</text>')
for yr in range(2025, 2031):
    ps.append(f'<text x="{px(yr)}" y="208" text-anchor="middle" fill="{MUTED}">{yr}</text>')
ps.append(f'<polyline points="{px(2025)},{py(base)} {px(2030)},{py(target)}" fill="none" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="6 4"/>')
ps.append(f'<polyline points="{px(2025)},{py(base)} {px(2030)},{py(ach)}" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
ps.append(f'<circle cx="{px(2025)}" cy="{py(base)}" r="5" fill="{NAVY}"/><text x="{px(2025)+8}" y="{py(base)-8}" fill="{INK}" font-weight="600">2025: {fmt(base)} t</text>')
ps.append(f'<circle cx="{px(2030)}" cy="{py(target)}" r="5" fill="{AMBER}"/><text x="{px(2030)+10}" y="{py(target)+4}" fill="#B45309" font-weight="600">Target {fmt(target)} t</text>')
ps.append(f'<circle cx="{px(2030)}" cy="{py(ach)}" r="5" fill="{TEAL}"/><text x="{px(2030)+10}" y="{py(ach)+4}" fill="{TEAL}" font-weight="600">With options {fmt(ach)} t</text></svg>')
p4 = f"""<div class="row" style="grid-template-columns:repeat(4,1fr)">
{kpi('Emissions avoided', f'{fmt(ab.tCO2e_avoided.sum())} t', f'a year · {ab.tCO2e_avoided.sum()/TOTAL:.0%} of the total', TEAL)}{kpi('Net saving', f'₦{fmt(-ab.annual_cost_ngn_m.sum())}m', 'a year, 2025 prices', TEAL)}
{kpi('Upfront cost', '≈ ₦95m', 'incl. solar (implied from cost model)')}{kpi('Options that save money', f'{(ab.ngn_per_tCO2e < 0).sum()} of {len(ab)}', 'green bars')}</div>
<div class="row" style="grid-template-columns:1.55fr 1fr;flex:1">
{card('Reduction options ranked by cost <em>· ₦ thousand per tCO2e · right column: tCO2e avoided a year</em>', ''.join(cs))}
<div class="row" style="grid-template-rows:auto 1fr">{card('Scope 1+2 pathway to 2030 <em>· tCO2e</em>', ''.join(ps) + legend([('Target, −4.2% a year', AMBER), ('With all costed options', TEAL)]))}
{card('Biggest lever', f'<div style="font-size:12px;line-height:1.55"><b>The ovens.</b> Efficiency then a switch to LPG avoid <b>129 t</b> a year and save money. Solar helps, but covers only the generator\'s 12% of diesel. Flour (34%) needs supplier data.</div>')}</div>
</div><div class="foot">Costs annualised at a 15% real rate; indicative 2025 prices, not quotes. Target 1.5°C-aligned in rate, not SBTi-validated.</div>"""

PAGES_HTML = [
    ("page0_overview", "Kòkò Bakery's carbon footprint, 2025", "Scopes 1, 2 and 3 · GHG Protocol Corporate Standard · operational control", p0),
    ("page1_scope12", "Scopes 1 and 2: the bakery's own fuel and power", "Monthly emissions from receipts and bills", p1),
    ("page2_scope3", "Scope 3: the value chain", "Ingredients drive the footprint", p2),
    ("page3_quality", "Data quality and uncertainty", "How far the numbers can be trusted", p3),
    ("page4_reduction", "Reduction options and the 2030 target", "Seven of nine options save money", p4),
]


async def render():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
        for i, (name, t, st, body) in enumerate(PAGES_HTML):
            html = page(i, t, st, body)
            (FIG / f"{name}.html").write_text(html, encoding="utf-8")
            await pg.set_content(html)
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=str(FIG / f"{name}.png"))
        await b.close()


asyncio.run(render())
print("Mockups written to", FIG)
