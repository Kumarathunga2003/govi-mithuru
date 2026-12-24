import pytest
from app.market_insights import recommend_selling_market

def option(market, price, transport):
    return {"market": market, "predicted_price": price, "transport_cost": transport}

def test_best_market_and_net_proceeds():
    result = recommend_selling_market(100, [
        option("Dambulla", 120, 500),
        option("Peliyagoda/Manning", 140, 1000),
        option("Nuwara Eliya", 130, 700),
    ])
    assert result["recommended_market"] == "Peliyagoda"
    assert result["recommended_market_display"] == "Peliyagoda/Manning"
    assert result["expected_net_lkr"] == 13000
    assert result["income_advantage_lkr"] == 700

def test_tie_is_deterministic():
    result = recommend_selling_market(10, [option("Dambulla", 100, 0), option("Manning", 100, 0)])
    assert result["expected_net_lkr"] == 1000
    assert result["income_advantage_lkr"] == 0

def test_missing_market_is_not_fabricated():
    result = recommend_selling_market(10, [option("Dambulla", 100, 0)])
    assert result["markets_compared"] == ["Dambulla"]
    assert result["second_best_market"] is None
    assert result["income_advantage_lkr"] is None

@pytest.mark.parametrize("qty,opts", [
    (0, [option("Dambulla", 1, 0)]),
    (10, []),
    (10, [option("Galle", 1, 0)]),
    (10, [option("Dambulla", float("nan"), 0)]),
    (10, [option("Dambulla", 1, -1)]),
])
def test_invalid_market_inputs(qty, opts):
    with pytest.raises(ValueError):
        recommend_selling_market(qty, opts)
