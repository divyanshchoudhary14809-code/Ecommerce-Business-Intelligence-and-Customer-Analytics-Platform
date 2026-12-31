"""Writes clean tables for Excel, Power BI and Tableau. Run: python -m src.export"""
from src import core
d = core.load(); o, lines = core.build(d)
out = core.RAW.parent / "processed"
o.to_csv(out / "orders.csv", index=False)
lines.to_csv(out / "order_lines.csv", index=False)
core.segments(o).to_csv(out / "customer_segments.csv")
