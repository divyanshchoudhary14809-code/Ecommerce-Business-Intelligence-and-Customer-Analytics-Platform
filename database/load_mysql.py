"""Load Olist tables into MySQL after applying mysql_schema.sql."""
import os
import pandas as pd
from sqlalchemy import create_engine, text
from src.core import find_raw_dir

TABLES = [
 ("customers","olist_customers_dataset.csv"),
 ("sellers","olist_sellers_dataset.csv"),
 ("products","olist_products_dataset.csv"),
 ("orders","olist_orders_dataset.csv"),
 ("order_items","olist_order_items_dataset.csv"),
 ("order_payments","olist_order_payments_dataset.csv"),
 ("order_reviews","olist_order_reviews_dataset.csv"),
]

def main():
    url=os.getenv("MYSQL_URL")
    if not url:
        raise EnvironmentError("Set MYSQL_URL before running the MySQL loader.")
    folder=find_raw_dir()
    engine=create_engine(url,pool_pre_ping=True)
    try:
        for table,filename in TABLES:
            with engine.begin() as connection:
                count=connection.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
            if count:
                print(f"Skipping {table}: already contains {count:,} rows.")
                continue
            frame=pd.read_csv(folder/filename,low_memory=False)
            frame.to_sql(table,engine,if_exists="append",index=False,chunksize=5000)
            print(f"Loaded {len(frame):,} rows into {table}.")
    finally:
        engine.dispose()

if __name__=="__main__":
    main()
