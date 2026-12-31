"""Loading, cleaning, analytics and models for the Olist e-commerce project."""
from __future__ import annotations
import os
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import average_precision_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW = PROJECT_ROOT / "data" / "raw"
NAMES = {"orders":"orders","items":"order_items","customers":"customers","products":"products","reviews":"order_reviews","payments":"order_payments","sellers":"sellers"}
REQUIRED_FILES = [f"olist_{stem}_dataset.csv" for stem in NAMES.values()]

def find_raw_dir(raw: str | Path | None = None) -> Path:
    """Find the folder containing all required Olist tables."""
    candidates = []
    if raw is not None: candidates.append(Path(raw).expanduser())
    if os.getenv("OLIST_DATA_DIR"): candidates.append(Path(os.environ["OLIST_DATA_DIR"]).expanduser())
    candidates.extend([PROJECT_ROOT / "data" / "raw", PROJECT_ROOT / "archive"])
    for candidate in candidates:
        candidate = candidate.resolve()
        if all((candidate / name).is_file() for name in REQUIRED_FILES): return candidate
    missing = [name for name in REQUIRED_FILES if not (RAW / name).exists()]
    raise FileNotFoundError(f"Olist CSV files not found. Set OLIST_DATA_DIR or place all required files in {RAW}. Missing: {', '.join(missing)}")

def load(raw: str | Path | None = None) -> dict[str,pd.DataFrame]:
    """Load Olist tables and translate product category labels when available."""
    folder = find_raw_dir(raw)
    data = {key:pd.read_csv(folder / f"olist_{stem}_dataset.csv",low_memory=False) for key,stem in NAMES.items()}
    translation_path = folder / "product_category_name_translation.csv"
    if translation_path.exists():
        translation = pd.read_csv(translation_path,encoding="utf-8-sig")
        needed = {"product_category_name","product_category_name_english"}
        if needed.issubset(translation.columns):
            mapping = translation.set_index("product_category_name")["product_category_name_english"]
            categories = data["products"]["product_category_name"]
            data["products"]["product_category_name"] = categories.map(mapping).fillna(categories)
    return data

def build(data: dict[str,pd.DataFrame]) -> tuple[pd.DataFrame,pd.DataFrame]:
    """Build an order-level table and an item-level table."""
    orders=data["orders"].copy()
    for col in ["order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"]:
        orders[col]=pd.to_datetime(orders[col],errors="coerce")
    orders=orders.loc[~orders.order_status.isin(["canceled","unavailable"])].copy()
    items=data["items"].copy()
    for col in ["price","freight_value"]: items[col]=pd.to_numeric(items[col],errors="coerce").fillna(0)
    money=items.groupby("order_id")[["price","freight_value"]].sum()
    review_data=data["reviews"].copy()
    review_data["review_score"]=pd.to_numeric(review_data.review_score,errors="coerce")
    review=review_data.groupby("order_id").review_score.mean()
    customer_cols=[c for c in ["customer_id","customer_unique_id","customer_city","customer_state"] if c in data["customers"].columns]
    customers=data["customers"][customer_cols].drop_duplicates("customer_id")
    orders=orders.join(money,on="order_id",how="inner").join(review.rename("review_score"),on="order_id")
    orders=orders.merge(customers,on="customer_id",how="left",validate="many_to_one")
    orders["late_days"]=(orders.order_delivered_customer_date.dt.normalize()-orders.order_estimated_delivery_date.dt.normalize()).dt.days
    orders["delivery_days"]=(orders.order_delivered_customer_date-orders.order_purchase_timestamp).dt.total_seconds()/86400
    orders["delivery_status"]=np.select([orders.late_days.isna(),orders.late_days.gt(0)],["Unknown / not delivered","Late"],default="On time or early")
    product_cols=[c for c in ["product_id","product_category_name","product_weight_g"] if c in data["products"].columns]
    lines=items.merge(orders[["order_id","review_score","order_purchase_timestamp","customer_state"]],on="order_id",how="inner",validate="many_to_one")
    lines=lines.merge(data["products"][product_cols].drop_duplicates("product_id"),on="product_id",how="left")
    lines["category"]=lines.product_category_name.fillna("unknown")
    return orders.reset_index(drop=True),lines.reset_index(drop=True)

def performance(lines: pd.DataFrame,by: str) -> pd.DataFrame:
    """Summarise revenue, unique orders, item count and average review by dimension."""
    if by not in lines.columns: raise KeyError(f"Column {by!r} is not available.")
    result=lines.groupby(by,dropna=False).agg(revenue=("price","sum"),orders=("order_id","nunique"),units=("order_item_id","count"))
    one=lines.drop_duplicates([by,"order_id"])
    result["avg_review"]=one.groupby(by,dropna=False).review_score.mean()
    return result.sort_values("revenue",ascending=False)

def hypothesis_tests(orders: pd.DataFrame) -> dict[str,Any]:
    """Test association between delivery delay and customer review score."""
    sample=orders.dropna(subset=["late_days","review_score"])
    late=sample.loc[sample.late_days>0,"review_score"].dropna()
    ontime=sample.loc[sample.late_days<=0,"review_score"].dropna()
    p=float(stats.mannwhitneyu(late,ontime,alternative="two-sided").pvalue) if len(late) and len(ontime) else float("nan")
    rho=float(stats.spearmanr(sample.late_days,sample.review_score).statistic) if len(sample)>2 and sample.late_days.nunique()>1 and sample.review_score.nunique()>1 else float("nan")
    return {"Late delivery mean review":float(late.mean()) if len(late) else float("nan"),"On-time/early mean review":float(ontime.mean()) if len(ontime) else float("nan"),"Mann–Whitney p-value":p,"Spearman rho (delay vs review)":rho,"Late delivered orders":int(len(late)),"On-time/early delivered orders":int(len(ontime))}

def rfm(orders: pd.DataFrame,asof: pd.Timestamp | None=None) -> pd.DataFrame:
    """Compute recency, frequency and monetary value by unique customer."""
    if orders.empty: return pd.DataFrame(columns=["frequency","monetary","review","late","recency"])
    asof=pd.Timestamp(asof) if asof is not None else orders.order_purchase_timestamp.max()
    frame=orders.loc[orders.order_purchase_timestamp<=asof].copy()
    grouped=frame.groupby("customer_unique_id").agg(last=("order_purchase_timestamp","max"),frequency=("order_id","nunique"),monetary=("price","sum"),review=("review_score","mean"),late=("late_days","mean"))
    grouped["recency"]=(asof-grouped.pop("last")).dt.days
    return grouped

def segments(orders: pd.DataFrame,k: int=4) -> pd.DataFrame:
    """Create reproducible K-means segments from log-scaled RFM features."""
    grouped=rfm(orders).dropna(subset=["recency","frequency","monetary"]).copy()
    if grouped.empty:
        grouped["segment"]=pd.Series(dtype="int64")
        return grouped
    count=min(int(k),len(grouped))
    values=np.log1p(grouped[["recency","frequency","monetary"]].clip(lower=0))
    grouped["segment"]=KMeans(n_clusters=count,n_init=10,random_state=42).fit_predict(StandardScaler().fit_transform(values))
    return grouped

def repeat_model(orders: pd.DataFrame,days: int=180):
    """Predict future repeat purchase from features measured before a cutoff."""
    cutoff=orders.order_purchase_timestamp.max()-pd.Timedelta(days=days)
    features=rfm(orders,cutoff)
    if features.empty: raise ValueError("Not enough historical customer data.")
    past=orders.loc[(orders.order_purchase_timestamp<=cutoff)&(orders.order_delivered_customer_date<=cutoff)]
    history=past.groupby("customer_unique_id")[["review_score","late_days"]].mean()
    features["review"]=history.review_score.reindex(features.index)
    features["late"]=history.late_days.reindex(features.index)
    features=features.replace([np.inf,-np.inf],np.nan).fillna(features.median(numeric_only=True)).fillna(0)
    future=set(orders.loc[orders.order_purchase_timestamp>cutoff,"customer_unique_id"])
    y=features.index.isin(future).astype(int)
    counts=pd.Series(y).value_counts()
    if len(counts)<2 or counts.min()<2: raise ValueError("The selected time window does not contain enough repeat and non-repeat customers.")
    xtr,xte,ytr,yte=train_test_split(features,y,test_size=.25,stratify=y,random_state=42)
    model=RandomForestClassifier(n_estimators=200,min_samples_leaf=20,class_weight="balanced_subsample",random_state=42,n_jobs=-1).fit(xtr,ytr)
    prob=model.predict_proba(xte)[:,1]
    score={"ROC AUC":float(roc_auc_score(yte,prob)),"Average precision":float(average_precision_score(yte,prob)),"Base repeat rate":float(np.mean(yte)),"Evaluation customers":int(len(yte)),"Cutoff date":cutoff.strftime("%Y-%m-%d")}
    return model,score

def forecast(orders: pd.DataFrame,weeks: int=8,test: int=8):
    """Fit a linear weekly trend and compare it with a last-week baseline."""
    weekly=orders.set_index("order_purchase_timestamp").price.resample("W-SUN").sum().asfreq("W-SUN",fill_value=0)
    if len(weekly)>=3: weekly=weekly.iloc[1:-1]
    weekly=weekly.tail(52)
    if len(weekly)<12: raise ValueError("At least 12 complete weeks are required for a trend forecast.")
    test_count=min(int(test),max(4,len(weekly)//5))
    x=np.arange(len(weekly)).reshape(-1,1); split=len(weekly)-test_count
    model=LinearRegression().fit(x[:split],weekly.iloc[:split])
    hold=np.clip(model.predict(x[split:]),0,None); naive=float(weekly.iloc[split-1])
    errors={"Trend model MAE (R$)":float(np.mean(np.abs(hold-weekly.iloc[split:].to_numpy()))),"Last-week baseline MAE (R$)":float(np.mean(np.abs(naive-weekly.iloc[split:].to_numpy()))),"Holdout weeks":int(test_count)}
    model.fit(x,weekly.to_numpy())
    index=pd.date_range(weekly.index[-1]+pd.offsets.Week(weekday=6),periods=weeks,freq="W-SUN")
    prediction=np.clip(model.predict(np.arange(len(weekly),len(weekly)+weeks).reshape(-1,1)),0,None)
    return weekly,pd.Series(prediction,index=index,name="Forecast"),errors

def sentiment_model(data: dict[str,pd.DataFrame]):
    """Train a Portuguese review classifier; neutral 3-star reviews are omitted."""
    reviews=data["reviews"].dropna(subset=["review_comment_message"]).copy()
    reviews["review_comment_message"]=reviews.review_comment_message.astype(str).str.strip()
    reviews=reviews.loc[reviews.review_comment_message.str.len()>=8]
    reviews=reviews.loc[reviews.review_score.isin([1,2,4,5])]
    y=(reviews.review_score>=4).astype(int)
    if len(reviews)<100 or y.value_counts().min()<10: raise ValueError("Not enough labelled Portuguese review text.")
    xtr,xte,ytr,yte=train_test_split(reviews.review_comment_message,y,test_size=.25,stratify=y,random_state=42)
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=3,max_features=30000,strip_accents="unicode"),LogisticRegression(max_iter=1000,class_weight="balanced",random_state=42))
    model.fit(xtr,ytr)
    report=pd.DataFrame(classification_report(yte,model.predict(xte),labels=[0,1],target_names=["Negative (1–2 stars)","Positive (4–5 stars)"],output_dict=True,zero_division=0)).T
    terms=pd.Series(model[1].coef_[0],index=model[0].get_feature_names_out()).nsmallest(20)
    return model,report,terms.index.tolist()

def recommend(orders: pd.DataFrame,lines: pd.DataFrame,category: str,n: int=5) -> pd.Series:
    """Find categories purchased by customers who bought a selected category."""
    if category not in set(lines.category.dropna().unique()): return pd.Series(dtype="int64")
    joined=lines.merge(orders[["order_id","customer_unique_id"]],on="order_id",how="inner",validate="many_to_one")
    buyers=set(joined.loc[joined.category==category,"customer_unique_id"])
    other=joined.loc[joined.customer_unique_id.isin(buyers)&(joined.category!=category)]
    return other.groupby("category").customer_unique_id.nunique().nlargest(n)
