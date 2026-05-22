# CRD Portfolio Rebalancing – Technical Assessment

**Candidate:** Sarthak Shinde  
**Organization:** Charles River Development (CRD) / Alpha Platform Engineering  

## Problem summary

Account **ABC** has **$100,000** total assets (100% vested). Five securities must each hold **20%** target weight. Current weights differ for **IBM** and **ORCL**; the application must output **shares to buy/sell** per security to reach **zero target variance**.

## Assumptions

1. **Target variance** = `current% − target%` (percentage points, not dollars).
  - **Negative** variance → underweight → **buy** shares.
  - **Positive** variance → overweight → **sell** shares (output shown as negative shares or explicit “sell” count).
2. **Total assets** = $100,000 and is **fixed** for this rebalance (no market movement during calculation).
3. **Target and current percentages** sum to **100%** for the account.
4. **Dollar gap** to close for one security:
  `dollar_delta = (target% − current%) / 100 × total_assets`
5. **Shares to trade**:
  `shares = dollar_delta / unit_price`  
   Positive = buy, negative = sell.
6. **Fractional shares** are allowed in calculation; UI may round — tests cover both exact decimal and optional integer rounding policy.
7. **Vesting** is 100%; no lock on selling ORCL.
8. **No fees, taxes, lot constraints, or minimum trade size** unless stated in extended tests.
9. Securities with **zero variance** produce **0** shares to trade.

## Expected output (given problem data)


| Security | target% | current% | variance | unit price | Dollar delta | Shares (exact)    |
| -------- | ------- | -------- | -------- | ---------- | ------------ | ----------------- |
| IBM      | 20      | 10       | -10      | 150        | +$10,000     | **+66.666…** buy  |
| MSFT     | 20      | 20       | 0        | 90         | $0           | **0**             |
| ORCL     | 20      | 30       | +10      | 220        | -$10,000     | **-45.454…** sell |
| AAPL     | 20      | 20       | 0        | 450        | $0           | **0**             |
| HD       | 20      | 20       | 0        | 70         | $0           | **0**             |


**Check:** Buy $10,000 of IBM and sell $10,000 of ORCL → portfolio shifts 10% from ORCL to IBM; all names at 20% / $20,000 each.

## Repository layout

```
crd-rebalancing-assessment/
├── README.md                 # This file + manual test cases
├── requirements.txt
├── rebalancer.py             # Application logic under test
└── tests/
    └── test_rebalancer.py    # Automated tests
```

## Setup (IntelliJ / PyCharm — fix red underline on `pytest`)

The red line means **pytest is not installed** for the Python interpreter IntelliJ is using.

**In the project folder, in Terminal:**

```bash
cd crd-rebalancing-assessment
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**In IntelliJ:**

1. **File → Project Structure → Project** → set **SDK** to `.venv\Scripts\python.exe` (or **Settings → Python Interpreter** → add `.venv`).
2. Right-click the `tests` folder → **Mark Directory as → Test Sources Root** (optional).
3. Wait for indexing; the `import pytest` warning should disappear.

If it persists: **File → Invalidate Caches → Invalidate and Restart**.

## How to run

```bash
cd crd-rebalancing-assessment
.venv\Scripts\activate
pip install -r requirements.txt
python rebalancer.py    # prints BUY/SELL/HOLD table at runtime
pytest tests/ -v        # runs automated tests
```

### Output: `python rebalancer.py`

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

### Output: `pytest tests/ -v`

```
============================= test session starts ==============================
platform win32 -- Python 3.x.x, pytest-8.x.x
cachedir: .pytest_cache
rootdir: crd-rebalancing-assessment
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

============================== 14 passed in 0.05s ==============================
```

*(Python version and timing may differ slightly on your machine.)*

## Manual test cases

See section **Manual test cases** below (also suitable for interview discussion).

---

## Manual test cases

### A. Calculation / output correctness (core scenario)


| ID    | Title                          | Steps / input                                                    | Expected result                                                                  |
| ----- | ------------------------------ | ---------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| TC-01 | Happy path – given ABC account | Total $100K; IBM 10%/20%/$150; ORCL 30%/20%/$220; others 20%/20% | IBM **+66.67** shares (buy); ORCL **-45.45** shares (sell); MSFT, AAPL, HD **0** |
| TC-02 | Post-rebalance weights         | After executing TC-01 trades                                     | Each security **20%** of $100K = **$20,000** market value                        |
| TC-03 | Zero variance rows             | MSFT, AAPL, HD                                                   | **0** shares; no buy/sell                                                        |
| TC-04 | Dollar neutrality              | Sum of dollar buys and sells                                     | Net **$0** (buy $10K IBM, sell $10K ORCL)                                        |


### B. Business rules & formula


| ID    | Title                    | Input variation                 | Expected result                             |
| ----- | ------------------------ | ------------------------------- | ------------------------------------------- |
| TC-05 | Negative variance = buy  | IBM variance -10                | Positive share count                        |
| TC-06 | Positive variance = sell | ORCL variance +10               | Negative share count (or sell quantity)     |
| TC-07 | Target = current         | Any security with 0 variance    | 0 shares                                    |
| TC-08 | Different unit prices    | Same 10% gap, price $1 vs $1000 | More shares when price low, fewer when high |


### C. Data validation / negative tests


| ID    | Title                         | Input              | Expected result                       |
| ----- | ----------------------------- | ------------------ | ------------------------------------- |
| TC-09 | Percentages do not sum to 100 | current% sum = 95% | Error or validation message; no trade |
| TC-10 | Zero unit price               | price = 0          | Error; divide-by-zero prevented       |
| TC-11 | Negative unit price           | price < 0          | Error                                 |
| TC-12 | Zero total assets             | total = 0          | All shares 0 or error                 |
| TC-13 | Negative total assets         | total < 0          | Error                                 |
| TC-14 | Missing security row          | 4 of 5 securities  | Error or incomplete output flagged    |
| TC-15 | Null target/current %         | Empty field        | Validation error                      |


### D. Rounding & precision


| ID    | Title                            | Input                   | Expected result                                                        |
| ----- | -------------------------------- | ----------------------- | ---------------------------------------------------------------------- |
| TC-16 | Fractional shares displayed      | IBM @ $150              | 66.666… or policy-rounded value; document rounding                     |
| TC-17 | Rounded shares – portfolio drift | Round IBM up, ORCL down | Post-trade total may drift slightly from exact 20%; document tolerance |


### E. UI / integration (if application has a screen)


| ID    | Title                     | Expected result                                                                       |
| ----- | ------------------------- | ------------------------------------------------------------------------------------- |
| TC-18 | Table columns             | All columns present: Security, target%, current%, variance, unit price, output shares |
| TC-19 | Total asset display       | Shows $100,000                                                                        |
| TC-20 | Export / submit rebalance | Output matches recalculated manual values                                             |


### F. Non-functional (light)


| ID    | Title       | Expected result                             |
| ----- | ----------- | ------------------------------------------- |
| TC-21 | Performance | 1000 securities completes within agreed SLA |
| TC-22 | Audit       | Output logged with inputs and timestamp     |


---

## Automated tests

Implemented in `tests/test_rebalancer.py` using **pytest**. They validate share counts for the provided dataset and additional edge cases.



