# Power BI — Marketplace Performance Suite

## Prepare source data
Run python -m src.export from the repository root. Import CSVs from data/processed:
orders.csv, order_lines.csv, customer_segments.csv, monthly_sales.csv, category_performance.csv, seller_performance.csv, state_performance.csv and payment_mix.csv.

## Model relationships
- orders[order_id] (1) to order_lines[order_id] (*).
- customer_segments[customer_unique_id] (1) to orders[customer_unique_id] (*).
- Use order purchase timestamp as the date axis and create a marked date table.

## Starter DAX measures

~~~dax
Merchandise Revenue = SUM(orders[price])
Freight Revenue = SUM(orders[freight_value])
Orders = DISTINCTCOUNT(orders[order_id])
Customers = DISTINCTCOUNT(orders[customer_unique_id])
Average Order Value = DIVIDE([Merchandise Revenue], [Orders])
Delivered Orders = CALCULATE([Orders], NOT ISBLANK(orders[late_days]))
Late Delivered Orders = CALCULATE([Orders], orders[late_days] > 0)
Late Delivery Rate = DIVIDE([Late Delivered Orders], [Delivered Orders])
Average Review = AVERAGE(orders[review_score])
~~~

## Dashboard pages
1. Executive Pulse: revenue, orders, AOV, customers, monthly revenue and state ranking.
2. Customer Value: RFM segment size, average spend and recency; repeat-customer share.
3. Merchandising: category revenue, seller performance and review quality.
4. Delivery & Experience: late-delivery rate, delivery time and review score.
5. Payments: payment-method mix, instalments and payment value.

Use dark navy, mint for positive movement, amber for attention and coral for late delivery. Add date, state and category slicers. Use the order-level table for revenue cards; summing orders.price after joining to order lines would double count multi-item orders.
