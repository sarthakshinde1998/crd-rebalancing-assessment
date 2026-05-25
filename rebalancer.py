from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Literal

# Small number used to treat "almost zero" as zero
EPSILON = 0.0001

Action = Literal["BUY", "SELL", "HOLD"]


class RebalanceError(ValueError):
    """Raised when input data is invalid."""


@dataclass(frozen=True)
class Holding:
    security: str
    target_pct: float
    current_pct: float
    unit_price: float

    @property
    def variance(self) -> float:
        """current% - target%. Negative = underweight, positive = overweight."""
        return self.current_pct - self.target_pct


@dataclass(frozen=True)
class TradeInstruction:
    """Result for one security after calculation."""

    security: str
    variance: float
    dollar_delta: float
    shares: float
    action: Action
    shares_to_trade: float  # always >= 0 (amount to buy or sell)

    @property
    def is_buy(self) -> bool:
        return self.action == "BUY"

    @property
    def is_sell(self) -> bool:
        return self.action == "SELL"


def decide_action(variance: float, shares: float) -> Action:
    """
    Decide BUY / SELL / HOLD from calculated numbers (not from security name).

    Rules (from CRD problem):
      variance < 0  -> underweight -> BUY
      variance > 0  -> overweight -> SELL
      variance == 0 -> HOLD
    """
    if abs(shares) < EPSILON:
        return "HOLD"
    if variance < 0:
        return "BUY"
    if variance > 0:
        return "SELL"
    return "HOLD"


def validate_holdings(holdings: List[Holding], total_assets: float) -> None:
    if total_assets <= 0:
        raise RebalanceError("total_assets must be positive")

    if not holdings:
        raise RebalanceError("holdings cannot be empty")

    target_sum = sum(h.target_pct for h in holdings)
    current_sum = sum(h.current_pct for h in holdings)

    if abs(target_sum - 100.0) > 0.001:
        raise RebalanceError(f"target percentages must sum to 100, got {target_sum}")

    if abs(current_sum - 100.0) > 0.001:
        raise RebalanceError(f"current percentages must sum to 100, got {current_sum}")

    for h in holdings:
        if h.unit_price <= 0:
            raise RebalanceError(
                f"unit_price must be positive for {h.security}, got {h.unit_price}"
            )


def calculate_trade(holding: Holding, total_assets: float) -> TradeInstruction:
    """
      dollar_delta = (target% - current%) / 100 * total_assets
      shares       = dollar_delta / unit_price   (positive = buy, negative = sell)
    """
    if total_assets <= 0:
        raise RebalanceError("total_assets must be positive")

    if holding.unit_price <= 0:
        raise RebalanceError(
            f"unit_price must be positive for {holding.security}, got {holding.unit_price}"
        )

    dollar_delta = (holding.target_pct - holding.current_pct) / 100.0 * total_assets
    signed_shares = dollar_delta / holding.unit_price
    variance = holding.variance
    action = decide_action(variance, signed_shares)

    # For reporting: always show a positive "how many shares" number
    shares_to_trade = abs(signed_shares)

    return TradeInstruction(
        security=holding.security,
        variance=variance,
        dollar_delta=dollar_delta,
        shares=signed_shares,
        action=action,
        shares_to_trade=shares_to_trade,
    )


def rebalance_portfolio(holdings: List[Holding], total_assets: float) -> List[TradeInstruction]:
    validate_holdings(holdings, total_assets)
    return [calculate_trade(h, total_assets) for h in holdings]


def holdings_from_rows(rows: List[dict[str, Any]]) -> List[Holding]:
    """
    Build holdings from runtime data (any securities).

    Example row:
      {"security": "TSLA", "target_pct": 25, "current_pct": 15, "unit_price": 200}
    """
    result = []
    for row in rows:
        result.append(
            Holding(
                security=str(row["security"]),
                target_pct=float(row["target_pct"]),
                current_pct=float(row["current_pct"]),
                unit_price=float(row["unit_price"]),
            )
        )
    return result


def print_report(holdings: List[Holding], total_assets: float) -> List[TradeInstruction]:
    """Run calculation and print a readable table."""
    trades = rebalance_portfolio(holdings, total_assets)

    print(f"\nTotal assets: ${total_assets:,.2f}\n")
    print(f"{'Security':<10} {'Var%':>6} {'Action':<6} {'Shares':>12} {'$ Delta':>12}")
    print("-" * 50)

    for t in trades:
        print(
            f"{t.security:<10} {t.variance:>6.1f} {t.action:<6} "
            f"{t.shares_to_trade:>12.2f} {t.dollar_delta:>12.2f}"
        )

    print("-" * 50)
    return trades


def sample_abc_account() -> List[dict[str, Any]]:
    """Example data from the assessment — you can replace with your own rows."""
    return [
        {"security": "IBM", "target_pct": 20, "current_pct": 10, "unit_price": 150},
        {"security": "MSFT", "target_pct": 20, "current_pct": 20, "unit_price": 90},
        {"security": "ORCL", "target_pct": 20, "current_pct": 30, "unit_price": 220},
        {"security": "AAPL", "target_pct": 20, "current_pct": 20, "unit_price": 450},
        {"security": "HD", "target_pct": 20, "current_pct": 20, "unit_price": 70},
    ]


# ---------------------------------------------------------------------------
# Run directly:  python rebalancer.py
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    TOTAL = 100_000.0

    # Step 1: load ANY securities (here we use the ABC example)
    rows = sample_abc_account()

    # Step 2: convert rows into Holding objects
    holdings = holdings_from_rows(rows)

    # Step 3: calculate at runtime and print BUY/SELL/HOLD for each line
    print_report(holdings, TOTAL)
