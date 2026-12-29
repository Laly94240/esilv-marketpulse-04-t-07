# MarketPulse: project scope

Version 1.1, 29 December 2026 (section 9 updated: automatic release).
Validation of the tickers by the instructor: pending.

## 1. Team and repository

- Repository: https://github.com/Laly94240/esilv-marketpulse-04-t-07
- Group 04, team 07
- Repository owner: @Laly94240
- Instructor: Farel WAMBA TOUATSA (@FarelWT)

| Member | GitHub | Role | Reviews the PRs of |
|---|---|---|---|
| Maxime Perrault | @Maximus-collab7 | Data and infrastructure | Analytics |
| Charlotte Parienti | @charlotte9218 | Analytics and CI | Dashboard |
| Laly Teysseire | @Laly94240 | Dashboard and documentation | Data |

The developer and the reviewer of a pull request are always two different people.

## 2. Financial question

Did Microsoft and NVIDIA, two large US technology companies driven by AI demand, beat the S&P 500 over the last year? Did this extra return come with extra risk?

Target users: students and non-specialist investors who want a quick visual comparison, and the course instructors.

## 3. Index and instruments

| Role | Name | Yahoo ticker | Market | Currency | Link to the index |
|---|---|---|---|---|---|
| Benchmark | S&P 500 | `^GSPC` | Index computed by S&P Dow Jones Indices | USD | Reference |
| Instrument A | Microsoft | `MSFT` | Nasdaq | USD | Constituent of the S&P 500 |
| Instrument B | NVIDIA | `NVDA` | Nasdaq | USD | Constituent of the S&P 500 |

Why these choices:
- MSFT and NVDA are two of the largest companies of the S&P 500, so comparing them to the index makes sense.
- The three series are in USD and follow the same US trading calendar. No currency conversion is needed and dates align well.
- AAPL, used in the TDs, is excluded as required.

Source: Yahoo Finance, through the `yfinance` library. Availability checked over one year: 251 daily prices for each ticker, no gap.

## 4. Data

- Period: one year. The dashboard uses the last 365 days. The offline sample covers 1 December 2025 to 1 December 2026.
- Frequency: daily, trading days only.
- Price field: `Close` with `auto_adjust=False`. Yahoo adjusts this field for splits but not for dividends. All results are price returns, dividends excluded.
- Cleaning (`clean_prices`):
  - dates sorted, timezone removed;
  - duplicated dates: the last value is kept;
  - a date where one series is missing is removed, with no interpolation;
  - prices must be strictly positive.
- Non-trading days: weekends and US holidays are absent from the three series. Only the dates common to the three series are kept.
- Unavailable data: if Yahoo Finance fails, `load_market_data` uses the offline sample `src/data/sample_prices.csv`. `prices.attrs["source"]` is `"live"` or `"sample"`, and the dashboard says when sample data is shown. The sample is never presented as live data.
- Tests never call Yahoo Finance. They use fixed DataFrames and `monkeypatch`.

## 5. KPIs and charts

Required indicators:
- daily returns (`calculate_daily_returns`);
- return over the period for each series (`calculate_period_return`);
- cumulative returns (`calculate_cumulative_returns`);
- base 100 curves (`calculate_base_100`);
- relative performance of MSFT and NVDA against the S&P 500, in percentage points (`calculate_relative_performance`).

Optional indicators: annualized volatility (252 days), Sharpe ratio (risk-free rate set to 0), maximum drawdown, correlation of daily returns.

Units: prices in USD, returns in %, relative performance in percentage points. The base 100 curves start at 100 on the first selected date.

Dash page:

```
+--------------------------------------------------------+
| MarketPulse                                            |
| Data source: Yahoo Finance (live) or sample (offline)  |
+------------------+------------------+------------------+
| S&P 500  +x.x %  | NVIDIA  +x.x %   | Microsoft +x.x % |
+------------------+------------------+------------------+
| Select a period: [start date] -> [end date]            |
+--------------------------------------------------------+
| Base 100 chart with the three curves                   |
+--------------------------------------------------------+
```

Minimum interaction: a date range picker. The KPIs and the chart update with the selected period. An explicit message is shown when data is incomplete or unavailable.

## 6. Architecture

```
src/data/data_loader.py      download, clean and load the prices (offline fallback)
src/data/sample_prices.csv   offline sample, not live data
src/analytics/               returns, performance, base 100, relative performance, risk
src/app/dashboard.py         Dash application
run.py                       launch script
tests/                       pytest tests, no network
.github/workflows/ci.yml     ruff and pytest on each pull request
```

## 7. Backlog

Issues: https://github.com/Laly94240/esilv-marketpulse-04-t-07/issues

Each issue has an objective, acceptance criteria, a developer, a reviewer and a verifiable result. Workflow: Issue, then branch `feature/issue-N-...`, then pull request with `Closes #N`, then review, then merge commit.

| Issue | Topic | Developer | Reviewer |
|---|---|---|---|
| #3 | Download prices from Yahoo Finance | Maxime | Charlotte |
| #5 | Initial dashboard | Laly | Charlotte |
| #7 | Clean and align the three series | Maxime | Laly |
| #8 | Daily returns | Charlotte | Maxime |
| #11 | Load data with offline fallback | Maxime | Laly |
| #12 | Period and cumulative returns | Charlotte | Maxime |
| #15 | Base 100 | Charlotte | Maxime |
| #17 | Relative performance against the benchmark | Charlotte | Maxime |
| #19 | Risk metrics (optional) | Charlotte | Maxime |
| #21 | CI with GitHub Actions | Charlotte | Maxime |

Final items: dashboard connected to `load_market_data` and to the analytics functions (Laly), final README (#28, Maxime).

## 8. Run and test

```bash
git clone https://github.com/Laly94240/esilv-marketpulse-04-t-07.git
cd esilv-marketpulse-04-t-07
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ruff check . && ruff format --check .
pytest -q
python run.py
```

Then open http://127.0.0.1:8050 in a browser.

## 9. Versioning

Semantic versioning with Conventional Commits. After each merge on `main` with a green CI, the Release workflow (`.github/workflows/release.yml`) runs `scripts/next_version.sh` and creates an annotated tag and a GitHub release. `feat` gives a new minor version, `fix` a new patch version, other commit types no new version. The version of the submission is the last tag on `main`.

## 10. Risks, dependencies and exclusions

Risks:
- Yahoo Finance is not an official API. It can limit requests, change or stop. Mitigation: offline sample, clearly labelled.
- A new version of `yfinance` can change the data format. Mitigation: tests on the expected format, and package versions pinned before the submission.
- Dividends are not included, so the total return of MSFT and NVDA is slightly understated. Accepted for this project.

External dependencies: Yahoo Finance (network access), Python 3.12, the packages of `requirements.txt`. No credentials are needed.

Excluded: Bloomberg data, intraday or real-time data, currency conversion, deployment or Docker, investment advice.
