# CRD Portfolio Rebalancing Assessment

Sarthak Shinde

## What this is

Account ABC has $100,000. Each stock should be 20% of the portfolio. Right now IBM is too low and ORCL is too high. The app should work out how many shares to buy or sell to fix that.

The code works for any tickers, not just the five in the example.

## How the math works

```
variance = current% - target%
dollar_delta = (target% - current%) / 100 * total_assets
shares = dollar_delta / unit_price
```

- variance below zero: buy
- variance above zero: sell
- variance zero: no trade

## Assumptions

- Total assets stay at $100,000 for the calculation
- Target % and current % each add up to 100%
- Fractional shares are ok
- No fees or tax
- Fully vested, so everything can be traded

## Expected result (ABC account)

| Stock | Action | Shares |
|-------|--------|--------|
| IBM | Buy | 66.67 |
| MSFT | Hold | 0 |
| ORCL | Sell | 45.45 |
| AAPL | Hold | 0 |
| HD | Hold | 0 |

IBM needs $10,000 more. ORCL needs $10,000 less. The rest are already at 20%.

## Files

- `rebalancer.py` - logic and a small demo when you run it
- `tests/test_rebalancer.py` - automated checks
- `requirements.txt` - pytest

## Run it

```bash
cd crd-rebalancing-assessment
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python rebalancer.py
pytest tests/ -v
```

### `python rebalancer.py`

```
Total assets: $100,000.00

Security   Var%   Action       Shares      $ Delta
--------------------------------------------------
IBM        -10.0  BUY           66.67    10000.00
MSFT         0.0  HOLD           0.00        0.00
ORCL        10.0  SELL          45.45   -10000.00
AAPL         0.0  HOLD           0.00        0.00
HD           0.0  HOLD           0.00        0.00
--------------------------------------------------
```

### `pytest tests/ -v`

All 14 tests should pass:

```
============================= test session starts ==============================
collected 14 items

tests/test_rebalancer.py::TestAccountABC::test_ibm_buy_at_runtime PASSED
tests/test_rebalancer.py::TestAccountABC::test_orcl_sell_at_runtime PASSED
tests/test_rebalancer.py::TestAccountABC::test_zero_variance_hold[MSFT] PASSED
tests/test_rebalancer.py::TestAccountABC::test_zero_variance_hold[AAPL] PASSED
tests/test_rebalancer.py::TestAccountABC::test_zero_variance_hold[HD] PASSED
tests/test_rebalancer.py::TestAccountABC::test_dollar_neutrality PASSED
tests/test_rebalancer.py::TestAccountABC::test_post_trade_values PASSED
tests/test_rebalancer.py::TestGenericSecurities::test_random_tickers_buy_and_sell PASSED
tests/test_rebalancer.py::TestDecideAction::test_negative_variance_is_buy PASSED
tests/test_rebalancer.py::TestDecideAction::test_positive_variance_is_sell PASSED
tests/test_rebalancer.py::TestDecideAction::test_zero_is_hold PASSED
tests/test_rebalancer.py::TestValidation::test_percentages_must_sum_to_100 PASSED
tests/test_rebalancer.py::TestValidation::test_zero_unit_price PASSED
tests/test_rebalancer.py::TestValidation::test_zero_total_assets PASSED

============================== 14 passed ==============================
```

## Manual test cases

**Main scenario**

1. Run ABC data with $100K. IBM buys ~66.67 shares, ORCL sells ~45.45, others 0.
2. After trades, each line should be worth $20,000 (20%).
3. Total dollars bought equals total dollars sold.

**Rules**

4. Negative variance always means buy.
5. Positive variance always means sell.
6. Same % gap but cheaper stock = more shares.

**Bad input**

7. Percentages not adding to 100: show error, no trades.
8. Price is 0 or negative: show error.
9. Total assets 0 or negative: show error.

**UI (if there is a screen)**

10. Table shows security, %, variance, price, and output.
11. Total assets shows $100,000.
12. Output matches the calculator.

**Nice to have**

13. Fractional shares shown clearly.
14. Large list of securities still finishes in reasonable time.

## Automated tests

See `tests/test_rebalancer.py`. They check the ABC numbers, buy/sell logic for random tickers, and a few validation cases.
