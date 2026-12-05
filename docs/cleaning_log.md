# Cleaning log

Produced by `src/clean_records.py`. Each issue, the rule that found it, and the action taken.

| # | Issue | Rule | Action | Effect |
|---|---|---|---|---|
| 1 | Mixed units on diesel receipts | Unit must be litres | Converted drums (×200) and jerrycans (×25) to litres | 66 receipts converted |
| 2 | Keying error, receipt R5159 | Implied price outside 0.5–2× the month's median for that fuel | Litres recomputed from the naira amount ÷ median price: 2071.0 L → 207.1 L | 1,863.9 L removed |
| 3 | Diesel stored, not burned | Use = purchases − increase in tank stock (1 Jan to 31 Dec) | Purchases 144,034 L minus stock increase 300 L | Stationary use 143,734 L |
| 4 | Missing electricity bill (2025-07) | 12 monthly bills required | Estimated as the average of the months before and after; flagged as an estimate | 14,432 kWh estimated |
| 5 | Duplicated invoice INV1115 | Each invoice number once | Second copy removed | −271 bags of Flour (wheat, 50 kg bags) |
