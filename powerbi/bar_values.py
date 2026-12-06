"""Evaluate the measures behind the dashboard's thin bars (share bars, hero split, 2030 target bar, benchmark, diesel
split) in the open Power BI model and save them to powerbi/layout/bar_values.json.

Power BI will not draw a chart whose plot is under about 66 px, so build_pages.py draws these bars as images, sized
from this file. Run it (with powerbi/KokoBakeryGHG.pbip open in Power BI Desktop) whenever the data change, then
rebuild the pages.

Run:  python powerbi/bar_values.py
"""
import json
from pathlib import Path

from mcp_client import PBI

OUT = Path(__file__).parent / "layout" / "bar_values.json"
TOTAL = 'kpi_reference[item] = "Total"'
MEASURES = ["Scope 1 Share", "Scope 2 Share", "Scope 3 Share", "Scope 1+2 Share", "Cat1 Share of S3",
            "Avoided Share", "Count Share", "Target Needed t", "Options Scope 1+2 t", "Diesel Ovens t",
            "Diesel Generator t"]
BENCH = ["Kòkò Bakery (Nigeria)", "French sliced bread"]


def main() -> None:
    p = PBI()
    try:
        cols = [f'"{m}", CALCULATE ( [{m}], {TOTAL} )' for m in MEASURES]
        cols += [f'"bench {b}", CALCULATE ( [Benchmark kg per kg], benchmark[label] = "{b}" )' for b in BENCH]
        row = p.dax("EVALUATE ROW ( " + ", ".join(cols) + " )")[0]
    finally:
        p.close()
    vals = {k: round(float(v), 6) for k, v in row.items()}
    OUT.write_text(json.dumps(vals, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(vals, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
