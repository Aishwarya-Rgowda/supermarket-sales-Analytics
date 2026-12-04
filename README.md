# 🛒 Supermarket Sales Analytics Dashboard

[![Deploy on Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=Aishwarya-Rgowda%2Fsupermarket-sales-Analytics&branch=main&mainModule=app.py)

**Click the Deploy on Streamlit badge above** to publish this dashboard using Streamlit Community Cloud.

## 📌 Project Overview

This project is an interactive Supermarket Sales Analytics Dashboard developed using Python and Streamlit. It helps analyze supermarket sales data through tables, charts, and interactive visualizations.

## ✨ Features
- Sales data analysis
- Product-wise, category-wise and date-wise analysis
- Interactive Plotly charts
- KPI cards and key insights
- City, category, customer type and payment filters
- Dataset Explorer
- CSV fallback when MongoDB is unavailable

## 🛠️ Technologies Used
- Python
- Streamlit
- Pandas
- Plotly
- MongoDB

## 🚀 Deploy Online (Free)

1. Click the **Deploy on Streamlit** badge at the top of this README.
2. Sign in to Streamlit Community Cloud using GitHub.
3. Approve the requested GitHub access.
4. Confirm these settings:
   - Repository: `Aishwarya-Rgowda/supermarket-sales-Analytics`
   - Branch: `main`
   - Main file path: `app.py`
5. Click **Deploy** and wait for the app to finish building.

The app reads `supermarket_sales.csv` as a fallback when the local MongoDB server is unavailable. A local MongoDB server is not hosted by Streamlit Cloud.

## 📂 Project Files
- `app.py` – Main Streamlit application
- `supermarket_sales.csv` – Sales dataset
- `import_data.py` – Data import script
- `import_mongodb.py` – MongoDB connection/import script
- `requirements.txt` – Required Python libraries

## ▶️ Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the dashboard:

```bash
streamlit run app.py
```
