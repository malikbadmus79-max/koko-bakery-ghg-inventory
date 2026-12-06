"""Render the 5 approved-design mockups for the Power BI dashboard (figures/mockups/).

Every number is read from data/powerbi and outputs/. Each visual maps to a standard Power BI
visual named in docs/dashboard_spec.md.

Run:  python src/mockups.py   (needs Playwright with Chromium; also writes figures/icons/)
The font is Inter, which must be installed: without it the pages render in Segoe UI and differ from the
approved PNGs throughout.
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
EYEBROW = ["OVERVIEW", "SCOPES 1 & 2", "SCOPE 3", "DATA QUALITY", "REDUCTION & TARGET"]
PAGES = ["Overview", "Scopes 1 & 2", "Scope 3", "Data quality", "Reduction & target"]


ICON = {  # 24x24 line icons (Power BI: image visuals from figures/icons/*.svg)
    "cloud": "M7 18h10a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.2 9.2 4.4 4.4 0 0 0 7 18z",
    "loaf": "M4.5 11.5A4.5 4.5 0 0 1 9 7h6a4.5 4.5 0 0 1 2 8.5V19H6.5v-3.5a4.5 4.5 0 0 1-2-4z M9 11v4 M12 11v4 M15 11v4",
    "flame": "M12 3c1 3 4.5 4.5 4.5 9a4.5 4.5 0 0 1-9 0c0-2.2 1.2-3.6 2-4.5.4 1.6 1.4 2.3 2.2 2.3 0-2.3-.6-4.6.3-6.8z",
    "bolt": "M13 3 5 14h6l-1 7 8-11h-6l1-7z",
    "link": "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1 M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1",
    "leaf": "M5 19c0-8.3 6-14 14-14 0 8-5.7 14-14 14z M5 19l7.5-7.5",
    "coin": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M9 8v8 M15 8v8 M9 8l6 8 M7.5 11h9 M7.5 13h9",
    "box": "M4 8l8-4 8 4v8l-8 4-8-4z M4 8l8 4 8-4 M12 12v8",
    "check": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M8 12.5l2.7 2.7L16 9.8",
    "drop": "M12 3s6 6.4 6 11a6 6 0 0 1-12 0c0-4.6 6-11 6-11z",
    "wheat": "M12 21V6 M12 10c-2.2 0-4-1.8-4-4 2.2 0 4 1.8 4 4zm0 0c2.2 0 4-1.8 4-4-2.2 0-4 1.8-4 4zm0 5c-2.2 0-4-1.8-4-4 2.2 0 4 1.8 4 4zm0 0c2.2 0 4-1.8 4-4-2.2 0-4 1.8-4 4z",
    "list": "M9 6h11 M9 12h11 M9 18h11 M4.5 6h.01 M4.5 12h.01 M4.5 18h.01",
    "home": "M4 11l8-7 8 7v9H4z M10 20v-6h4v6",
    "shield": "M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z M8.5 12l2.5 2.5 4.5-4.5",
    "trend": "M3 7l6 6 4-4 8 8 M15 17h6v-6",
    "target": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10z M12 11a1 1 0 1 0 0 2 1 1 0 0 0 0-2z",
}
TINT = {SLATE: "#EEF1F5", TEAL: "#E6F6F4", "#B45309": "#FEF3E2", AMBER: "#FEF3E2", NAVY: "#EEF1F5", "#0F172A": "#EEF1F5"}
CHIP = {"S1": ("#EEF1F5", SLATE), "S2": ("#DDF4F1", "#0F766E"), "S3": ("#FEF3E2", "#B45309")}


def icon(name, color, size=16, sw=1.8):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"><path d="{ICON[name]}"/></svg>')


def fmt(v, d=0):
    return f"{v:,.{d}f}"


def fmt_t(v):
    return f"{v:,.1f}" if abs(v) < 10 else f"{v:,.0f}"


# ---------------- SVG helpers ----------------
def hbar(rows, w, h, accent=None, label_w=190, value_fmt=fmt_t, color_of=None, sub=None, track=False):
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
            bg, fg = CHIP[sub(r)]
            s.append(f'<rect x="{label_w - 34}" y="{y + rh / 2 - 8}" width="24" height="16" rx="8" fill="{bg}"/><text x="{label_w - 22}" y="{y + rh / 2 + 3.5}" text-anchor="middle" fill="{fg}" font-size="9.5" font-weight="700">{sub(r)}</text>')
        bh = min(rh * 0.62, 20)
        s.append(f'<rect x="{label_w}" y="{y + (rh - bh) / 2}" width="{bw}" height="{bh}" rx="4" fill="#F3F5F8"/>' if track else "")
        s.append(f'<rect x="{label_w}" y="{y + (rh - bh) / 2}" width="{max(L, 3)}" height="{bh}" rx="4" fill="{c}"/>')
        s.append(f'<text x="{label_w + (bw if track else L) + 8}" y="{y + rh / 2 + 4}" fill="{INK}" font-weight="600">{value_fmt(r[1])}</text>')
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
         f'<defs><linearGradient id="g{abs(hash(pts)) % 99999}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity=".22"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>',
         f'<polygon points="{area}" fill="url(#g{abs(hash(pts)) % 99999})"/>',
         f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linejoin="round"/>']
    for i in (imax, imin):
        s.append(f'<circle cx="{x(i)}" cy="{y(vals[i])}" r="4" fill="#fff" stroke="{color}" stroke-width="2.2"/><text x="{x(i)}" y="{y(vals[i]) - 7}" text-anchor="middle" fill="{INK}" font-weight="600">{fmtv(vals[i])}</text>')
    for i in (0, 3, 6, 9, 11):
        s.append(f'<text x="{x(i)}" y="{h - 5}" text-anchor="middle" fill="{MUTED}">{labels[i]}</text>')
    s.append("</svg>")
    return "".join(s)


def card(title, body, cls=""):
    return f'<div class="card {cls}"><div class="ct">{title}</div>{body}</div>'


def kpi(label, value, sub, color=INK, pill=None, ic="cloud", share=None):
    p = f'<span class="pill" style="background:{TINT.get(color, "#EEF1F5")};color:{color}">{pill}</span>' if pill else ""
    c = NAVY if color == INK else color
    bar = (f'<div class="track"><div style="width:{share * 100:.1f}%;background:{c}"></div></div>' if share is not None else "")
    return (f'<div class="card kpi"><div class="kh"><span class="ic" style="background:{TINT.get(color, "#EEF1F5")}">{icon(ic, c)}</span>'
            f'<span class="kl">{label}</span>{p}</div><div class="kv" style="color:{color}">{value}</div><div class="ks">{sub}</div>{bar}</div>')


def hero(total, lo, hi, per_loaf, per_kg, sc):
    cols = {"Scope 1": "#8394AD", "Scope 2": "#2DD4BF", "Scope 3": AMBER}
    segs = "".join(f'<div style="flex:{v};background:{cols[k]}"></div>' for k, v in sc.items())
    leg = "".join(f'<span><i style="background:{cols[k]}"></i>{k} <b>{fmt(v)} t</b> {v / total:.0%}</span>' for k, v in sc.items())
    return (f'<div class="card hero"><div class="hl">TOTAL EMISSIONS · 2025</div>'
            f'<div class="hv">{fmt(total)}<small> tCO2e</small></div>'
            f'<div class="hs">95% range {fmt(lo)}–{fmt(hi)} t &nbsp;·&nbsp; <b>{per_loaf:.2f} kg</b> per loaf &nbsp;·&nbsp; <b>{per_kg:.2f} kg</b> per kg of bread</div>'
            f'<div class="split">{segs}</div><div class="hleg">{leg}</div></div>')


def page(i, title, subtitle, body):
    nav = "".join(f'<div class="nav{" on" if j == i else ""}">{icon(ic, AMBER if j == i else "#94A3B8", 15)}{p}</div>' for j, (p, ic) in enumerate(zip(PAGES, ["home", "flame", "link", "shield", "trend"])))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1280px;height:720px;font-family:Inter,'Segoe UI',sans-serif;background:#F2F4F7;color:{INK};display:flex;overflow:hidden;-webkit-font-smoothing:antialiased}}
.side{{flex:none;width:200px;background:{NAVY};color:#fff;padding:20px 14px 18px;display:flex;flex-direction:column}}
.brand{{display:flex;gap:10px;align-items:center}}.mark{{width:34px;height:34px;border-radius:9px;background:{AMBER};display:grid;place-items:center;flex:none}}
.logo{{font-weight:700;font-size:14.5px;line-height:1.2}}.logo small{{display:block;color:#94A3B8;font-weight:500;font-size:10.5px;margin-top:2px}}
.navs{{margin-top:28px}}.nav{{font-size:12.5px;color:#CBD5E1;padding:9px 10px;border-radius:8px;margin-bottom:3px;display:flex;align-items:center;gap:10px}}
.nav.on{{background:rgba(245,158,11,.13);color:#fff;font-weight:600;box-shadow:inset 3px 0 0 {AMBER}}}
.yr{{margin-top:auto;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);border-radius:10px;padding:10px 12px;font-size:10px;color:#94A3B8;line-height:1.5}}.yr b{{color:#fff;font-size:12px;display:block;margin-bottom:2px}}
.sidefoot{{margin-top:12px;font-size:9.5px;color:#64748B;line-height:1.45}}
.main{{flex:1;padding:13px 22px 10px;display:flex;flex-direction:column;gap:10px;min-width:0}}
.hd{{display:flex;justify-content:space-between;align-items:flex-end}}
.eb{{font-size:9.5px;font-weight:700;letter-spacing:.14em;color:#B45309;margin-bottom:1px}}
h1{{font-size:21px;font-weight:750;letter-spacing:-.02em}}.st{{font-size:12px;color:{MUTED};margin-top:2px}}
.badge{{font-size:10.5px;color:#92400E;background:#FEF3C7;border:1px solid #FDE68A;border-radius:999px;padding:4px 11px;white-space:nowrap;display:flex;gap:6px;align-items:center}}
.card{{background:#fff;border-radius:12px;border:1px solid #E8ECF1;box-shadow:0 1px 2px rgba(15,23,42,.04),0 6px 18px -6px rgba(15,23,42,.08);padding:12px 14px}}
.ct{{font-size:12.5px;font-weight:650;margin-bottom:8px;letter-spacing:-.005em}}.ct em{{font-style:normal;font-weight:400;color:{MUTED}}}
.kpi{{padding:11px 14px 12px}}.kh{{display:flex;align-items:center;gap:8px}}.ic{{width:26px;height:26px;border-radius:7px;display:grid;place-items:center;flex:none}}
.kpi .kl{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:11px;color:{MUTED};font-weight:550}}.kpi .kv{{font-size:27px;font-weight:750;letter-spacing:-.03em;margin-top:6px;line-height:1.05}}
.kpi .ks{{font-size:10.5px;color:{MUTED};margin-top:3px}}.pill{{margin-left:auto;border-radius:999px;padding:2px 8px;font-size:10.5px;font-weight:700}}
.track{{height:4px;border-radius:4px;background:#EEF1F5;margin-top:8px;overflow:hidden}}.track div{{height:100%;border-radius:4px}}
.hero{{background:{NAVY};border:none;color:#fff;padding:11px 18px;position:relative;overflow:hidden}}
.hero:after{{content:"";position:absolute;right:-60px;top:-80px;width:220px;height:220px;border-radius:50%;background:radial-gradient(circle,rgba(245,158,11,.22),rgba(245,158,11,0) 70%)}}
.hl{{font-size:10px;letter-spacing:.14em;color:{AMBER};font-weight:700}}.hv{{font-size:33px;font-weight:800;letter-spacing:-.035em;line-height:1.1;margin-top:2px}}.hv small{{font-size:14px;font-weight:500;color:#94A3B8;letter-spacing:0}}
.hs{{font-size:11px;color:#CBD5E1;margin-top:1px}}.hs b{{color:#fff}}
.split{{display:flex;gap:3px;height:8px;margin-top:8px;border-radius:5px;overflow:hidden}}.hleg{{display:flex;gap:14px;white-space:nowrap;font-size:10.5px;color:#CBD5E1;margin-top:7px}}.hleg i{{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:5px}}.hleg b{{color:#fff}}
.row{{display:grid;gap:10px}}.row>*{{min-width:0}}.legend{{display:flex;gap:14px;font-size:10.5px;color:{MUTED};margin-top:4px}}.legend i{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:-1px}}
.insight{{background:linear-gradient(135deg,{NAVY},#1B2B44);border:none;color:#fff}}.insight .ct{{color:{AMBER};letter-spacing:.14em;font-size:10px;font-weight:700;display:flex;gap:6px;align-items:center}}.insight p{{font-size:13.5px;line-height:1.42}}
table.hm{{border-collapse:separate;border-spacing:2px;font-size:10.5px;width:100%}}table.hm th{{font-weight:600;color:{MUTED};text-align:center;padding:2px}}table.hm td{{text-align:center;border-radius:4px;padding:5px 2px}}.dq td{{padding:6.6px 2px!important}}table.hm td.l{{text-align:left;background:none;color:{INK}}}
.foot{{font-size:9.5px;color:{MUTED};margin-top:auto}}
</style></head><body>
<div class="side"><div class="brand"><div class="mark">{icon("wheat", NAVY, 20, 2)}</div><div class="logo">Kòkò Bakery Ltd<small>Fictional · Lagos</small></div></div><div class="navs">{nav}</div>
<div class="yr"><b>Inventory year 2025</b>Base year 2025<br>AR6 GWP-100 · op. control</div>
<div class="sidefoot">GHG Protocol · ISO 14064-1<br>Built by Malik Badmus</div></div>
<div class="main"><div class="hd"><div><div class="eb">{EYEBROW[i]}</div><h1>{title}</h1><div class="st">{subtitle}</div></div><div class="badge">{icon("shield", "#B45309", 13)}{NOTE}</div></div>
{body}</div></body></html>"""


# ---------------- Page 0: Overview ----------------
MONTHLY = list(f.groupby("month").tCO2e.sum().reindex(m.month).values)
groups = f.groupby(["source_group"]).agg(t=("tCO2e", "sum"), scope=("scope", "first")).sort_values("t", ascending=False)
grows = [(g, r.t, r.scope) for g, r in groups.iterrows()]
k = [hero(TOTAL, unc.loc['Total', 'p2.5'], unc.loc['Total', 'p97.5'], summ['kgCO2e per loaf (all scopes)'], summ['kgCO2e per kg bread (all scopes)'], SC.to_dict()),
     kpi("Scope 1", f"{fmt(SC['Scope 1'])} t", "Direct · fuel and refrigerants", SLATE, f"{SC['Scope 1']/TOTAL:.0%}", "flame", SC['Scope 1']/TOTAL),
     kpi("Scope 2", f"{fmt(SC['Scope 2'])} t", "Grid electricity · location-based", TEAL, f"{SC['Scope 2']/TOTAL:.0%}", "bolt", SC['Scope 2']/TOTAL),
     kpi("Scope 3", f"{fmt(SC['Scope 3'])} t", "Value chain · ingredients lead", "#B45309", f"{SC['Scope 3']/TOTAL:.0%}", "link", SC['Scope 3']/TOTAL)]
p0 = f"""<div class="row" style="grid-template-columns:2fr 1fr 1fr 1fr">{''.join(k)}</div>
<div class="row" style="grid-template-columns:1.55fr 1fr;flex:1">
{card('Emissions by source <em>· tCO2e, 2025 · chip = scope</em>', hbar(grows, 590, 392, accent='Wheat flour', sub=lambda r: r[2].replace('Scope ', 'S'), value_fmt=lambda v: f"{fmt(v)}  ({v/TOTAL:.0%})" if v / TOTAL >= 0.005 else f"{fmt(v)}  (<1%)"))}
<div class="row" style="grid-template-rows:auto auto auto 1fr">
{card(icon('bolt', AMBER, 12, 2.2) + 'KEY INSIGHT', f'<p>Ingredients are <b style="color:{AMBER}">{f[f.category == "Cat. 1 Purchased goods"].tCO2e.sum()/TOTAL:.0%}</b> of the footprint. Wheat flour alone is {groups.loc["Wheat flour","t"]/TOTAL:.0%}; the bakery\'s own fuel and power are {(SC["Scope 1"]+SC["Scope 2"])/TOTAL:.0%}.</p>', 'insight')}
{card('2030 target <em>· Scopes 1 and 2</em>', f'<div style="display:flex;gap:22px;align-items:flex-end"><div><div style="font-size:22px;font-weight:750;letter-spacing:-.02em">−21%</div><div style="font-size:10.5px;color:{MUTED}">{fmt(tg["base_2025_scope12_t"])} t → {fmt(tg["target_2030_scope12_t"])} t</div></div><div><div style="font-size:22px;font-weight:750;letter-spacing:-.02em;color:{TEAL}">−{tg["options_scope12_cut_%"]:.0f}%</div><div style="font-size:10.5px;color:{MUTED}">possible with costed options</div></div></div><div style="position:relative;height:6px;border-radius:4px;background:#DDF4F1;margin-top:9px"><div style="position:absolute;inset:0;border-radius:4px;background:{TEAL}"></div><div style="position:absolute;left:{tg["required_cut_t"]/tg["options_scope12_cut_t"]*100:.1f}%;top:-4px;width:2px;height:14px;background:{AMBER}"></div></div><div style="position:relative;height:14px;font-size:10px;color:{MUTED};margin-top:4px"><span style="position:absolute;left:{tg["required_cut_t"]/tg["options_scope12_cut_t"]*100:.1f}%;transform:translateX(calc(-100% + 5px));color:#B45309;font-weight:600;white-space:nowrap">needed {fmt(tg["required_cut_t"])} t ▲</span></div><div style="font-size:10px;color:{MUTED};text-align:right;margin-top:-14px">options {fmt(tg["options_scope12_cut_t"])} t</div>')}
{card('Benchmark <em>· kg CO2e per kg of bread (Agribalyse 3.2, France)</em>', hbar([('Kòkò Bakery (Nigeria)', summ['kgCO2e per kg bread (all scopes)']), ('French sliced bread', 1.55)], 380, 60, accent='Kòkò Bakery (Nigeria)', label_w=160, value_fmt=lambda v: f'{v:.2f}'))}
{card('Monthly total <em>· tCO2e, all scopes</em>', spark(MONTHLY, list(m.month_name), 380, 60, NAVY))}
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
{kpi('Scopes 1 + 2', f'{fmt(s1tot)} t', f'tCO2e · {s1tot/TOTAL:.0%} of the total', ic='flame', share=s1tot/TOTAL)}{kpi('Stationary diesel', f'{fmt(lines12.set_index("line").loc["1.1","activity"]/1000,1)}k L', 'ovens and generator', SLATE, ic='drop')}
{kpi('Grid electricity', f'{fmt(lines12.set_index("line").loc["2.1","activity"]/1000)} MWh', '0.366 kg CO2e/kWh (direct)', TEAL, ic='bolt')}{kpi('Per loaf, Scopes 1+2', f'{summ["kgCO2e per loaf (Scope 1+2)"]:.2f} kg', 'CO2e per loaf', ic='loaf')}</div>
<div class="row" style="grid-template-columns:1.45fr 1fr;flex:1">
{card('Monthly Scope 1 and 2 emissions <em>· tCO2e by source</em>', stacked_cols(list(m.month_name), series, cols12, 572, 378) + legend([(c, cols12[c]) for c in order]))}
<div class="row" style="grid-template-rows:auto 1fr">{card('Where the diesel goes', split)}
{card('Inventory lines <em>· activity × factor</em>', f'<table class="hm"><tr><th style="text-align:left">Source</th><th style="text-align:left">Activity</th><th style="text-align:left">kg CO2e/unit</th><th style="text-align:left">t</th></tr>{tbl}</table>' + '<div class="ct" style="margin-top:14px">Scopes 1+2 per loaf <em>· kg CO2e by month</em></div>' + spark(INT12, list(m.month_name), 390, 96, SLATE, fmtv=lambda v: f"{v:.3f}"))}</div>
</div><div class="foot">July electricity is an estimate (missing bill). Diesel use = purchases − 300 L rise in tank stock.</div>"""

# ---------------- Page 2: Scope 3 ----------------
cat = f[f.scope == "Scope 3"].groupby("category").tCO2e.sum().sort_values(ascending=False)
ing = f[f.category == "Cat. 1 Purchased goods"].groupby("source").tCO2e.sum().sort_values(ascending=False)
loaves = m.loaves.sum()
_rr = [("Wheat flour", 0.79, 0.791, 1.57), ("Sugar", 0.75, 3.2, 3.2), ("Margarine", 2.0, 2.58, 6.65), ("Fresh yeast (proxy)", 0.5, 2.11, 3.0)]
_s = [f'<svg width="478" height="146" font-family="Inter, Segoe UI" font-size="11">']
_x = lambda v: 150 + v / 7 * 300
for _v in (0, 2, 4, 6):
    _s.append(f'<line x1="{_x(_v)}" x2="{_x(_v)}" y1="4" y2="128" stroke="{GRID}"/><text x="{_x(_v)}" y="144" text-anchor="middle" fill="{MUTED}" font-size="10">{_v}</text>')
for _i, (_n, _lo, _c, _hi) in enumerate(_rr):
    _y = 18 + _i * 30
    _s.append(f'<text x="0" y="{_y + 4}" fill="{INK}">{_n}</text><line x1="{_x(_lo)}" x2="{_x(_hi)}" y1="{_y}" y2="{_y}" stroke="{LIGHT}" stroke-width="7" stroke-linecap="round"/><circle cx="{_x(_c)}" cy="{_y}" r="5.5" fill="{AMBER}" stroke="#fff" stroke-width="1.5"/><text x="{_x(_hi) + 10}" y="{_y + 4}" fill="{MUTED}" font-size="10">{_lo:g}–{_hi:g}</text>')
_s.append("</svg>")
RANGES = "".join(_s) + f'<div style="font-size:10.5px;color:{MUTED};margin-top:2px">Dot = value used · bar = range across Agribalyse, Poore &amp; Nemecek and palm oil</div>'
p2 = f"""<div class="row" style="grid-template-columns:repeat(4,1fr)">
{kpi('Scope 3', f'{fmt(SC["Scope 3"])} t', f'{SC["Scope 3"]/TOTAL:.0%} of the total', '#B45309', ic='link', share=SC["Scope 3"]/TOTAL)}{kpi('Purchased goods', f'{fmt(cat.iloc[0])} t', f'{cat.iloc[0]/SC["Scope 3"]:.0%} of Scope 3', ic='box', share=cat.iloc[0]/SC["Scope 3"])}
{kpi('Flour per loaf', f'{ing.iloc[0]*1000/loaves:.2f} kg', 'CO2e, largest single source', AMBER, ic='wheat')}{kpi('Categories screened', '15 of 15', '7 included · 2 excluded below 1% or zero', ic='list')}</div>
<div class="row" style="grid-template-columns:1fr 1fr;flex:1">
<div class="row" style="grid-template-rows:auto 1fr">{card('Scope 3 by GHG Protocol category <em>· tCO2e</em>', hbar([(c, v) for c, v in cat.items()], 478, 210, accent='Cat. 1 Purchased goods', label_w=200))}
{card('Factor choice matters <em>· kg CO2e per kg, used value and published range</em>', RANGES)}</div>
{card('Purchased goods <em>· tCO2e by ingredient and packaging</em>', hbar([(c.replace(' (proxy factor)', ' (proxy)'), v) for c, v in ing.items()], 478, 306, accent='Wheat flour', label_w=170) + f'<div style="font-size:10.5px;color:{MUTED};margin-top:10px;line-height:1.5">Factors: Agribalyse 3.2 (flour, margarine, salt), Poore &amp; Nemecek (cane sugar 3.2), UK 2025 (LDPE). Yeast uses a proxy. Geography is the weakest data-quality score: no Nigerian ingredient factors exist.</div>')}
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
{card('Data quality by inventory line <em>· 1 best to 5 worst · 16 largest lines</em>', f'<table class="hm dq"><tr><th style="text-align:left">Line</th><th>Reliability</th><th>Completeness</th><th>Time</th><th>Geography</th><th>Technology</th><th>Mean</th></tr>{hm}</table><div style="font-size:10.5px;color:{MUTED};margin-top:8px">Geography is weakest for ingredients (French or global factors); transport and commuting rest on assumed distances.</div>')}
<div class="row" style="grid-template-rows:auto 1fr">
{card('95% uncertainty range <em>· Monte Carlo, 10,000 runs</em>', ''.join(us))}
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
    cs.append(f'<text x="0" y="{y + 17}" fill="{INK}">{short[r.option]}</text><rect x="{x}" y="{y + 5}" width="{wd}" height="18" rx="4" fill="{TEAL if v < 0 else RED}" fill-opacity="{0.85 if v < 0 else 0.7}"/>')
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
ps.append(f'<polygon points="{px(2025)},{py(base)} {px(2030)},{py(target)} {px(2030)},{py(ach)}" fill="{TEAL}" fill-opacity=".12"/>')
ps.append(f'<polyline points="{px(2025)},{py(base)} {px(2030)},{py(target)}" fill="none" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="6 4"/>')
ps.append(f'<polyline points="{px(2025)},{py(base)} {px(2030)},{py(ach)}" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
ps.append(f'<circle cx="{px(2025)}" cy="{py(base)}" r="5" fill="{NAVY}"/><text x="{px(2025)+8}" y="{py(base)-8}" fill="{INK}" font-weight="600">2025: {fmt(base)} t</text>')
ps.append(f'<circle cx="{px(2030)}" cy="{py(target)}" r="5" fill="{AMBER}"/><text x="{px(2030)+10}" y="{py(target)+4}" fill="#B45309" font-weight="600">Target {fmt(target)} t</text>')
ps.append(f'<circle cx="{px(2030)}" cy="{py(ach)}" r="5" fill="{TEAL}"/><text x="{px(2030)+10}" y="{py(ach)+4}" fill="{TEAL}" font-weight="600">With options {fmt(ach)} t</text></svg>')
p4 = f"""<div class="row" style="grid-template-columns:repeat(4,1fr)">
{kpi('Emissions avoided', f'{fmt(ab.tCO2e_avoided.sum())} t', f'a year · {ab.tCO2e_avoided.sum()/TOTAL:.0%} of the total', TEAL, ic='leaf', share=ab.tCO2e_avoided.sum()/TOTAL)}{kpi('Net saving', f'₦{fmt(-ab.annual_cost_ngn_m.sum())}m', 'a year, 2025 prices', TEAL, ic='coin')}
{kpi('Upfront cost', '≈ ₦95m', 'incl. solar (implied from cost model)', ic='box')}{kpi('Options that save money', f'{(ab.ngn_per_tCO2e < 0).sum()} of {len(ab)}', 'teal bars below', ic='check', share=(ab.ngn_per_tCO2e < 0).mean())}</div>
<div class="row" style="grid-template-columns:1.55fr 1fr;flex:1">
{card('Reduction options ranked by cost <em>· ₦ thousand per tCO2e · right column: tCO2e avoided a year</em>', ''.join(cs))}
<div class="row" style="grid-template-rows:auto 1fr">{card('Scope 1+2 pathway to 2030 <em>· tCO2e</em>', ''.join(ps) + legend([('Target, −4.2% a year', AMBER), ('With all costed options', TEAL), (f'Headroom {fmt(target-ach)} t', '#CDEDEA')]))}
{card('Biggest lever', f'<div style="font-size:12px;line-height:1.55"><b>The ovens.</b> Efficiency then a switch to LPG avoid <b>129 t</b> a year and save money. Solar helps, but covers only the generator\'s 12% of diesel. Flour (34%) needs supplier data.</div>' + '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px">' + ''.join(f'<div style="background:{bg};border-radius:9px;padding:9px 10px"><div style="font-size:19px;font-weight:750;color:{c};letter-spacing:-.02em">{v}</div><div style="font-size:10px;color:{MUTED};margin-top:1px">{t}</div></div>' for v, t, c, bg in [('129 t', 'ovens: efficiency + LPG', TEAL, '#E6F6F4'), ('57 t', 'solar for the generator', TEAL, '#E6F6F4'), ('625 t', 'flour: needs supplier data', '#B45309', '#FEF3E2')]) + '</div>')}</div>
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


# Icons for Power BI image visuals and buttons (figures/icons/<name>_<colour>.svg)
ICONS_DIR = ROOT / "figures" / "icons"
ICONS_DIR.mkdir(parents=True, exist_ok=True)
for _n, _d in ICON.items():
    for _c, _hex in {"slate": SLATE, "teal": TEAL, "amber": "#B45309", "white": "#FFFFFF", "navy": NAVY}.items():
        (ICONS_DIR / f"{_n}_{_c}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{_hex}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{_d}"/></svg>\n', encoding="utf-8")

asyncio.run(render())
print("Mockups written to", FIG)
