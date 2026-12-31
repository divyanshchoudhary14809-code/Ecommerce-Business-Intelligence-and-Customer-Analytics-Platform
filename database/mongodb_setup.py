"""Load Olist review records into MongoDB."""
import os
import pandas as pd
from pymongo import MongoClient
from src.core import find_raw_dir

def main():
    folder=find_raw_dir()
    uri=os.getenv("MONGODB_URI","mongodb://localhost:27017")
    reviews=pd.read_csv(folder/"olist_order_reviews_dataset.csv",low_memory=False)
    records=reviews.astype(object).where(pd.notna(reviews),None).to_dict("records")
    with MongoClient(uri) as client:
        collection=client.ecommerce.reviews
        collection.drop()
        if records:
            collection.insert_many(records,ordered=False)
        collection.create_index("order_id")
        collection.create_index("review_score")
        print(f"Loaded {collection.count_documents({}):,} review records.")

if __name__=="__main__":
    main()
