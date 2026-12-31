# E-commerce Business Intelligence Platform

1. Download "Brazilian E-Commerce Public Dataset by Olist" from Kaggle and unzip into `data/raw/`.
2. `pip install -r requirements.txt`
3. `streamlit run app.py` (run from this folder)
4. `python -m src.export` creates CSVs for Excel, Power BI and Tableau.
5. Optional: `mysql -u root -p < database/mysql_schema.sql`, then import the CSVs
   (customers, sellers, products, orders first). `python database/mongodb_setup.py` loads reviews.
   The app reads the CSVs directly, not the databases.

## Limits
- Olist is Brazilian (R$, reviews in Portuguese) and has no discount field.
- Very few customers buy twice, so judge the repeat/churn model by average precision against the base rate.
- The forecast is a simple trend; compare it with the baseline shown.
- Recommendations are by category.

## Extras
- `notebooks/` 01-07, run in order.
- `dashboards/excel/` workbook (monthly category summary with SUMIFS and charts), Power Query and VBA code.
- `dashboards/powerbi/`, `dashboards/tableau/` build guides (dashboard files must be made in those apps).
- `database/load_mysql.py` loads MySQL.

## Not included
.pbix / .twbx files, and the CNN module (the dataset has no product images).
