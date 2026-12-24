"""Reusable Streamlit charts for observed prices and market comparisons."""
from __future__ import annotations
import pandas as pd
import streamlit as st

def render_price_history(prices: list[dict], title: str = "Observed historical prices") -> None:
    if not prices:
        st.info("No observed price history is available for this selection.")
        return
    frame = pd.DataFrame(prices)
    if not {"date", "price_lkr_per_kg"}.issubset(frame.columns):
        st.warning("Price history response has an unexpected format.")
        return
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["price_lkr_per_kg"] = pd.to_numeric(frame["price_lkr_per_kg"], errors="coerce")
    frame = frame.dropna().sort_values("date")
    if frame.empty:
        st.info("No valid observed prices are available.")
        return
    st.subheader(title)
    st.line_chart(frame.set_index("date")["price_lkr_per_kg"])
    st.caption("Observed historical prices, not forecasts (LKR/kg).")

def render_market_comparison(rows: list[dict], *, market_key: str = "market", value_key: str = "net_lkr") -> None:
    if not rows:
        st.info("No market comparison data is available.")
        return
    frame = pd.DataFrame(rows)
    if not {market_key, value_key}.issubset(frame.columns):
        st.warning("Market comparison response has an unexpected format.")
        return
    frame[value_key] = pd.to_numeric(frame[value_key], errors="coerce")
    frame = frame.dropna(subset=[market_key, value_key])
    if not frame.empty:
        st.bar_chart(frame.set_index(market_key)[value_key])
