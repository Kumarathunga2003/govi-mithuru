
"""
Intelligent selling recommendations for Govi Mithuru.

Compares estimated net proceeds across supported markets using
the existing revenue calculation.
"""

from __future__ import annotations

from math import isfinite
from typing import Any

from app.revenue import compare_markets


# Canonical market names used internally by the existing database/API.
SUPPORTED_MARKETS = (
    "Dambulla",
    "Peliyagoda",
    "Nuwara Eliya",
)

# Accept alternative names without changing internal identifiers.
MARKET_ALIASES = {
    "dambulla": "Dambulla",
    "peliyagoda": "Peliyagoda",
    "manning": "Peliyagoda",
    "peliyagoda/manning": "Peliyagoda",
    "nuwara eliya": "Nuwara Eliya",
}

# Names displayed to farmers according to the project proposal.
MARKET_DISPLAY_NAMES = {
    "Dambulla": "Dambulla",
    "Peliyagoda": "Peliyagoda/Manning",
    "Nuwara Eliya": "Nuwara Eliya",
}

ADVISORY = (
    "This recommendation is an estimate based on predicted prices "
    "and supplied transport costs. Actual prices, demand, quality, "
    "spoilage and other costs may change the result. "
    "It does not guarantee a price or profit."
)


def _validate_number(
    value: Any,
    field: str,
    allow_zero: bool = True,
) -> float:
    """Validate numeric inputs and reject invalid values."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number.")

    number = float(value)

    if not isfinite(number):
        raise ValueError(f"{field} must be finite.")

    if number < 0 or (not allow_zero and number == 0):
        rule = "zero or greater" if allow_zero else "greater than zero"
        raise ValueError(f"{field} must be {rule}.")

    return number


def recommend_selling_market(
    quantity_kg: float,
    market_options: list[dict],
) -> dict:
    """
    Recommend the market with the highest estimated net proceeds.

    Args:
        quantity_kg:
            Farmer's harvest quantity in kilograms.

        market_options:
            List of dictionaries containing:
            - market: Market name.
            - predicted_price: Predicted price per kg in LKR.
            - transport_cost: Transport cost in LKR.

    Returns:
        Recommended market, estimated proceeds, market comparison,
        income advantage and advisory disclaimer.

    Missing market data is not fabricated.
    """

    # Validate harvest quantity.
    quantity = _validate_number(
        quantity_kg,
        "Harvest quantity",
        allow_zero=False,
    )

    if not isinstance(market_options, list) or not market_options:
        raise ValueError("At least one market option is required.")

    normalized_options = []
    seen_markets = set()

    # Validate and normalize each market option.
    for index, option in enumerate(market_options):

        if not isinstance(option, dict):
            raise ValueError(
                f"Market option {index + 1} must be a dictionary."
            )

        raw_market = option.get("market")

        if not isinstance(raw_market, str):
            raise ValueError("A valid market name is required.")

        market = MARKET_ALIASES.get(raw_market.strip().casefold())

        if market is None:
            raise ValueError(
                f"Unsupported market '{raw_market}'. "
                f"Supported markets: {', '.join(SUPPORTED_MARKETS)}."
            )

        if market in seen_markets:
            raise ValueError(f"Duplicate market option: {market}.")

        seen_markets.add(market)

        price = _validate_number(
            option.get("predicted_price"),
            f"{market} predicted price",
        )

        transport = _validate_number(
            option.get("transport_cost"),
            f"{market} transport cost",
        )

        normalized_options.append({
            "market": market,
            "predicted_price": price,
            "transport_cost": transport,
        })

    # Use the existing project revenue calculation.
    result = compare_markets(quantity, normalized_options)

    ranked = result["comparison"]

    best = ranked[0]

    runner_up = ranked[1] if len(ranked) > 1 else None

    # Calculate income advantage over the second-best market.
    income_advantage = (
        round(best["net_lkr"] - runner_up["net_lkr"], 2)
        if runner_up is not None
        else None
    )

    # Add farmer-friendly market display names.
    comparison_display = [
        {
            **row,
            "market_display": MARKET_DISPLAY_NAMES[row["market"]],
        }
        for row in ranked
    ]

    # Return recommendation and comparison.
    return {
        "recommended_market": best["market"],

        "recommended_market_display": (
            MARKET_DISPLAY_NAMES[best["market"]]
        ),

        "predicted_price_lkr_per_kg": (
            best["predicted_price_lkr_per_kg"]
        ),

        "expected_gross_lkr": best["gross_lkr"],

        "expected_transport_lkr": best["transport_lkr"],

        "expected_net_lkr": best["net_lkr"],

        "second_best_market": (
            runner_up["market"] if runner_up is not None else None
        ),

        "second_best_market_display": (
            MARKET_DISPLAY_NAMES[runner_up["market"]]
            if runner_up is not None
            else None
        ),

        "income_advantage_lkr": income_advantage,

        "comparison": comparison_display,

        "markets_compared": [
            row["market_display"]
            for row in comparison_display
        ],

        "advisory": ADVISORY,
    }
