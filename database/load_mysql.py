"""Run after mysql_schema.sql. Set MYSQL_URL=mysql+pymysql://user:pass@localhost/ecommerce"""
import os, pandas as pd
from sqlalchemy import create_engine
engine = create_engine(os.environ["MYSQL_URL"])
for table, file in [("customers","customers"),("sellers","sellers"),("products","products"),("orders","orders"),
                    ("order_items","order_items"),("order_payments","order_payments")]:
    pd.read_csv(f"data/raw/olist_{file}_dataset.csv").to_sql(table, engine, if_exists="append", index=False, chunksize=5000)
    print("loaded", table)
