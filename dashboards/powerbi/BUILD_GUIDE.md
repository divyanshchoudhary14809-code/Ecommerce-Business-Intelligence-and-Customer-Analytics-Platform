# Power BI
1. Run `python -m src.export`. Get Data > CSV: orders.csv, order_lines.csv, customer_segments.csv.
2. Relate orders[order_id] 1-* order_lines[order_id]; customer_segments[customer_unique_id] 1-* orders[customer_unique_id].
3. Measures:
   Revenue = SUM(orders[price])
   Orders = DISTINCTCOUNT(orders[order_id])
   AOV = DIVIDE([Revenue], [Orders])
   Late % = DIVIDE(CALCULATE([Orders], orders[late_days] > 0), [Orders])
4. Sales page: cards for the measures, revenue by month (line), by category (bar; use SUM(order_lines[price])).
5. Customer page: customers by segment, average monetary and recency, state slicer (import customers CSV).
