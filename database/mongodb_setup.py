import pandas as pd
from pymongo import MongoClient
df = pd.read_csv("data/raw/olist_order_reviews_dataset.csv")
docs = [{k: v for k, v in r.items() if pd.notna(v)} for r in df.to_dict("records")]
col = MongoClient("mongodb://localhost:27017").ecommerce.reviews
col.drop(); col.insert_many(docs); col.create_index("order_id")
print(col.count_documents({}), "reviews loaded")
