"""Net selling-revenue calculation and market comparison.

Expected net revenue (LKR) = quantity (kg) x predicted price (LKR/kg) - transport cost (LKR)
"""

from __future__ import annotations


def net_proceeds(quantity_kg: float, predicted_price: float, transport_cost: float) -> dict:
    if quantity_kg <= 0:
        raise ValueError("quantity_kg must be greater than zero")
    if predicted_price < 0:
        raise ValueError("predicted_price must not be negative")
    if transport_cost < 0:
        raise ValueError("transport_cost must not be negative")
    gross = quantity_kg * predicted_price
    return {
        "gross_lkr": round(gross, 2),
        "transport_lkr": round(transport_cost, 2),
        "net_lkr": round(gross - transport_cost, 2),
    }


def compare_markets(quantity_kg: float, options: list[dict]) -> dict:
    """Rank markets by estimated net proceeds.

    Each option: {"market": str, "predicted_price": float, "transport_cost": float}.
    Results are estimates: they assume all produce sells at the predicted price.
    """
    if not options:
        raise ValueError("At least one market is required")
    rows = []
    for option in options:
        proceeds = net_proceeds(quantity_kg, option["predicted_price"], option["transport_cost"])
        rows.append(
            {
                "market": option["market"],
                "predicted_price_lkr_per_kg": round(option["predicted_price"], 2),
                **proceeds,
            }
        )
    rows.sort(key=lambda r: r["net_lkr"], reverse=True)
    return {"best_market": rows[0]["market"], "comparison": rows}
