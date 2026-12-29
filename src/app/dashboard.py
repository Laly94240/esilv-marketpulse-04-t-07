
from pathlib import Path

import dash
import plotly.graph_objects as go
from dash import Input, Output, dcc, html

assets_path = Path(__file__).parent / "assets"

app = dash.Dash(__name__, assets_folder=str(assets_path))

# Temporary data for testing the dashboard
dates = ["2026-01-01", "2026-02-01", "2026-03-01", "2026-04-01"]

benchmark = [100, 102, 101, 105]
instrument_1 = [100, 104, 103, 108]
instrument_2 = [100, 101, 105, 107]


def calculate_performance(prices):
    if len(prices) < 2:
        return 0.00

    performance = (prices[-1] / prices[0] - 1) * 100
    return round(performance, 2)


benchmark_performance = calculate_performance(benchmark)
instrument_1_performance = calculate_performance(instrument_1)
instrument_2_performance = calculate_performance(instrument_2)

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=dates,
    y=benchmark,
    mode="lines",
    name="Benchmark"
))

fig.add_trace(go.Scatter(
    x=dates,
    y=instrument_1,
    mode="lines",
    name="Instrument 1"
))

fig.add_trace(go.Scatter(
    x=dates,
    y=instrument_2,
    mode="lines",
    name="Instrument 2"
))

fig.update_layout(
    title="Performance comparison (Base 100)",
    xaxis_title="Date",
    yaxis_title="Value",
    template="plotly_white"
)

app.layout = html.Div([
    html.H1("MarketPulse"),
    html.P("Financial Market Dashboard"),

    html.P(
        "Demo version: the current data are fictional and will be "
        "replaced by real market data.",
        className="demo-notice"
    ),

    html.Div([
        html.Div([
            html.H3("Benchmark"),
            html.H2(
                f"{benchmark_performance}%",
                id="benchmark-kpi"
            )
        ], className="kpi-card"),

        html.Div([
            html.H3("Instrument 1"),
            html.H2(
                f"{instrument_1_performance}%",
                id="instrument-1-kpi"
            )
        ], className="kpi-card"),

        html.Div([
            html.H3("Instrument 2"),
            html.H2(
                f"{instrument_2_performance}%",
                id="instrument-2-kpi"
            )
        ], className="kpi-card")
    ], className="kpi-container"),

    html.H3("Select a period"),

    dcc.DatePickerRange(
        id="date-range",
        start_date=dates[0],
        end_date=dates[-1],
        min_date_allowed=dates[0],
        max_date_allowed=dates[-1],
        display_format="DD/MM/YYYY"
    ),

    dcc.Graph(
        id="performance-chart",
        figure=fig
    )
])


@app.callback(
    Output("performance-chart", "figure"),
    Output("benchmark-kpi", "children"),
    Output("instrument-1-kpi", "children"),
    Output("instrument-2-kpi", "children"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date")
)
def update_chart(start_date, end_date):

    if start_date is None or end_date is None:
        return go.Figure(), "N/A", "N/A", "N/A"

    selected_dates = []
    selected_benchmark = []
    selected_instrument_1 = []
    selected_instrument_2 = []

    for i in range(len(dates)):
        if start_date <= dates[i] <= end_date:
            selected_dates.append(dates[i])
            selected_benchmark.append(benchmark[i])
            selected_instrument_1.append(instrument_1[i])
            selected_instrument_2.append(instrument_2[i])

    if not selected_dates:
        return go.Figure(), "N/A", "N/A", "N/A"

    benchmark_performance = calculate_performance(selected_benchmark)
    instrument_1_performance = calculate_performance(selected_instrument_1)
    instrument_2_performance = calculate_performance(selected_instrument_2)

    new_fig = go.Figure()

    new_fig.add_trace(go.Scatter(
        x=selected_dates,
        y=selected_benchmark,
        mode="lines",
        name="Benchmark"
    ))

    new_fig.add_trace(go.Scatter(
        x=selected_dates,
        y=selected_instrument_1,
        mode="lines",
        name="Instrument 1"
    ))

    new_fig.add_trace(go.Scatter(
        x=selected_dates,
        y=selected_instrument_2,
        mode="lines",
        name="Instrument 2"
    ))

    new_fig.update_layout(
        title="Performance comparison (Base 100)",
        xaxis_title="Date",
        yaxis_title="Value",
        template="plotly_white"
    )

    return (
        new_fig,
        f"{benchmark_performance}%",
        f"{instrument_1_performance}%",
        f"{instrument_2_performance}%"
    )


if __name__ == "__main__":
    app.run(debug=True)
