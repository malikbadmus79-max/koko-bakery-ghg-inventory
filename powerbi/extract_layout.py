"""Measure the approved mockup layout for the Power BI page builder.

Renders the page HTML from src/mockups.py with the Inter font (the approved PNGs in figures/mockups/
were rendered with Inter) and writes the box, font and colour of every element to
powerbi/layout/<page>.json and a check render <page>.png (not committed). Needs internet for the font.
Usage: python powerbi/extract_layout.py
"""
import asyncio, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "powerbi" / "layout"; OUT.mkdir(exist_ok=True)
src = (ROOT / "src" / "mockups.py").read_text(encoding="utf-8")
src = src.split("async def render")[0]
src = src.replace('FIG.mkdir(parents=True, exist_ok=True)', '')
g = {"__file__": str(ROOT / "src" / "mockups.py"), "__name__": "mk"}
exec(compile(src, "mockups.py", "exec"), g)
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;550;600;650;700;750;800&display=block">'
JS = r"""() => {
 const out=[]; const all=document.querySelectorAll('body *');
 all.forEach((el,i)=>{ const r=el.getBoundingClientRect(); const cs=getComputedStyle(el);
   let t=''; el.childNodes.forEach(n=>{ if(n.nodeType===3) t+=n.textContent; });
   out.push({i, tag:el.tagName, cls:(el.getAttribute('class')||''), text:t.trim(), x:r.x,y:r.y,w:r.width,h:r.height,
     fs:cs.fontSize, fw:cs.fontWeight, color:cs.color, bg:cs.backgroundColor, ff:cs.fontFamily});
   if(el.tagName==='text'){ const b=el.getBBox(); }
 }); return out; }"""
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
        for i, (name, t, st, body) in enumerate(g["PAGES_HTML"]):
            html = g["page"](i, t, st, body).replace("<style>", FONT + "<style>", 1)
            await pg.set_content(html, wait_until="networkidle")
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=str(OUT / f"{name}_check.png"))
            (OUT / f"{name}.json").write_text(json.dumps(await pg.evaluate(JS), indent=0, ensure_ascii=False), encoding="utf-8")
        await b.close()
asyncio.run(main())
print("done")
