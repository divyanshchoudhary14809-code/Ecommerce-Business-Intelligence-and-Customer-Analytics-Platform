# E-Commerce Business Intelligence & Customer Analytics Platform

An end-to-end analytics project built around the **Brazilian E-Commerce Public Dataset by Olist**. It explores marketplace revenue, customer value, product and seller outcomes, delivery reliability, payment behaviour and Portuguese customer reviews.

## Interactive Streamlit Studio

Run from the repository root:

~~~bash
pip install -r requirements.txt
streamlit run app.py
~~~

Eight dashboard views:
- **Command Center** — sales, orders, customers, AOV, state demand and review pulse.
- **Revenue Studio** — monthly merchandise revenue, freight, payment mix, basket distribution and shopping rhythm.
- **Customer Atlas** — RFM segmentation, repeat-customer share and optional repeat-purchase model.
- **Product Observatory** — category revenue, seller portfolio and cross-category recommendations.
- **Delivery Pulse** — delivery time, late rate and review relationships.
- **Voice of Customer** — review patterns, written feedback and optional Portuguese sentiment analysis.
- **Growth Outlook** — eight-week trend with a last-week baseline comparison.
- **Data Explorer** — inspect and download filtered analytical tables.

The dashboard uses a dark navy / mint / amber visual system with shared date and state filters. Data is read from data/raw by default. Set OLIST_DATA_DIR to use a different dataset location.

## Dataset

The source is the [Brazilian E-Commerce Public Dataset by Olist on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Place the original CSVs in data/raw using these filenames:

- olist_orders_dataset.csv
- olist_order_items_dataset.csv
- olist_customers_dataset.csv
- olist_products_dataset.csv
- olist_sellers_dataset.csv
- olist_order_payments_dataset.csv
- olist_order_reviews_dataset.csv
- olist_geolocation_dataset.csv (optional)
- product_category_name_translation.csv (optional)

The full dataset is not embedded in this source-code repository; download it separately from Kaggle. All monetary values are Brazilian reais (R$), and customer review text is predominantly Portuguese.

## Learning workflow

1. **Excel & Power Query** — data preparation, formulas, pivots, dashboard workbook and refresh macro.
2. **Python** — Pandas and NumPy processing, Matplotlib/Seaborn visual exploration.
3. **Statistics & Probability** — descriptive statistics, sampling, confidence intervals, correlation and hypothesis tests.
4. **Databases** — MySQL schema/load scripts and MongoDB review-document loader.
5. **Business Intelligence** — Power BI and Tableau dashboard guides with reusable CSV exports.
6. **Machine Learning** — RFM clustering, repeat-purchase prediction and a simple weekly sales trend.
7. **NLP** — Portuguese review sentiment using TF-IDF and Logistic Regression.
8. **Streamlit** — an interactive dashboard that brings the analyses together.

## Notebooks (run in order)

| Notebook | Focus |
|---|---|
| 01_Data_Collection.ipynb | Source files, table inventory and initial exploration |
| 02_Data_Cleaning.ipynb | Cleaning checks and joined analytical views |
| 03_Exploratory_Analysis.ipynb | Revenue, categories, payments, reviews and sellers |
| 04_Statistical_Analysis.ipynb | Descriptive statistics, sampling, confidence intervals and tests |
| 05_Customer_Segmentation.ipynb | RFM analysis and K-means segments |
| 06_Machine_Learning.ipynb | Repeat-purchase model, feature importance and trend forecast |
| 07_Review_Sentiment_Analysis.ipynb | Portuguese review sentiment and complaint phrases |

Install analysis tools with pip install -r requirements-analysis.txt. Run python -m src.export to create reusable CSVs in data/processed for Excel, Power BI and Tableau.

## Optional database setup

**MySQL:** Apply database/mysql_schema.sql, set MYSQL_URL (for example mysql+pymysql://user:password@localhost:3306/ecommerce) and run python -m database.load_mysql.

**MongoDB:** Set MONGODB_URI if needed and run python -m database.mongodb_setup.

Install optional database connectors with pip install -r requirements-db.txt.

## Dashboard tools

The repository includes an Excel workbook, Power Query and VBA starter files, plus Power BI and Tableau build guides. It does not include proprietary PBIX or TWBX files; create those in Power BI Desktop or Tableau using the exports.

## Definitions and limitations

- Merchandise revenue is item price; freight is reported separately.
- Average order value is merchandise revenue divided by unique eligible orders.
- Late delivery means actual delivery occurred after the estimated date. Orders without delivery dates are unknown, not on-time.
- Repeat-purchase modelling is exploratory. Average precision and the base repeat rate are more useful than accuracy when positive cases are rare.
- Review sentiment uses star scores as weak labels: 1–2 stars negative, 4–5 positive, 3-star neutral reviews excluded. This is not human-annotated sentiment ground truth.
- Forecasting uses a simple linear trend against a last-week baseline, not a production seasonal forecasting system.
- Recommendations are category-level co-purchase associations, not personalised causal recommendations.
- Olist does not contain a product discount field or product images; discount-impact analysis and product-image CNN classification are not claimed as implemented.

The dashboards describe patterns in historical Olist data. They do not establish causality or predict current market behaviour.
