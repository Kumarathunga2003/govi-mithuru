"""Streamlit farmer dashboard. Talks to the FastAPI backend over HTTP.

Run the backend first (see backend/README.md), then:
    streamlit run app.py
"""

import os

import pandas as pd
import requests
import streamlit as st

BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")
MODEL_LABELS = {
    "random_forest": "Random Forest",
    "gradient_boosting": "Gradient Boosting",
    "naive": "Naive baseline (last price)",
}

st.set_page_config(page_title="Vegetable Price Forecasting", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;800&family=Noto+Sans+Sinhala&family=Noto+Sans+Tamil&display=swap');
.tail,.bill,.board,h2,h3{font-family:'Baloo 2','Noto Sans Sinhala','Noto Sans Tamil',sans-serif}
.tail{background:#0F5132;text-align:center;padding:1.4rem;border:6px solid #F2B705;outline:6px solid #A4161A;margin:8px 6px 22px;border-radius:18px}
.tail h1{color:#FFF4CC;text-shadow:3px 3px 0 #A4161A;margin:0}.tail p{color:#fff;margin:.2rem}
.board{background:#1E2B26;color:#F4F1DE;border:10px solid #8A5A2B;padding:.6rem 1rem;overflow-x:auto;margin-bottom:1rem}
.board table{width:100%}.board td,.board th{text-align:right;border:0;border-bottom:1px dashed #6B7F76}
.bill{background:#FFFDF4;color:#14291F;border-top:8px solid #0F5132;border-bottom:3px dashed #8A5A2B;padding:1rem;margin-bottom:1rem}
.bill b{display:block;font-size:1.8rem}.win{background:#FFE8A3;border-top-color:#A4161A}
</style><div class="tail"><h1>Where should your harvest go?</h1>
<p>ඔබේ අස්වැන්න කොහේ විකුණමුද?</p><p>உங்கள் அறுவடையை எங்கே விற்கலாம்?</p>
<p>Vegetable Market Price Forecasting</p></div>""", unsafe_allow_html=True)
st.caption("Advisory estimates in LKR/kg. Not guaranteed prices or profits.")


def api_get(path, **params):
    response = requests.get(f"{BACKEND_URL}{path}", params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def api_post(path, payload):
    response = requests.post(f"{BACKEND_URL}{path}", json=payload, timeout=60)
    response.raise_for_status()
    return response.json()


try:
    vegetables = api_get("/api/vegetables")["vegetables"]
    markets = api_get("/api/markets")["markets"]
except requests.RequestException:
    st.error(f"Cannot reach the backend at {BACKEND_URL}. Start it with uvicorn first.")
    st.stop()

if not vegetables or not markets:
    st.warning("The database is empty. Import a price CSV from the backend first.")
    st.stop()

def latest(vegetable, market):
    try:
        row = api_get("/api/prices", vegetable=vegetable, market=market)["prices"][-1]
        return f"{row['price_lkr_per_kg']:,.0f} <small>{row['date']}</small>"
    except requests.HTTPError:
        return "no data"


head = "".join(f"<th>{m}</th>" for m in markets)
body = "".join(f"<tr><td>{v.title()}</td>" + "".join(f"<td>{latest(v, m)}</td>" for m in markets) + "</tr>"
               for v in vegetables)
st.markdown(f"<div class='board'>Latest prices in the database, LKR per kg<table><tr><th></th>{head}</tr>{body}</table></div>",
            unsafe_allow_html=True)

tab_history, tab_forecast, tab_compare, tab_admin = st.tabs(
    ["Price history", "Forecast", "Selling comparison", "Administrator"]
)

# ---------- Tab 1: history ----------
with tab_history:
    col1, col2 = st.columns(2)
    veg = col1.selectbox("Vegetable", vegetables, key="hist_veg")
    mkt = col2.selectbox("Market", markets, key="hist_mkt")
    prices = api_get("/api/prices", vegetable=veg, market=mkt)["prices"]
    df = pd.DataFrame(prices)
    df["date"] = pd.to_datetime(df["date"])
    st.line_chart(df.set_index("date")["price_lkr_per_kg"])
    st.caption("Observed historical prices (LKR/kg).")

# ---------- Tab 2: forecast ----------
with tab_forecast:
    col1, col2, col3 = st.columns(3)
    veg = col1.selectbox("Vegetable", vegetables, key="fc_veg")
    mkt = col2.selectbox("Market", markets, key="fc_mkt")
    model = col3.selectbox("Model", list(MODEL_LABELS), format_func=MODEL_LABELS.get, key="fc_model")

    try:
        fc = api_get("/api/forecast", vegetable=veg, market=mkt, model=model)
        st.subheader("Predicted prices for the next 7 days (estimates)")
        table = pd.DataFrame(fc["forecasts"]).rename(columns={
            "date": "Date",
            "predicted_price_lkr_per_kg": "Predicted LKR/kg",
            "lower_estimate": "Lower estimate",
            "upper_estimate": "Upper estimate",
        })
        st.dataframe(table[["Date", "Predicted LKR/kg", "Lower estimate", "Upper estimate"]],
                     hide_index=True, width="stretch")
        st.caption(fc["disclaimer"])

        ev = api_get("/api/evaluation", vegetable=veg, market=mkt)
        st.subheader("Model accuracy on held-out recent data")
        rows = [
            {"Model": MODEL_LABELS[name], "MAE (LKR/kg)": m["mae"],
             "RMSE (LKR/kg)": m["rmse"], "MAPE (%)": m["mape_percent"]}
            for name, m in ev["results"].items()
        ]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.caption(f"Test period starts {ev['split_date']}. Lower error is better.")
    except requests.HTTPError as exc:
        st.error(f"Forecast not available: {exc.response.json().get('detail', exc)}")

# ---------- Tab 3: selling comparison ----------
with tab_compare:
    veg = st.selectbox("Vegetable", vegetables, key="cmp_veg")
    col1, col2, col3 = st.columns(3)
    quantity = col1.number_input("Harvest quantity (kg)", min_value=1.0, value=500.0, step=10.0)
    day = col2.slider("Forecast day (days ahead)", 1, 7, 3)
    cmp_model = col3.selectbox("Model", list(MODEL_LABELS), format_func=MODEL_LABELS.get, key="cmp_model")

    st.write("Transport cost (LKR) to each market:")
    selected = st.multiselect("Markets to compare", markets, default=markets[:3], key="cmp_markets")
    transport = {}
    if selected:
        cols = st.columns(len(selected))
        for col, market in zip(cols, selected):
            transport[market] = col.number_input(market, min_value=0.0, value=5000.0,
                                                 step=500.0, key=f"tc_{market}")

    if st.button("Compare markets", type="primary", disabled=not selected):
        payload = {
            "vegetable": veg,
            "quantity_kg": quantity,
            "forecast_day": day,
            "model": cmp_model,
            "markets": [{"market": m, "transport_cost_lkr": transport[m]} for m in selected],
        }
        try:
            result = api_post("/api/selling-comparison", payload)
            st.success(f"Highest estimated net return: **{result['best_market']}**")
            for col, row in zip(st.columns(len(result["comparison"])), result["comparison"]):
                best = "win" if row["market"] == result["best_market"] else ""
                col.markdown(f"<div class='bill {best}'>{row['market']}<b>LKR {row['net_lkr']:,.0f}</b>"
                             f"Price {row['predicted_price_lkr_per_kg']:,.0f}/kg<br>"
                             f"Transport {row['transport_lkr']:,.0f}</div>", unsafe_allow_html=True)
            table = pd.DataFrame(result["comparison"]).rename(columns={
                "market": "Market",
                "predicted_price_lkr_per_kg": "Predicted LKR/kg",
                "gross_lkr": "Gross (LKR)",
                "transport_lkr": "Transport (LKR)",
                "net_lkr": "Net (LKR)",
            })
            st.dataframe(table, hide_index=True, width="stretch")
            st.caption("Net = quantity x predicted price - transport cost. "
                       "Assumes all produce sells at the predicted price; excludes spoilage and handling.")
        except requests.HTTPError as exc:
            st.error(f"Comparison failed: {exc.response.json().get('detail', exc)}")

# ---------- Tab 4: admin ----------
with tab_admin:
    st.write("Upload a CSV with columns: `date, vegetable, market, price_lkr_per_kg`.")
    key = st.text_input("Administrator key", type="password")
    upload = st.file_uploader("Price CSV", type="csv")
    if st.button("Import prices", disabled=not (key and upload)):
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/admin/import",
                headers={"X-Admin-Key": key},
                files={"file": (upload.name, upload.getvalue(), "text/csv")},
                timeout=120,
            )
            if response.ok:
                st.success(f"Imported {response.json()['rows_imported']} rows.")
            else:
                st.error(response.json().get("detail", "Import failed."))
        except requests.RequestException as exc:
            st.error(f"Could not reach the backend: {exc}")
