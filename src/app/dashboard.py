from datetime import date, timedelta
from pathlib import Path

import dash
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, dcc, html

from src.data.data_loader import download_prices

assets_path = Path(__file__).parent / "assets"

app = dash.Dash(__name__, assets_folder=str(assets_path))

# Market data
tickers = ["^GSPC", "NVDA", "MSFT"]

benchmark_name = "S&P 500"
instrument_1_name = "Nvidia"
instrument_2_name = "Microsoft"

end_date = date.today() + timedelta(days=1)
start_date = end_date - timedelta(days=365)

prices = pd.DataFrame()
error_message = None

try:
    prices = download_prices(
        tickers, start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")
    )

    # Keep only dates available for all three assets
    prices = prices.dropna()

    if prices.empty:
        raise ValueError("No common market data available.")

except Exception as error:
    error_message = str(error)


def calculate_performance(values):
    if len(values) < 2 or values.iloc[0] == 0:
        return 0.00

    performance = (values.iloc[-1] / values.iloc[0] - 1) * 100

    return round(performance, 2)


def create_figure(selected_prices):

    # Normalize prices to 100 at the beginning of the selected period
    base100 = selected_prices / selected_prices.iloc[0] * 100

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(x=base100.index, y=base100["^GSPC"], mode="lines", name=benchmark_name)
    )

    fig.add_trace(
        go.Scatter(x=base100.index, y=base100["NVDA"], mode="lines", name=instrument_1_name)
    )

    fig.add_trace(
        go.Scatter(x=base100.index, y=base100["MSFT"], mode="lines", name=instrument_2_name)
    )

    fig.update_layout(
        title="Performance comparison (Base 100)",
        xaxis_title="Date",
        yaxis_title="Performance",
        template="plotly_white",
    )

    return fig


if not prices.empty:
    available_dates = prices.index.strftime("%Y-%m-%d").tolist()

    initial_fig = create_figure(prices)

    initial_benchmark = calculate_performance(prices["^GSPC"])
    initial_instrument_1 = calculate_performance(prices["NVDA"])
    initial_instrument_2 = calculate_performance(prices["MSFT"])

    initial_values = [
        f"{initial_benchmark}%",
        f"{initial_instrument_1}%",
        f"{initial_instrument_2}%",
    ]

else:
    available_dates = []
    initial_fig = go.Figure()
    initial_values = ["N/A", "N/A", "N/A"]


app.layout = html.Div(
    [
        html.H1("MarketPulse"),
        html.P("Financial Market Dashboard"),
        html.P(
            error_message if error_message else "Data downloaded from Yahoo Finance.",
            className="demo-notice" if error_message else None,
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
    ]
)


@app.callback(
    Output("performance-chart", "figure"),
    Output("benchmark-kpi", "children"),
    Output("instrument-1-kpi", "children"),
    Output("instrument-2-kpi", "children"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date"),
)
def update_chart(start_date, end_date):

    if start_date is None or end_date is None or prices.empty:
        return go.Figure(), "N/A", "N/A", "N/A"

    selected_prices = prices.loc[start_date:end_date]

    if selected_prices.empty:
        return go.Figure(), "N/A", "N/A", "N/A"

    benchmark_performance = calculate_performance(selected_prices["^GSPC"])

    instrument_1_performance = calculate_performance(selected_prices["NVDA"])

    instrument_2_performance = calculate_performance(selected_prices["MSFT"])

    new_fig = create_figure(selected_prices)

    return (
        new_fig,
        f"{benchmark_performance}%",
        f"{instrument_1_performance}%",
        f"{instrument_2_performance}%",
    )


if __name__ == "__main__":
    app.run(debug=True)
