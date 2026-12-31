# Tableau
1. Connect to data/processed/orders.csv and relate order_lines.csv on order_id.
2. Sheets: monthly SUM(price) from orders; category bar from order_lines; AVG(review_score) by late_days.
3. Calculated field AOV: SUM([price]) / COUNTD([order_id]).
4. Put the sheets on one dashboard and use the category chart as a filter.
