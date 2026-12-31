"""Export reusable analytical tables for Excel, Power BI and Tableau."""
from src import core

def main():
    data=core.load()
    orders,lines=core.build(data)
    output=core.PROJECT_ROOT/"data"/"processed"
    output.mkdir(parents=True,exist_ok=True)
    orders.to_csv(output/"orders.csv",index=False)
    lines.to_csv(output/"order_lines.csv",index=False)
    core.segments(orders).reset_index().to_csv(output/"customer_segments.csv",index=False)
    monthly=orders.set_index("order_purchase_timestamp").resample("MS").agg(revenue=("price","sum"),orders=("order_id","nunique"),freight=("freight_value","sum")).reset_index()
    monthly.to_csv(output/"monthly_sales.csv",index=False)
    core.performance(lines,"category").reset_index().to_csv(output/"category_performance.csv",index=False)
    core.performance(lines,"seller_id").reset_index().to_csv(output/"seller_performance.csv",index=False)
    state=orders.groupby("customer_state",dropna=False).agg(revenue=("price","sum"),orders=("order_id","nunique"),customers=("customer_unique_id","nunique"),avg_review=("review_score","mean"),late_rate=("late_days",lambda v:v.dropna().gt(0).mean())).reset_index()
    state.to_csv(output/"state_performance.csv",index=False)
    payments=data["payments"].groupby("payment_type").agg(payment_value=("payment_value","sum"),payment_count=("order_id","count")).reset_index()
    payments.to_csv(output/"payment_mix.csv",index=False)
    print(f"Exports written to {output}: {len(orders):,} orders and {len(lines):,} order items.")

if __name__=="__main__": main()
