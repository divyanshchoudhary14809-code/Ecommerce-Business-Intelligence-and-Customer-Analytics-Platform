# Tableau — E-Commerce Experience & Operations

Run python -m src.export and connect Tableau to the CSV files in data/processed.

Create logical relationships:
- orders to order_lines on order_id.
- orders to customer_segments on customer_unique_id.
- Use monthly_sales, state_performance, category_performance and payment_mix as supporting views.

## Suggested calculated fields

~~~text
Average Order Value = SUM([price]) / COUNTD([order_id])
Delivery Outcome = IF [late_days] > 0 THEN "Late" ELSEIF ISNULL([late_days]) THEN "Not delivered / unknown" ELSE "On time or early" END
Late Delivery Rate = SUM(IIF([late_days] > 0,1,0)) / SUM(IIF(NOT ISNULL([late_days]),1,0))
~~~

## Dashboard sheets
1. Monthly merchandise revenue — continuous month, SUM(price).
2. Category mix — category by SUM(price), treemap.
3. Customer value map — recency vs monetary, coloured by segment.
4. Seller portfolio — orders vs revenue, sized by units and coloured by average review.
5. Delivery experience — delivery outcome by average review and delivery days.
6. Payment mix — payment type by payment value.

Create a wide Marketplace Control Room dashboard. Put KPI tiles across the top, monthly revenue as the main visual and category, state and delivery views below. Add global date and customer-state filters. Use a category dashboard action to filter seller and review views. Use orders.csv for order-level metrics and order_lines.csv for category analysis.
