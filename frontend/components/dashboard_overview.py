
"""Reusable Streamlit dashboard overview for Govi Mithuru."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st


def render_dashboard_overview(
    insight: dict[str, Any],
    vegetable: str | None = None,
) -> None:
    """
    Display intelligent selling recommendations and market comparisons.

    This component receives the result from the backend market insights
    function or its corresponding API response.

    Member 5 can import and reuse this function in frontend/app.py.
    """

    if not isinstance(insight, dict):
        raise ValueError("Insight must be a dictionary.")

    required = {
        "recommended_market",
        "expected_net_lkr",
        "comparison",
        "advisory",
    }

    missing = required.difference(insight)

    if missing:
        raise ValueError(
            f"Insight response is missing fields: "
            f"{', '.join(sorted(missing))}"
        )

    # Display the official proposal market name when available.
    recommended_market = insight.get(
        "recommended_market_display",
        insight["recommended_market"],
    )

    # Dashboard heading.
    heading = "Intelligent Selling Recommendation"

    if vegetable:
        heading += f" - {vegetable.title()}"

    st.subheader(heading)

    # Main recommendation metrics.
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Recommended Market",
        str(recommended_market),
    )

    predicted_price = insight.get("predicted_price_lkr_per_kg")

    col2.metric(
        "Predicted Price",
        (
            f"LKR {float(predicted_price):,.2f}/kg"
            if predicted_price is not None
            else "Unavailable"
        ),
    )

    col3.metric(
        "Expected Net Proceeds",
        f"LKR {float(insight['expected_net_lkr']):,.2f}",
    )

    # Estimated income advantage.
    advantage = insight.get("income_advantage_lkr")

    if advantage is not None:
        st.success(
            "Estimated income advantage over the second-best market: "
            f"LKR {float(advantage):,.2f}"
        )
    else:
        st.info(
            "Only one market was available. "
            "A market-to-market income comparison cannot be calculated."
        )

    # Market comparison.
    st.subheader("Market Income Comparison")

    rows = insight["comparison"]

    if not isinstance(rows, list) or not rows:
        st.info("No market comparison data is available.")

    else:
        frame = pd.DataFrame(rows)

        # Use farmer-friendly names for display.
        if "market_display" in frame.columns:
            frame["Market"] = frame["market_display"]
        else:
            frame["Market"] = frame["market"]

        display_columns = {
            "Market": "Market",
            "predicted_price_lkr_per_kg": "Predicted Price (LKR/kg)",
            "gross_lkr": "Gross Proceeds (LKR)",
            "transport_lkr": "Transport Cost (LKR)",
            "net_lkr": "Net Proceeds (LKR)",
        }

        available_columns = [
            column
            for column in display_columns
            if column in frame.columns
        ]

        display_frame = frame[available_columns].rename(
            columns=display_columns
        )

        st.dataframe(
            display_frame,
            width="stretch",
            hide_index=True,
        )

        # Visual market comparison.
        if "net_lkr" in frame.columns:
            chart_data = frame.set_index("Market")[["net_lkr"]]

            st.caption("Estimated net proceeds by market")

            st.bar_chart(chart_data)

    # Advisory disclaimer.
    st.warning(
        str(insight["advisory"]),
        icon="⚠️",
    )
