"""
Automated tests for portfolio rebalancing share calculations.

Run from project root (recommended):
  python -m pytest tests/ -v

Or from this folder:
  python test_rebalancer.py
"""

import sys
from pathlib import Path

# Allow "from rebalancer import ..." when run from tests/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from rebalancer import (
    Holding,
    RebalanceError,
    calculate_trade,
    decide_action,
    holdings_from_rows,
    rebalance_portfolio,
    sample_abc_account,
)


TOTAL_ASSETS = 100_000.0
DOLLAR_GAP = 10_000.0


def abc_holdings():
    return holdings_from_rows(sample_abc_account())


class TestAccountABC:
    @pytest.fixture
    def trades(self):
        return rebalance_portfolio(abc_holdings(), TOTAL_ASSETS)

    def test_ibm_buy_at_runtime(self, trades):
        ibm = next(t for t in trades if t.security == "IBM")
        assert ibm.action == "BUY"
        assert ibm.variance == pytest.approx(-10)
        assert ibm.shares == pytest.approx(DOLLAR_GAP / 150)
        assert ibm.shares_to_trade == pytest.approx(DOLLAR_GAP / 150)

    def test_orcl_sell_at_runtime(self, trades):
        orcl = next(t for t in trades if t.security == "ORCL")
        assert orcl.action == "SELL"
        assert orcl.variance == pytest.approx(10)
        assert orcl.shares == pytest.approx(-DOLLAR_GAP / 220)
        assert orcl.shares_to_trade == pytest.approx(DOLLAR_GAP / 220)

    @pytest.mark.parametrize("symbol", ["MSFT", "AAPL", "HD"])
    def test_zero_variance_hold(self, trades, symbol):
        row = next(t for t in trades if t.security == symbol)
        assert row.action == "HOLD"
        assert row.shares == 0

    def test_dollar_neutrality(self, trades):
        assert sum(t.dollar_delta for t in trades) == pytest.approx(0)

    def test_post_trade_values(self, trades):
        for h in abc_holdings():
            current_value = h.current_pct / 100 * TOTAL_ASSETS
            trade = next(t for t in trades if t.security == h.security)
            assert current_value + trade.dollar_delta == pytest.approx(20_000)


class TestGenericSecurities:

    def test_random_tickers_buy_and_sell(self):
        rows = [
            {"security": "AAA", "target_pct": 50, "current_pct": 30, "unit_price": 10},
            {"security": "BBB", "target_pct": 50, "current_pct": 70, "unit_price": 20},
        ]
        trades = rebalance_portfolio(holdings_from_rows(rows), 100_000)

        aaa = next(t for t in trades if t.security == "AAA")
        bbb = next(t for t in trades if t.security == "BBB")

        assert aaa.action == "BUY"
        assert bbb.action == "SELL"
        assert aaa.shares > 0
        assert bbb.shares < 0


class TestDecideAction:
    def test_negative_variance_is_buy(self):
        assert decide_action(variance=-5, shares=10) == "BUY"

    def test_positive_variance_is_sell(self):
        assert decide_action(variance=5, shares=-10) == "SELL"

    def test_zero_is_hold(self):
        assert decide_action(variance=0, shares=0) == "HOLD"


class TestValidation:
    def test_percentages_must_sum_to_100(self):
        bad = [Holding("X", 20, 10, 1), Holding("Y", 20, 10, 1)]
        with pytest.raises(RebalanceError, match="sum to 100"):
            rebalance_portfolio(bad, TOTAL_ASSETS)

    def test_zero_unit_price(self):
        with pytest.raises(RebalanceError, match="unit_price"):
            calculate_trade(Holding("X", 20, 10, 0), TOTAL_ASSETS)

    def test_zero_total_assets(self):
        with pytest.raises(RebalanceError, match="total_assets"):
            rebalance_portfolio(abc_holdings(), 0)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
