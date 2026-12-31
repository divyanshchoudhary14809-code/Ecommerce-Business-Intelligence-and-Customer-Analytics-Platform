from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import core

st.set_page_config(page_title="Olist | E-Commerce Intelligence Studio", page_icon="◈", layout="wide")

MINT, BLUE, AMBER, CORAL, VIOLET = "#55E6C1", "#6EA8FE", "#FFC46B", "#FF7B72", "#B69CFF"
PALETTE = [MINT, BLUE, AMBER, CORAL, VIOLET, "#78DCE8", "#F2A7D8"]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'Manrope',sans-serif}
.stApp{background:radial-gradient(circle at 80% 0%,#1b3151 0%,#101a2d 38%,#0b1220 78%)}
[data-testid="stHeader"]{background:rgba(11,18,32,.78)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#101b2f 0%,#0c1424 100%);border-right:1px solid #263a55}
[data-testid="stSidebar"] *{color:#d8e5f5}
.block-container{max-width:1480px;padding-top:1.6rem;padding-bottom:3rem}
h1,h2,h3{letter-spacing:-.035em} h1{font-weight:800}
.eyebrow{color:#8da9c9;text-transform:uppercase;letter-spacing:.17em;font:500 11px 'DM Mono',monospace;margin-bottom:.35rem}
.hero{border:1px solid #2b4562;border-radius:22px;padding:26px 30px;background:linear-gradient(120deg,rgba(30,66,87,.88),rgba(30,39,69,.72) 58%,rgba(71,52,87,.6));box-shadow:0 18px 55px rgba(0,0,0,.18);margin:4px 0 20px}
.hero-title{font-size:clamp(25px,3vw,40px);font-weight:800;line-height:1.1;color:#f4f8ff;margin:3px 0 8px}
.hero-sub{color:#c2d3e7;font-size:14px;max-width:850px;line-height:1.65}
.hero-tag{display:inline-block;color:#102a2a;background:#76f0cc;padding:5px 10px;border-radius:999px;font:600 10px 'DM Mono',monospace;text-transform:uppercase;letter-spacing:.08em}
div[data-testid="stMetric"]{background:linear-gradient(150deg,rgba(29,47,71,.88),rgba(17,30,49,.84));border:1px solid #2a405c;padding:15px 17px;border-radius:16px;min-height:112px}
div[data-testid="stMetricLabel"]{color:#a9bfd8;font-size:12px}
div[data-testid="stMetricValue"]{color:#f4f7fd;font-weight:800}
div[data-testid="stMetricDelta"]{font-family:'DM Mono',monospace}
.section-kicker{color:#70ddc1;text-transform:uppercase;letter-spacing:.12em;font:500 10px 'DM Mono',monospace;margin:18px 0 3px}
.insight{background:rgba(32,54,75,.65);border-left:3px solid #55e6c1;border-radius:0 12px 12px 0;padding:12px 15px;color:#cfdeef;font-size:13px;line-height:1.55}
div[data-testid="stDataFrame"]{border:1px solid #2a405c;border-radius:12px;overflow:hidden}
.stButton button{border-radius:10px;border:1px solid #55e6c1;background:#55e6c1;color:#0d2025;font-weight:800}
.stButton button:hover{border-color:#9cf6de;color:#0d2025;background:#9cf6de}
hr{border-color:#263a55}
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading and joining the Olist tables…")
def load_project():
    tables = core.load()
    orders, lines = core.build(tables)
    return tables, orders, lines

@st.cache_data(show_spinner="Building customer segments…")
def cached_segments(orders: pd.DataFrame) -> pd.DataFrame:
    return core.segments(orders)

@st.cache_resource(show_spinner="Training the repeat-purchase model…")
def cached_repeat_model(orders: pd.DataFrame):
    return core.repeat_model(orders)

@st.cache_resource(show_spinner="Training the Portuguese review sentiment model…")
def cached_sentiment_model(tables):
    return core.sentiment_model(tables)

def chart_layout(fig, height=360):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      height=height, margin=dict(l=10,r=10,t=50,b=10),
                      font=dict(family="Manrope, sans-serif",color="#dce7f5"),
                      title=dict(font=dict(size=15,color="#f2f6fc")), legend=dict(bgcolor="rgba(0,0,0,0)"))
    return fig

def money(value): return f"R$ {value:,.0f}"
def pct(value): return f"{value:.1%}" if pd.notna(value) else "—"

def heading(kicker,title,subtitle):
    st.markdown(f'<div class="eyebrow">{kicker}</div>',unsafe_allow_html=True)
    st.title(title)
    st.caption(subtitle)

def hero(title,subtitle,tag):
    st.markdown(f'<div class="hero"><span class="hero-tag">{tag}</span><div class="hero-title">{title}</div><div class="hero-sub">{subtitle}</div></div>',unsafe_allow_html=True)

def metrics_row(items):
    cols=st.columns(len(items))
    for col,(label,value,delta) in zip(cols,items): col.metric(label,value,delta)

try:
    tables,orders_all,lines_all=load_project()
except FileNotFoundError as exc:
    st.title("Olist Intelligence Studio")
    st.error("The Olist dataset tables could not be loaded.")
    st.markdown("Place the original Olist CSV files in data/raw/, or set the OLIST_DATA_DIR environment variable to their folder. Required file names are listed in the README.")
    st.code(str(exc),language="text")
    st.stop()
except Exception as exc:
    st.title("Olist Intelligence Studio")
    st.error(f"Data preparation failed: {exc}")
    st.stop()

if orders_all.empty:
    st.error("No eligible orders were found after data preparation.")
    st.stop()

min_date=orders_all.order_purchase_timestamp.min().date()
max_date=orders_all.order_purchase_timestamp.max().date()
states=sorted(orders_all.customer_state.dropna().astype(str).unique().tolist())

with st.sidebar:
    st.markdown("<div class='eyebrow'>Retail intelligence suite</div>",unsafe_allow_html=True)
    st.markdown("## ◈ Olist Studio")
    st.caption("A multi-lens view of Brazilian marketplace performance")
    page=st.radio("Workspace",["Command Center","Revenue Studio","Customer Atlas","Product Observatory","Delivery Pulse","Voice of Customer","Growth Outlook","Data Explorer"],label_visibility="collapsed")
    st.divider()
    st.markdown("<div class='eyebrow'>Global filters</div>",unsafe_allow_html=True)
    dates=st.date_input("Order purchase window",value=(min_date,max_date),min_value=min_date,max_value=max_date)
    start_date,end_date=dates if isinstance(dates,(tuple,list)) and len(dates)==2 else (dates,dates)
    chosen_states=st.multiselect("Customer state",states,default=states)
    st.divider()
    st.caption("Brazilian E-Commerce Public Dataset by Olist")
    st.caption("Currency · Brazilian real (R$)")

if not chosen_states:
    st.warning("Select at least one customer state in the sidebar.")
    st.stop()

start=pd.Timestamp(start_date)
end=pd.Timestamp(end_date)+pd.Timedelta(days=1)
orders=orders_all.loc[
    orders_all.order_purchase_timestamp.ge(start)
    & orders_all.order_purchase_timestamp.lt(end)
    & orders_all.customer_state.astype(str).isin(chosen_states)
].copy()
order_ids=set(orders.order_id)
lines=lines_all.loc[lines_all.order_id.isin(order_ids)].copy()
payments=tables["payments"].loc[tables["payments"].order_id.isin(order_ids)].copy()
reviews=tables["reviews"].loc[tables["reviews"].order_id.isin(order_ids)].copy()

if orders.empty:
    st.info("No orders match the selected date and state filters.")
    st.stop()

revenue=float(orders.price.sum())
order_count=int(orders.order_id.nunique())
customers=int(orders.customer_unique_id.nunique())
aov=revenue/order_count if order_count else 0
avg_review=float(orders.review_score.mean())

if page=="Command Center":
    hero("The marketplace, at a glance.","A decision cockpit for sales momentum, customer reach and fulfilment quality. Use the shared filters to move from the full Olist history into a focused market view.","Executive pulse · 01")
    monthly=orders.set_index("order_purchase_timestamp").price.resample("MS").sum().rename("Revenue").reset_index()
    delta=None
    if len(monthly)>=2 and monthly.Revenue.iloc[-2]:
        delta=f"{(monthly.Revenue.iloc[-1]/monthly.Revenue.iloc[-2]-1)*100:+.1f}% vs prior month"
    delivered=orders.dropna(subset=["late_days"])
    on_time=float(delivered.late_days.le(0).mean()) if len(delivered) else np.nan
    repeat_share=float((orders.groupby("customer_unique_id").order_id.nunique()>1).mean())
    metrics_row([("Merchandise revenue",money(revenue),delta),("Orders",f"{order_count:,}",None),
                 ("Unique customers",f"{customers:,}",None),("Average order value",f"R$ {aov:,.2f}",None),
                 ("On-time / early delivery",pct(on_time),None)])
    left,right=st.columns([1.55,1])
    with left:
        st.markdown("<div class='section-kicker'>01 / Commercial rhythm</div>",unsafe_allow_html=True)
        fig=px.area(monthly,x="order_purchase_timestamp",y="Revenue",title="Monthly merchandise revenue",color_discrete_sequence=[MINT])
        fig.update_traces(line_width=2.5,fill="tozeroy",fillcolor="rgba(85,230,193,.15)")
        fig.update_xaxes(title="",showgrid=False)
        fig.update_yaxes(title="Revenue (R$)",gridcolor="rgba(150,175,205,.12)")
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    with right:
        st.markdown("<div class='section-kicker'>02 / Category mix</div>",unsafe_allow_html=True)
        cat=core.performance(lines,"category").head(9).reset_index()
        fig=px.treemap(cat,path=["category"],values="revenue",color="avg_review",
                       color_continuous_scale=[CORAL,AMBER,MINT],title="Revenue footprint by category")
        fig.update_traces(textinfo="label+percent parent",marker=dict(line=dict(width=1,color="#102033")))
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    left,right=st.columns(2)
    with left:
        st.markdown("<div class='section-kicker'>03 / Regional demand</div>",unsafe_allow_html=True)
        state=orders.groupby("customer_state").agg(Revenue=("price","sum"),Orders=("order_id","nunique")).sort_values("Revenue").tail(12).reset_index()
        fig=px.bar(state,x="Revenue",y="customer_state",orientation="h",color="Revenue",
                   color_continuous_scale=["#31506f",MINT],title="Top customer states by revenue",
                   hover_data={"Orders":True,"Revenue":":,.0f"})
        fig.update_layout(coloraxis_showscale=False,yaxis_title="",xaxis_title="Revenue (R$)")
        st.plotly_chart(chart_layout(fig,370),use_container_width=True)
    with right:
        st.markdown("<div class='section-kicker'>04 / Customer experience</div>",unsafe_allow_html=True)
        score=reviews.review_score.value_counts().reindex([1,2,3,4,5],fill_value=0).rename_axis("Stars").reset_index(name="Reviews")
        fig=px.bar(score,x="Stars",y="Reviews",color="Stars",color_continuous_scale=[CORAL,AMBER,MINT],title="Review score distribution",text="Reviews")
        fig.update_layout(coloraxis_showscale=False,xaxis_title="Star rating",yaxis_title="Reviews")
        st.plotly_chart(chart_layout(fig,370),use_container_width=True)
    st.markdown(f"<div class='insight'>Across the selected market, <b>{repeat_share:.1%}</b> of customers placed more than one order in this window. The average recorded review score is <b>{avg_review:.2f} / 5</b>. These are descriptive indicators, not causal explanations.</div>",unsafe_allow_html=True)

elif page=="Revenue Studio":
    heading("Commercial analytics · 02","Revenue Studio","Follow the money from monthly momentum to basket shape and payment mix.")
    monthly=orders.set_index("order_purchase_timestamp").resample("MS").agg(Revenue=("price","sum"),Orders=("order_id","nunique"),Freight=("freight_value","sum")).reset_index()
    metrics_row([("Merchandise sales",money(revenue),None),("Freight collected",money(float(orders.freight_value.sum())),None),("Average basket",f"R$ {aov:,.2f}",None),("Items sold",f"{len(lines):,}",None)])
    left,right=st.columns([1.5,1])
    with left:
        fig=px.line(monthly,x="order_purchase_timestamp",y=["Revenue","Freight"],markers=True,title="Revenue and freight over time",color_discrete_sequence=[MINT,AMBER])
        fig.update_xaxes(title=""); fig.update_yaxes(title="R$",gridcolor="rgba(150,175,205,.12)")
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    with right:
        pay=payments.groupby("payment_type").payment_value.sum().sort_values(ascending=False).reset_index()
        fig=px.pie(pay,names="payment_type",values="payment_value",hole=.62,title="How customers paid",color_discrete_sequence=PALETTE)
        fig.update_traces(textposition="inside",textinfo="percent+label")
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    left,right=st.columns(2)
    with left:
        basket=orders.loc[orders.price<=orders.price.quantile(.99)]
        fig=px.histogram(basket,x="price",nbins=45,marginal="box",title="Order merchandise value · 99th percentile trimmed",color_discrete_sequence=[BLUE])
        fig.update_xaxes(title="Order merchandise value (R$)"); fig.update_yaxes(title="Orders")
        st.plotly_chart(chart_layout(fig,360),use_container_width=True)
    with right:
        activity=orders.assign(Weekday=orders.order_purchase_timestamp.dt.day_name(),Hour=orders.order_purchase_timestamp.dt.hour).groupby(["Weekday","Hour"]).order_id.nunique().reset_index(name="Orders")
        days=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        heat=activity.pivot(index="Weekday",columns="Hour",values="Orders").reindex(days).fillna(0)
        fig=px.imshow(heat,aspect="auto",color_continuous_scale="Mint",title="Shopping rhythm · weekday × hour",labels=dict(x="Hour of day",y="",color="Orders"))
        st.plotly_chart(chart_layout(fig,360),use_container_width=True)
    st.markdown("<div class='insight'>Merchandise revenue is calculated from item prices. Freight is shown separately so shipping charges are not mixed into product sales.</div>",unsafe_allow_html=True)

elif page=="Customer Atlas":
    heading("Customer intelligence · 03","Customer Atlas","Translate transaction history into customer value, recency and loyalty signals.")
    with st.spinner("Mapping customer segments…"):
        rfm=cached_segments(orders)
    if rfm.empty:
        st.info("Not enough customer history is available for segmentation."); st.stop()
    repeat_share=float((rfm.frequency>1).mean())
    metrics_row([("Customers mapped",f"{len(rfm):,}",None),("Repeat-customer share",pct(repeat_share),None),
                 ("Median recency",f"{rfm.recency.median():.0f} days",None),
                 ("Median customer spend",f"R$ {rfm.monetary.median():,.2f}",None)])
    rfm=rfm.copy()
    rfm["Segment label"]=rfm.segment.map(lambda value:f"Segment {int(value)+1}")
    profile=rfm.groupby("Segment label").agg(Customers=("frequency","size"),Avg_recency=("recency","mean"),Avg_orders=("frequency","mean"),Avg_spend=("monetary","mean"),Avg_review=("review","mean")).reset_index()
    left,right=st.columns([1.3,1])
    with left:
        fig=px.scatter(rfm.reset_index(),x="recency",y="monetary",size="frequency",color="Segment label",
                       hover_data=["frequency","review","late"],log_y=True,title="Customer value map · recency vs spend",
                       color_discrete_sequence=PALETTE,labels={"recency":"Days since last order","monetary":"Lifetime spend (R$)"})
        st.plotly_chart(chart_layout(fig,420),use_container_width=True)
    with right:
        fig=px.bar(profile.sort_values("Customers"),x="Customers",y="Segment label",orientation="h",color="Avg_spend",color_continuous_scale=["#34516e",MINT],title="Segment population and value")
        fig.update_layout(coloraxis_showscale=False,yaxis_title="")
        st.plotly_chart(chart_layout(fig,420),use_container_width=True)
    st.subheader("Segment profile")
    st.dataframe(profile.style.format({"Avg_recency":"{:.0f} days","Avg_orders":"{:.2f}","Avg_spend":"R$ {:,.2f}","Avg_review":"{:.2f}"}),use_container_width=True,hide_index=True)
    st.caption("K-means segments are statistical clusters, not pre-existing customer types. Cluster numbers are arbitrary and may change with filters.")
    st.divider()
    st.subheader("Repeat-purchase signal")
    st.write("Train a time-window model using customer history available before a cutoff date. Average precision is more informative than accuracy when repeat purchasers are uncommon.")
    if st.button("Train repeat-purchase model",key="train_repeat"):
        try:
            model,scores=cached_repeat_model(orders)
            st.session_state["repeat_model"]=model; st.session_state["repeat_scores"]=scores
        except Exception as exc:
            st.warning(f"The model could not be trained on this filtered period: {exc}")
    if "repeat_scores" in st.session_state:
        score=st.session_state["repeat_scores"]
        q1,q2,q3=st.columns(3)
        q1.metric("Average precision",f"{score['Average precision']:.3f}")
        q2.metric("Base repeat rate",pct(score["Base repeat rate"]))
        q3.metric("Evaluation customers",f"{score['Evaluation customers']:,}")
        st.caption(f"Historical feature cutoff: {score['Cutoff date']} · ROC AUC: {score['ROC AUC']:.3f}")
        model=st.session_state["repeat_model"]
        importance=pd.Series(model.feature_importances_,index=model.feature_names_in_).sort_values()
        fig=px.bar(x=importance.values,y=importance.index,orientation="h",title="Repeat-purchase model feature importance",color=importance.values,color_continuous_scale=["#34516e",MINT])
        fig.update_layout(coloraxis_showscale=False,xaxis_title="Importance",yaxis_title="")
        st.plotly_chart(chart_layout(fig,300),use_container_width=True)

elif page=="Product Observatory":
    heading("Merchandising intelligence · 04","Product Observatory","Find the categories and sellers that drive marketplace value—and where customer experience needs attention.")
    category_perf=core.performance(lines,"category").reset_index()
    seller_perf=core.performance(lines,"seller_id").reset_index()
    top=category_perf.iloc[0] if len(category_perf) else None
    metrics_row([("Categories with sales",f"{category_perf.category.nunique():,}",None),
                 ("Active sellers",f"{seller_perf.seller_id.nunique():,}",None),
                 ("Leading category",str(top.category)[:22] if top is not None else "—",None),
                 ("Top category revenue",money(float(top.revenue)) if top is not None else "—",None)])
    left,right=st.columns(2)
    with left:
        fig=px.bar(category_perf.head(15).sort_values("revenue"),x="revenue",y="category",orientation="h",color="avg_review",color_continuous_scale=[CORAL,AMBER,MINT],title="Top 15 categories · revenue and rating",hover_data={"orders":True,"units":True,"revenue":":,.0f"})
        fig.update_layout(yaxis_title="",xaxis_title="Revenue (R$)")
        st.plotly_chart(chart_layout(fig,500),use_container_width=True)
    with right:
        minimum=st.slider("Minimum seller orders",min_value=1,max_value=100,value=20,step=1)
        eligible=seller_perf.loc[seller_perf.orders>=minimum]
        fig=px.scatter(eligible,x="orders",y="revenue",size="units",color="avg_review",hover_name="seller_id",color_continuous_scale=[CORAL,AMBER,MINT],title="Seller portfolio · scale vs revenue",labels={"orders":"Unique orders","revenue":"Revenue (R$)"})
        st.plotly_chart(chart_layout(fig,500),use_container_width=True)
    st.subheader("Category opportunity table")
    st.dataframe(category_perf.head(25).style.format({"revenue":"R$ {:,.0f}","avg_review":"{:.2f}","orders":"{:,.0f}","units":"{:,.0f}"}),use_container_width=True,hide_index=True)
    st.divider()
    st.subheader("Cross-category discovery")
    categories=sorted(lines.category.dropna().unique().tolist())
    if categories:
        selected=st.selectbox("Customers who bought this category also bought…",categories)
        recommendations=core.recommend(orders,lines,selected)
        if len(recommendations):
            frame=recommendations.rename("Unique customers").reset_index()
            fig=px.bar(frame.sort_values("Unique customers"),x="Unique customers",y="category",orientation="h",title=f"Cross-category affinity from {selected}",color="Unique customers",color_continuous_scale=["#34516e",VIOLET])
            fig.update_layout(yaxis_title="",coloraxis_showscale=False)
            st.plotly_chart(chart_layout(fig,320),use_container_width=True)
        else:
            st.info("No cross-category purchase pattern was found for this selection in the current filter window.")

elif page=="Delivery Pulse":
    heading("Operations & experience · 05","Delivery Pulse","Measure delivery reliability and explore how fulfilment outcomes move with customer ratings.")
    delivered=orders.dropna(subset=["late_days","delivery_days"]).copy()
    if delivered.empty:
        st.info("No delivered orders with complete delivery dates are available in this filter window."); st.stop()
    late_rate=float(delivered.late_days.gt(0).mean())
    metrics_row([("Delivered orders",f"{len(delivered):,}",None),("Late delivery rate",pct(late_rate),None),
                 ("Average delivery time",f"{delivered.delivery_days.mean():.1f} days",None),
                 ("Median vs promise",f"{delivered.late_days.median():+.0f} days",None)])
    delivered["Delivery outcome"]=np.where(delivered.late_days>0,"Late","On time / early")
    left,right=st.columns(2)
    with left:
        fig=px.histogram(delivered,x="delivery_days",color="Delivery outcome",nbins=45,marginal="box",barmode="overlay",opacity=.78,title="Delivery time distribution",color_discrete_map={"Late":CORAL,"On time / early":MINT})
        fig.update_xaxes(title="Days from purchase to delivery")
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    with right:
        rating=delivered.groupby("Delivery outcome").review_score.agg(["mean","count"]).reset_index()
        fig=px.bar(rating,x="Delivery outcome",y="mean",color="Delivery outcome",text="count",title="Average review score by delivery outcome",color_discrete_map={"Late":CORAL,"On time / early":MINT},range_y=[0,5])
        fig.update_layout(showlegend=False,yaxis_title="Average review score",xaxis_title="")
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    left,right=st.columns([1.2,1])
    with left:
        fig=px.scatter(delivered.dropna(subset=["review_score"]),x="late_days",y="review_score",color="Delivery outcome",opacity=.35,color_discrete_map={"Late":CORAL,"On time / early":MINT},title="Delivery variance vs customer rating",labels={"late_days":"Days beyond promised date (+) / early (−)","review_score":"Review score"})
        fig.update_yaxes(range=[.5,5.5],dtick=1)
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    with right:
        by_state=delivered.groupby("customer_state").agg(Median_delay=("late_days","median"),Late_rate=("late_days",lambda v:v.gt(0).mean()),Orders=("order_id","nunique")).query("Orders >= 30").sort_values("Late_rate",ascending=False).head(12).reset_index()
        fig=px.bar(by_state,x="Late_rate",y="customer_state",orientation="h",color="Median_delay",color_continuous_scale=[MINT,AMBER,CORAL],title="States with the highest late-delivery rate",hover_data={"Orders":True,"Late_rate":":.1%"})
        fig.update_layout(yaxis_title="",xaxis_title="Late delivery rate")
        st.plotly_chart(chart_layout(fig,390),use_container_width=True)
    result=core.hypothesis_tests(orders)
    st.markdown(f"<div class='insight'>Mann–Whitney test p-value: <b>{result['Mann–Whitney p-value']:.4g}</b> · Spearman correlation between delivery delay and review score: <b>{result['Spearman rho (delay vs review)']:.3f}</b>. These are observational associations, not proof of cause.</div>",unsafe_allow_html=True)

elif page=="Voice of Customer":
    heading("Review intelligence · 06","Voice of Customer","Listen to review scores and Portuguese feedback to understand where the experience delights—or disappoints.")
    review_data=reviews.dropna(subset=["review_score"]).copy()
    if review_data.empty:
        st.info("No review records are available in this filter window."); st.stop()
    avg=float(review_data.review_score.mean())
    text_share=float(review_data.review_comment_message.fillna("").str.strip().ne("").mean())
    low_share=float(review_data.review_score.le(2).mean())
    metrics_row([("Reviews",f"{len(review_data):,}",None),("Average rating",f"{avg:.2f} / 5",None),("Low-score share",pct(low_share),None),("Reviews with text",pct(text_share),None)])
    left,right=st.columns(2)
    with left:
        dist=review_data.review_score.value_counts().reindex([1,2,3,4,5],fill_value=0).rename_axis("Stars").reset_index(name="Reviews")
        fig=px.bar(dist,x="Stars",y="Reviews",color="Stars",color_continuous_scale=[CORAL,AMBER,MINT],title="The rating spectrum",text="Reviews")
        fig.update_layout(coloraxis_showscale=False,xaxis_title="Star score")
        st.plotly_chart(chart_layout(fig,360),use_container_width=True)
    with right:
        comments=review_data.dropna(subset=["review_comment_message"]).copy()
        comments["message_length"]=comments.review_comment_message.astype(str).str.len()
        fig=px.histogram(comments.loc[comments.message_length>0],x="message_length",nbins=35,title="How much customers write",color_discrete_sequence=[VIOLET])
        fig.update_xaxes(title="Review message length (characters)")
        st.plotly_chart(chart_layout(fig,360),use_container_width=True)
    st.subheader("Customer words")
    negative=comments.loc[comments.review_score.le(2),["review_score","review_comment_message"]].sort_values("review_score")
    st.caption("Review comments are predominantly Portuguese. Neutral 3-star reviews are excluded when training the binary sentiment model.")
    with st.expander("Read a sample of low-rated comments"):
        if len(negative): st.dataframe(negative.head(20),use_container_width=True,hide_index=True)
        else: st.info("No low-rated written comments in this filtered window.")
    if st.button("Train Portuguese review sentiment model",key="train_sentiment"):
        try:
            model,report,terms=cached_sentiment_model(tables)
            st.session_state["sentiment_model"]=model
            st.session_state["sentiment_report"]=report
            st.session_state["negative_terms"]=terms
        except Exception as exc:
            st.warning(f"Sentiment model could not be trained: {exc}")
    if "sentiment_report" in st.session_state:
        st.subheader("Sentiment model evaluation")
        st.dataframe(st.session_state["sentiment_report"].style.format("{:.3f}"),use_container_width=True)
        st.write("Terms most associated with negative sentiment:")
        st.write(" · ".join(st.session_state["negative_terms"][:15]))
        text=st.text_area("Try a Portuguese customer review",placeholder="Ex.: O produto chegou atrasado e a embalagem estava danificada.")
        if st.button("Analyse review",key="analyse_review") and text.strip():
            model=st.session_state["sentiment_model"]
            probability=float(model.predict_proba([text])[0,1])
            st.metric("Model-estimated positive sentiment",pct(probability))
            st.caption("Text-classification estimate trained from review scores, not verified customer emotion.")
    else:
        st.info("Select the training button to build the review classifier. Model training is on demand so the dashboard opens quickly.")

elif page=="Growth Outlook":
    heading("Planning & forecasting · 07","Growth Outlook","A transparent short-horizon sales trend, benchmarked against a simple last-week baseline.")
    st.caption("The forecast is a lightweight trend model for exploration—not a full seasonal demand-planning system.")
    try:
        history,future,errors=core.forecast(orders)
    except Exception as exc:
        st.warning(f"Forecast unavailable for this date filter: {exc}"); st.stop()
    trend=pd.concat([
        pd.DataFrame({"Week":history.index,"Revenue":history.values,"Series":"Historical"}),
        pd.DataFrame({"Week":future.index,"Revenue":future.values,"Series":"Trend forecast"}),
    ],ignore_index=True)
    fig=px.line(trend,x="Week",y="Revenue",color="Series",markers=True,color_discrete_map={"Historical":BLUE,"Trend forecast":MINT},title="Weekly merchandise revenue · 8-week outlook")
    fig.update_traces(line=dict(width=2.5)); fig.update_layout(xaxis_title="",yaxis_title="Revenue (R$)")
    st.plotly_chart(chart_layout(fig,470),use_container_width=True)
    metrics_row([("Next 8-week trend sum",money(float(future.sum())),None),
                 ("Trend holdout MAE",money(errors["Trend model MAE (R$)"]),None),
                 ("Last-week baseline MAE",money(errors["Last-week baseline MAE (R$)"]),None),
                 ("Holdout weeks",str(errors["Holdout weeks"]),None)])
    if errors["Trend model MAE (R$)"]<errors["Last-week baseline MAE (R$)"]:
        st.markdown("<div class='insight'>The trend model beat the last-week baseline on this holdout window. This is a small benchmark, not proof that the forecast will remain accurate.</div>",unsafe_allow_html=True)
    else:
        st.markdown("<div class='insight'>The simple last-week baseline performed as well as or better than the trend model on this holdout window. Treat the trend projection cautiously.</div>",unsafe_allow_html=True)

elif page=="Data Explorer":
    heading("Data workspace · 08","Data Explorer","Inspect the analytical tables behind the dashboards and export filtered datasets for Excel, Power BI and Tableau.")
    choice=st.selectbox("Choose a prepared table",["Orders","Order items","Payments","Reviews","Products","Sellers","Customers"])
    table_map={"Orders":orders,"Order items":lines,"Payments":payments,"Reviews":reviews,"Products":tables["products"],"Sellers":tables["sellers"],"Customers":tables["customers"]}
    frame=table_map[choice]
    q1,q2,q3=st.columns(3)
    q1.metric("Rows",f"{len(frame):,}"); q2.metric("Columns",f"{len(frame.columns):,}"); q3.metric("Missing cells",f"{int(frame.isna().sum().sum()):,}")
    st.dataframe(frame.head(2000),use_container_width=True,hide_index=True)
    st.download_button(f"Download {choice.lower()} as CSV",data=frame.to_csv(index=False).encode("utf-8-sig"),file_name=f"olist_{choice.lower().replace(' ','_')}_filtered.csv",mime="text/csv")
    st.caption("The table preview is capped at 2,000 rows for browser responsiveness. CSV downloads contain all rows matching the current global filters where applicable.")

st.divider()
st.caption("Built for exploratory analytics with the Olist marketplace dataset. Monetary figures are Brazilian reais (R$). Revenue uses item price; the dataset has no product discount field.")
