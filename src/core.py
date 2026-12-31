"""Loading, cleaning, analysis and models for the Olist dataset."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import average_precision_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RAW = Path(__file__).parents[1] / "data" / "raw"
NAMES = {"orders": "orders", "items": "order_items", "customers": "customers",
         "products": "products", "reviews": "order_reviews",
         "payments": "order_payments", "sellers": "sellers"}

def load(raw=RAW):
    d = {k: pd.read_csv(raw / f"olist_{v}_dataset.csv") for k, v in NAMES.items()}
    t = raw / "product_category_name_translation.csv"
    if t.exists():
        m = pd.read_csv(t, encoding="utf-8-sig").set_index("product_category_name").iloc[:, 0]
        c = d["products"].product_category_name
        d["products"]["product_category_name"] = c.map(m).fillna(c)
    return d

def build(d):
    """One row per order (orders) and one per item sold (lines)."""
    o = d["orders"].copy()
    for c in ["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"]:
        o[c] = pd.to_datetime(o[c])
    o = o[~o.order_status.isin(["canceled", "unavailable"])]
    money = d["items"].groupby("order_id")[["price", "freight_value"]].sum()
    score = d["reviews"].groupby("order_id").review_score.mean()
    o = (o.join(money, on="order_id", how="inner").join(score, on="order_id")
          .merge(d["customers"][["customer_id", "customer_unique_id"]], on="customer_id"))
    late = o.order_delivered_customer_date.dt.normalize() - o.order_estimated_delivery_date.dt.normalize()
    o["late_days"] = late.dt.days
    lines = (d["items"].merge(o[["order_id", "review_score"]], on="order_id")
             .merge(d["products"][["product_id", "product_category_name"]], on="product_id", how="left"))
    lines["category"] = lines.product_category_name.fillna("unknown")
    return o, lines

def performance(lines, by):
    g = lines.groupby(by).agg(revenue=("price", "sum"), orders=("order_id", "nunique"))
    one = lines.drop_duplicates([by, "order_id"])
    g["avg_review"] = one.groupby(by).review_score.mean()
    return g.sort_values("revenue", ascending=False)

def hypothesis_tests(o):
    x = o.dropna(subset=["late_days", "review_score"])
    late, ok = x[x.late_days > 0].review_score, x[x.late_days <= 0].review_score
    rho = stats.spearmanr(x.late_days, x.review_score)
    return {"Mean review, late": late.mean(), "Mean review, on time": ok.mean(),
            "Mann-Whitney p-value": stats.mannwhitneyu(late, ok).pvalue,
            "Spearman correlation (delay vs review)": rho.statistic}

def rfm(o, asof=None):
    asof = asof or o.order_purchase_timestamp.max()
    o = o[o.order_purchase_timestamp <= asof]
    g = o.groupby("customer_unique_id").agg(last=("order_purchase_timestamp", "max"),
        frequency=("order_id", "nunique"), monetary=("price", "sum"), review=("review_score", "mean"),
        late=("late_days", "mean"))
    g["recency"] = (asof - g.pop("last")).dt.days
    return g

def segments(o, k=4):
    g = rfm(o)
    X = StandardScaler().fit_transform(np.log1p(g[["recency", "frequency", "monetary"]]))
    g["segment"] = KMeans(k, n_init=10, random_state=42).fit_predict(X)
    return g

def repeat_model(o, days=180):
    """Features up to a cutoff; label = bought again in the following `days`.
    Churn risk is 1 - this probability."""
    cut = o.order_purchase_timestamp.max() - pd.Timedelta(days=days)
    X = rfm(o, cut)
    # Delivery and review facts may postdate the cutoff: hide those.
    past = o[(o.order_purchase_timestamp <= cut) & (o.order_delivered_customer_date <= cut)]
    k = past.groupby("customer_unique_id")[["review_score", "late_days"]].mean()
    X["review"], X["late"] = k.review_score.reindex(X.index), k.late_days.reindex(X.index)
    X = X.fillna(X.median()).fillna(0)
    y = X.index.isin(o[o.order_purchase_timestamp > cut].customer_unique_id).astype(int)
    a, b, ya, yb = train_test_split(X, y, stratify=y, random_state=42)
    m = RandomForestClassifier(200, min_samples_leaf=20, class_weight="balanced",
                               random_state=42, n_jobs=-1).fit(a, ya)
    p = m.predict_proba(b)[:, 1]
    return m, {"ROC AUC": roc_auc_score(yb, p), "Average precision": average_precision_score(yb, p),
               "Base repeat rate": yb.mean()}

def forecast(o, weeks=8, test=8):
    s = o.set_index("order_purchase_timestamp").price.resample("W").sum()
    s = s.iloc[1:-1]                       # drop partial weeks
    s = s[s > s.tail(26).median() * 0.2]   # drop sparse start/end of export
    s = s.tail(52)
    t = np.arange(len(s)).reshape(-1, 1)
    m = LinearRegression().fit(t[:-test], s[:-test])
    err = {"Trend model MAE": np.abs(m.predict(t[-test:]) - s[-test:]).mean(),
           "Last-value baseline MAE": np.abs(s.iloc[-test - 1] - s[-test:]).mean()}
    m.fit(t, s)
    future = pd.date_range(s.index[-1], periods=weeks + 1, freq="W")[1:]
    pred = m.predict(np.arange(len(s), len(s) + weeks).reshape(-1, 1)).clip(0)
    return s, pd.Series(pred, index=future), err

def sentiment_model(d):
    r = d["reviews"].dropna(subset=["review_comment_message"])
    r = r[r.review_score != 3]
    y = (r.review_score >= 4).astype(int)
    a, b, ya, yb = train_test_split(r.review_comment_message, y, stratify=y, random_state=42)
    m = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=30000),
                      LogisticRegression(max_iter=1000, class_weight="balanced")).fit(a, ya)
    rep = classification_report(yb, m.predict(b), target_names=["negative", "positive"], output_dict=True)
    vec, clf = m[0], m[1]
    bad = pd.Series(clf.coef_[0], index=vec.get_feature_names_out()).nsmallest(20)
    return m, pd.DataFrame(rep).T, bad.index.tolist()

def recommend(o, lines, category, n=5):
    """Other categories bought by customers who bought this one."""
    x = lines.merge(o[["order_id", "customer_unique_id"]], on="order_id")
    buyers = x[x.category == category].customer_unique_id
    y = x[x.customer_unique_id.isin(buyers) & (x.category != category)]
    return y.groupby("category").customer_unique_id.nunique().nlargest(n)
