# MarketPulse

MarketPulse compares two stocks, Microsoft (`MSFT`) and NVIDIA (`NVDA`), with the S&P 500 (`^GSPC`) over the last year. The results are shown in an interactive Dash dashboard.

This is the final project of the ESILV course on Linux, Git, GitHub and Python.

Project scope: [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)

## Features

Data
- Daily closing prices from Yahoo Finance (`yfinance`, `Close`, `auto_adjust=False`), over the last 365 days.
- The three series are aligned on their common dates. Missing dates are removed, never interpolated.
- If Yahoo Finance is not available, the app uses an offline sample and says so.

Analytics
- Daily returns, return over the period, cumulative returns.
- Base 100 curves.
- Performance of MSFT and NVDA relative to the S&P 500, in percentage points.
- Optional risk indicators: annualized volatility, Sharpe ratio (risk-free rate set to 0), maximum drawdown, correlation matrix.

Dashboard
- Data source message (live data or offline sample).
- Return over the period for the three series, and relative performance of the two stocks.
- Date range picker: all indicators and the chart update with the selected period.
- Base 100 chart with the three curves.
- Risk indicators and correlation matrix.

## Requirements

- Python 3.12
- Git
- Network access for live data (optional: without it, the offline sample is used)

## Installation (Linux or Codespaces)

```bash
git clone https://github.com/Laly94240/esilv-marketpulse-04-t-07.git
cd esilv-marketpulse-04-t-07
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows with Git Bash, activate the environment with `source .venv/Scripts/activate`.

## Run the dashboard

```bash
python run.py
```

Then open http://127.0.0.1:8050 in a browser. In Codespaces, open the forwarded port 8050. Stop the server with `Ctrl+C`.

The data is downloaded once, when the app starts. Restart it to refresh the data.

## Run the checks

```bash
ruff check .
ruff format --check .
pytest -q
```

The tests run offline. They never call Yahoo Finance: they use fixed DataFrames and `monkeypatch`.

## Data source and offline sample

- Live data: Yahoo Finance. `Close` is adjusted for splits, not for dividends, so all returns are price returns.
- Offline sample: `src/data/sample_prices.csv`, fixed daily prices of the three series from 1 December 2025 to 30 November 2026.
- `load_market_data` tries Yahoo Finance first. If the download fails, it loads the sample. The dashboard then shows "Source: offline sample data (fixed historical prices)". The sample is never presented as live data.

Example in Python:

```python
from src.data.data_loader import load_market_data

prices = load_market_data(["^GSPC", "MSFT", "NVDA"], "2025-12-01", "2026-12-01")
print(prices.attrs["source"])  # "live" or "sample"
```

## Project structure

```
src/data/data_loader.py         download_prices, clean_prices, load_market_data
src/data/sample_prices.csv      offline sample (not live data)
src/analytics/returns.py        daily returns
src/analytics/performance.py    period and cumulative returns
src/analytics/normalization.py  base 100
src/analytics/relative.py       performance relative to the benchmark
src/analytics/risk.py           volatility, Sharpe ratio, drawdown, correlation
src/app/dashboard.py            Dash application
src/app/assets/style.css        dashboard style
run.py                          launch script
scripts/next_version.sh         next version number (SemVer)
tests/                          pytest tests, offline
.github/workflows/ci.yml        CI: ruff and pytest
.github/workflows/release.yml   automatic tag and release
docs/PROJECT_SCOPE.md           project scope
```

## CI and versioning

- CI (`ci.yml`) runs on each pull request and each push to `main`, on Ubuntu with Python 3.12. Job `quality`: `ruff check .` and `ruff format --check .`. Job `tests`: `pytest -q`. No secret and no network access are needed.
- Release (`release.yml`) runs after a green CI on `main`. `scripts/next_version.sh` reads the commit messages since the last tag (Conventional Commits): `feat` gives a new minor version, `fix` a new patch version, `feat!` a new major version, other types no new version. The workflow then creates an annotated tag and a GitHub release.
- The version of the submission is the last tag on `main` (see the Releases page).

## Team workflow

Each change follows the same path: Issue, then branch `feature/issue-N-...` from an up-to-date `main`, then pull request with `Closes #N`, then review by another member, then green CI, then merge commit.

| Member | GitHub | Role |
|---|---|---|
| Maxime Perrault | @Maximus-collab7 | Data and infrastructure |
| Charlotte Parienti | @charlotte9218 | Analytics and CI |
| Laly Teysseire | @Laly94240 | Dashboard and documentation |

Instructor: Farel WAMBA TOUATSA.

## Known limits

- Dividends are not included, so the total return of MSFT and NVDA is slightly understated.
- Yahoo Finance is not an official API. It can be slow, limit requests or stop working. The app then switches to the offline sample.
- The sample covers a fixed period. In sample mode, the dashboard only keeps the sample dates that fall in the last 365 days. From the end of November 2027, no sample date is left and the dashboard shows an error message.
- Package versions are not pinned in `requirements.txt`. A future version of a package could change the results or break the app.
