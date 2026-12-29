from datetime import date, timedelta
from pathlib import Path

import dash
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, dcc, html

from src.analytics.normalization import calculate_base_100
from src.analytics.performance import calculate_period_return
from src.analytics.relative import calculate_relative_performance
from src.analytics.risk import (
    calculate_annualized_volatility,
    calculate_correlation,
    calculate_max_drawdown,
    calculate_sharpe_ratio,
)
from src.data.data_loader import load_market_data

assets_path = Path(__file__).parent / "assets"

app = dash.Dash(__name__, assets_folder=str(assets_path))

# Market data
tickers = ["^GSPC", "NVDA", "MSFT"]

benchmark_name = "S&P 500"
instrument_1_name = "Nvidia"
instrument_2_name = "Microsoft"

asset_names = {
    "^GSPC": benchmark_name,
    "NVDA": instrument_1_name,
    "MSFT": instrument_2_name,
}

end_date = date.today() + timedelta(days=1)
start_date = end_date - timedelta(days=365)

prices = pd.DataFrame()
data_source = None
error_message = None

try:
    prices = load_market_data(
        tickers, start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")
    )

    data_source = prices.attrs.get("source", "unknown")

    prices = prices.loc[start_date.strftime("%Y-%m-%d") : end_date.strftime("%Y-%m-%d")]

    if prices.empty:
        raise ValueError("No market data available for the selected period.")

except Exception as error:
    error_message = str(error)


def format_performance(value):
    return f"{value * 100:.2f}%"


def format_relative_performance(value):
    return f"{value * 100:+.2f} pp"


def format_metric(value, suffix=""):
    if pd.isna(value):
        return "N/A"

    return f"{value:.2f}{suffix}"


def create_figure(selected_prices):

    base100 = calculate_base_100(selected_prices)

    fig = go.Figure()

    for ticker in tickers:
        fig.add_trace(
            go.Scatter(x=base100.index, y=base100[ticker], mode="lines", name=asset_names[ticker])
        )

    fig.update_layout(
        title="Performance comparison (Base 100)",
        xaxis_title="Date",
        yaxis_title="Performance",
        template="plotly_white",
    )

    return fig


def calculate_kpis(selected_prices):

    period_returns = calculate_period_return(selected_prices)

    relative_returns = calculate_relative_performance(selected_prices, benchmark="^GSPC")

    return (
        format_performance(period_returns["^GSPC"]),
        format_performance(period_returns["NVDA"]),
        format_performance(period_returns["MSFT"]),
        format_relative_performance(relative_returns["NVDA"]),
        format_relative_performance(relative_returns["MSFT"]),
    )


def calculate_risk_metrics(selected_prices):

    volatility = calculate_annualized_volatility(selected_prices)
    sharpe = calculate_sharpe_ratio(selected_prices)
    drawdown = calculate_max_drawdown(selected_prices)
    correlation = calculate_correlation(selected_prices)

    risk_values = {}

    for ticker in tickers:
        risk_values[ticker] = {
            "volatility": format_metric(volatility[ticker] * 100, "%"),
            "sharpe": format_metric(sharpe[ticker]),
            "drawdown": format_metric(drawdown[ticker] * 100, "%"),
        }

    correlation_table = html.Table(
        [
            html.Thead(
                html.Tr([html.Th("Asset"), *[html.Th(asset_names[ticker]) for ticker in tickers]])
            ),
            html.Tbody(
                [
                    html.Tr(
                        [
                            html.Td(asset_names[ticker]),
                            *[
                                html.Td(format_metric(correlation.loc[ticker, other]))
                                for other in tickers
                            ],
                        ]
                    )
                    for ticker in tickers
                ]
            ),
        ],
        className="correlation-table",
    )

    return risk_values, correlation_table


if not prices.empty:
    available_dates = prices.index.strftime("%Y-%m-%d").tolist()

    initial_fig = create_figure(prices)
    initial_values = calculate_kpis(prices)
    initial_risk, initial_correlation = calculate_risk_metrics(prices)

else:
    available_dates = []
    initial_fig = go.Figure()
    initial_values = ["N/A"] * 5

    initial_risk = {
        ticker: {"volatility": "N/A", "sharpe": "N/A", "drawdown": "N/A"} for ticker in tickers
    }

    initial_correlation = html.P("Correlation data unavailable.")


if data_source == "live":
    source_message = "Source: Yahoo Finance (live data)"
elif data_source == "sample":
    source_message = "Source: offline sample data (fixed historical prices)"
else:
    source_message = "Market data unavailable"


app.layout = html.Div(
    [
        html.H1("MarketPulse"),
        html.P("Financial Market Dashboard"),
        html.P(
            error_message if error_message else source_message,
            className="demo-notice" if error_message or data_source == "sample" else None,
        ),
        html.Div(
            [
                html.Div(
                    [html.H3(benchmark_name), html.H2(initial_values[0], id="benchmark-kpi")],
                    className="kpi-card",
                ),
                html.Div(
                    [html.H3(instrument_1_name), html.H2(initial_values[1], id="instrument-1-kpi")],
                    className="kpi-card",
                ),
                html.Div(
                    [html.H3(instrument_2_name), html.H2(initial_values[2], id="instrument-2-kpi")],
                    className="kpi-card",
                ),
            ],
            className="kpi-container",
        ),
        html.H3("Performance relative to the S&P 500"),
        html.Div(
            [
                html.Div(
                    [html.H3("Nvidia"), html.H2(initial_values[3], id="nvda-relative-kpi")],
                    className="kpi-card",
                ),
                html.Div(
                    [html.H3("Microsoft"), html.H2(initial_values[4], id="msft-relative-kpi")],
                    className="kpi-card",
                ),
            ],
            className="kpi-container",
        ),
        html.H3("Select a period"),
        dcc.DatePickerRange(
            id="date-range",
            start_date=available_dates[0] if available_dates else None,
            end_date=available_dates[-1] if available_dates else None,
            min_date_allowed=available_dates[0] if available_dates else None,
            max_date_allowed=available_dates[-1] if available_dates else None,
            display_format="DD/MM/YYYY",
            disabled=prices.empty,
        ),
        dcc.Graph(id="performance-chart", figure=initial_fig),
        html.H2("Risk indicators"),
        html.Div(
            [
                html.Div(
                    [
                        html.H3(asset_names[ticker]),
                        html.P("Annualized volatility"),
                        html.H2(initial_risk[ticker]["volatility"], id=f"{ticker}-volatility"),
                        html.P("Sharpe ratio"),
                        html.H2(initial_risk[ticker]["sharpe"], id=f"{ticker}-sharpe"),
                        html.P("Maximum drawdown"),
                        html.H2(initial_risk[ticker]["drawdown"], id=f"{ticker}-drawdown"),
                    ],
                    className="kpi-card",
                )
                for ticker in tickers
            ],
            className="kpi-container",
        ),
        html.H3("Correlation matrix"),
        html.Div(initial_correlation, id="correlation-matrix"),
    ]
)


@app.callback(
    Output("performance-chart", "figure"),
    Output("benchmark-kpi", "children"),
    Output("instrument-1-kpi", "children"),
    Output("instrument-2-kpi", "children"),
    Output("nvda-relative-kpi", "children"),
    Output("msft-relative-kpi", "children"),
    *[
        Output(f"{ticker}-{metric}", "children")
        for ticker in tickers
        for metric in ["volatility", "sharpe", "drawdown"]
    ],
    Output("correlation-matrix", "children"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date"),
)
def update_chart(start_date, end_date):

    if start_date is None or end_date is None or prices.empty:
        return go.Figure(), *["N/A"] * 14, html.P("Correlation data unavailable.")

    selected_prices = prices.loc[start_date:end_date]

    if len(selected_prices) < 3:
        return go.Figure(), *["N/A"] * 14, html.P("Select a longer period.")

    try:
        new_values = calculate_kpis(selected_prices)
        new_fig = create_figure(selected_prices)
        new_risk, new_correlation = calculate_risk_metrics(selected_prices)

    except ValueError:
        return go.Figure(), *["N/A"] * 14, html.P("Risk data unavailable.")

    risk_outputs = []

    for ticker in tickers:
        risk_outputs.extend(
            [
                new_risk[ticker]["volatility"],
                new_risk[ticker]["sharpe"],
                new_risk[ticker]["drawdown"],
            ]
        )

    return (new_fig, *new_values, *risk_outputs, new_correlation)


if __name__ == "__main__":
    app.run(debug=True)
