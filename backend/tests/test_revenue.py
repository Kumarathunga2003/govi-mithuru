import pytest

from app import revenue


def test_net_proceeds_formula():
    result = revenue.net_proceeds(500, 220, 5000)
    assert result == {"gross_lkr": 110000.0, "transport_lkr": 5000.0, "net_lkr": 105000.0}


def test_proposal_example_ranks_peliyagoda_first():
    """Worked example from the proposal (Section 3.3): 500 kg of tomatoes."""
    result = revenue.compare_markets(
        500,
        [
            {"market": "Dambulla", "predicted_price": 220, "transport_cost": 5000},
            {"market": "Peliyagoda", "predicted_price": 250, "transport_cost": 12000},
            {"market": "Nuwara Eliya", "predicted_price": 235, "transport_cost": 8000},
        ],
    )
    assert result["best_market"] == "Peliyagoda"
    nets = {row["market"]: row["net_lkr"] for row in result["comparison"]}
    assert nets == {"Dambulla": 105000.0, "Peliyagoda": 113000.0, "Nuwara Eliya": 109500.0}


@pytest.mark.parametrize("qty, price, transport", [(0, 100, 0), (-5, 100, 0), (10, -1, 0), (10, 100, -1)])
def test_invalid_inputs_are_rejected(qty, price, transport):
    with pytest.raises(ValueError):
        revenue.net_proceeds(qty, price, transport)


def test_empty_market_list_is_rejected():
    with pytest.raises(ValueError):
        revenue.compare_markets(100, [])
