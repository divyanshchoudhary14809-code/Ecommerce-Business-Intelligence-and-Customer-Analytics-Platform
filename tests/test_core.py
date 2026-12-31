import unittest
import numpy as np
import pandas as pd

from src import core


def synthetic_olist_tables():
    rng = np.random.default_rng(42)
    base = pd.Timestamp("2017-01-01")
    customers = pd.DataFrame([
        {"customer_id": f"c{i:03d}", "customer_unique_id": f"u{i:03d}",
         "customer_city": f"city{i % 8}", "customer_state": ["SP", "RJ", "MG", "RS"][i % 4],
         "customer_zip_code_prefix": i}
        for i in range(80)
    ])
    products = pd.DataFrame([
        {"product_id": f"p{i:03d}",
         "product_category_name": ["bed_bath_table", "health_beauty", "sports_leisure"][i % 3],
         "product_weight_g": 100 + i}
        for i in range(12)
    ])
    sellers = pd.DataFrame([
        {"seller_id": f"s{i:02d}", "seller_zip_code_prefix": i,
         "seller_city": f"seller{i}", "seller_state": "SP"}
        for i in range(10)
    ])
    orders, items, reviews, payments = [], [], [], []
    order_number = 0
    for customer_index in range(80):
        order_count = 2 if customer_index < 42 else 1
        for repeat_index in range(order_count):
            purchase_time = base + pd.Timedelta(
                days=customer_index * 3 + repeat_index * 230 + int(rng.integers(0, 3))
            )
            order_id = f"o{order_number:04d}"
            order_number += 1
            delivered = purchase_time + pd.Timedelta(days=int(rng.integers(2, 18)))
            orders.append({
                "order_id": order_id, "customer_id": f"c{customer_index:03d}",
                "order_status": "delivered", "order_purchase_timestamp": purchase_time,
                "order_approved_at": purchase_time + pd.Timedelta(hours=1),
                "order_delivered_carrier_date": purchase_time + pd.Timedelta(days=1),
                "order_delivered_customer_date": delivered,
                "order_estimated_delivery_date": purchase_time + pd.Timedelta(days=10),
            })
            items.append({
                "order_id": order_id, "order_item_id": 1,
                "product_id": f"p{(customer_index + repeat_index) % 12:03d}",
                "seller_id": f"s{(customer_index + repeat_index) % 10:02d}",
                "shipping_limit_date": purchase_time + pd.Timedelta(days=2),
                "price": float(rng.integers(20, 500)),
                "freight_value": float(rng.integers(5, 60)),
            })
            reviews.append({
                "review_id": f"r{order_id}", "order_id": order_id,
                "review_score": [1, 2, 4, 5][order_number % 4],
                "review_comment_title": "feedback",
                "review_comment_message": (
                    "produto bom entrega rapida" if customer_index % 2
                    else "produto ruim chegou atrasado"
                ),
                "review_creation_date": delivered + pd.Timedelta(days=1),
                "review_answer_timestamp": delivered + pd.Timedelta(days=2),
            })
            payments.append({
                "order_id": order_id, "payment_sequential": 1,
                "payment_type": ["credit_card", "boleto"][customer_index % 2],
                "payment_installments": 1,
                "payment_value": float(rng.integers(20, 560)),
            })
    return {
        "orders": pd.DataFrame(orders), "items": pd.DataFrame(items),
        "customers": customers, "products": products,
        "reviews": pd.DataFrame(reviews), "payments": pd.DataFrame(payments),
        "sellers": sellers,
    }


class CorePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = synthetic_olist_tables()
        cls.orders, cls.lines = core.build(cls.tables)

    def test_build_creates_order_and_line_views(self):
        self.assertEqual(len(self.orders), len(self.tables["orders"]))
        self.assertEqual(len(self.lines), len(self.tables["items"]))
        for column in ["customer_state", "late_days", "delivery_days", "delivery_status"]:
            self.assertIn(column, self.orders.columns)

    def test_category_performance(self):
        result = core.performance(self.lines, "category")
        self.assertEqual(len(result), 3)
        self.assertTrue((result["revenue"] >= 0).all())

    def test_customer_segments(self):
        result = core.segments(self.orders)
        self.assertIn("segment", result.columns)
        self.assertLessEqual(result["segment"].nunique(), 4)

    def test_delivery_statistics(self):
        result = core.hypothesis_tests(self.orders)
        self.assertIn("Mann–Whitney p-value", result)
        self.assertIn("Spearman rho (delay vs review)", result)

    def test_repeat_model_and_forecast(self):
        _, repeat_metrics = core.repeat_model(self.orders, days=180)
        self.assertIn("Average precision", repeat_metrics)
        _, future, errors = core.forecast(self.orders)
        self.assertEqual(len(future), 8)
        self.assertIn("Trend model MAE (R$)", errors)

    def test_review_sentiment(self):
        model, report, negative_terms = core.sentiment_model(self.tables)
        self.assertIn("Negative (1–2 stars)", report.index)
        self.assertGreater(len(negative_terms), 0)
        self.assertIn(int(model.predict(["produto bom entrega rapida"])[0]), [0, 1])

    def test_category_recommendations(self):
        recommendations = core.recommend(self.orders, self.lines, "bed_bath_table")
        self.assertLessEqual(len(recommendations), 5)


if __name__ == "__main__":
    unittest.main()
