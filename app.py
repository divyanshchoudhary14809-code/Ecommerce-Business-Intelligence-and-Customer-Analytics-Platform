import plotly.express as px
import streamlit as st
from src import core

st.set_page_config(page_title="E-commerce intelligence", layout="wide")

@st.cache_data
def data():
    d = core.load()
    return d, *core.build(d)

try:
    d, o, lines = data()
except FileNotFoundError as e:
    st.error(f"Put the Olist CSV files in data/raw. Missing: {e.filename}")
    st.stop()

page = st.sidebar.radio("View", ["Sales", "Customers", "Products and sellers",
                                 "Satisfaction", "Forecast", "Reviews"])
st.title(page)

if page == "Sales":
    a, b, c = st.columns(3)
    a.metric("Item revenue (R$)", f"{o.price.sum():,.0f}")
    b.metric("Orders", f"{len(o):,}")
    c.metric("Average order value (R$)", f"{o.price.mean():,.2f}")
    m = o.set_index("order_purchase_timestamp").price.resample("MS").sum()
    st.plotly_chart(px.line(m, labels={"value": "Revenue", "order_purchase_timestamp": "Month"}))
    st.plotly_chart(px.histogram(o[o.price < o.price.quantile(.99)], x="price", title="Order value distribution"))

elif page == "Customers":
    g = st.cache_data(core.segments)(o)
    st.metric("Repeat customers", f"{(g.frequency > 1).mean():.1%}")
    st.dataframe(g.groupby("segment")[["recency", "frequency", "monetary"]].mean()
                  .assign(customers=g.segment.value_counts()))
    if st.button("Train repeat-purchase model"):
        _, score = core.repeat_model(o)
        st.write(score)
        st.caption("Churn risk is 1 minus the repeat probability. An AUC near 0.5 means no useful signal.")

elif page == "Products and sellers":
    cat = core.performance(lines, "category")
    st.plotly_chart(px.bar(cat.head(15), y="revenue", title="Top categories"))
    n = st.slider("Minimum orders", 1, 200, 30)
    st.subheader("Worst-reviewed products")
    p = core.performance(lines, "product_id")
    st.dataframe(p[p.orders >= n].nsmallest(10, "avg_review"))
    st.subheader("Best sellers by revenue")
    st.dataframe(core.performance(lines, "seller_id").query("orders >= @n").head(10))
    st.subheader("Recommendations")
    pick = st.selectbox("Customer bought from", cat.index)
    r = core.recommend(o, lines, pick)
    st.dataframe(r) if len(r) else st.info("No cross-category purchases for this one yet.")

elif page == "Satisfaction":
    st.write(core.hypothesis_tests(o))
    st.plotly_chart(px.bar(o.groupby(o.late_days.gt(0).map({True: "Late", False: "On time or unknown"}))
                            .review_score.mean()))
    st.caption("Association, not proof of cause. Olist has no discount field, so discounts can't be tested.")

elif page == "Forecast":
    s, f, err = core.forecast(o)
    st.plotly_chart(px.line(x=list(s.index) + list(f.index), y=list(s) + list(f),
                            color=["actual"] * len(s) + ["forecast"] * len(f)))
    st.write(err)

else:
    model, report, complaints = st.cache_resource(lambda: core.sentiment_model(d))()
    st.dataframe(report)
    st.write("Words most linked to negative reviews:", ", ".join(complaints))
    text = st.text_area("Review in Portuguese")
    if text:
        st.metric("Chance it is positive", f"{model.predict_proba([text])[0, 1]:.0%}")
