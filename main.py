from collections import deque
from datetime import datetime
import random
import dash
from dash import Input, Output, dcc, html
import plotly.graph_objs as go

from modbus_client import read_and_convert, regs

import logging
logging.basicConfig(filename="main.log",
                filemode='a',
                format='%(asctime)s, %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S',
                level=logging.INFO)

LOGGING = True
MAX_POINTS = 120
INTERVAL_MS = 5000

times = deque(maxlen=MAX_POINTS)
values = [deque(maxlen=MAX_POINTS) for _ in regs]
latest = [0.0 for _  in regs]

app = dash.Dash(__name__ + ": ENERGIMÄTARE")

app.layout = html.Div([
        html.H2("Mätvärden"),
        dcc.Graph(id="live-sensor-graph"),
        dcc.Interval(
                id="interval-component",
                interval=INTERVAL_MS,
                n_intervals=0,
        ),
])


def update():
    try:
        r = read_and_convert(regs)
        if LOGGING:
            for i in range(len(regs)):
                logging.info(f"{regs[i].name}: {r[i]} {regs[i].unit}")
    except Exception as e:
        if LOGGING:
            logging.info(e)
        r = [-10 for _ in regs]
    
    return r

@app.callback(
        Output("live-sensor-graph", "figure"),
        Input("interval-component", "n_intervals"),
)
def update_graph(n):
    times.append(datetime.now().strftime("%H:%M:%S"))
    latest = update()
    

    for i in range(len(latest)):
        values[i].append(latest[i])

    fig = go.Figure(
            data=[
                    go.Scatter(
                            x=list(times),
                            y=list(values[i]),
                            mode="lines+markers",
                            name=regs[i].name,
                    ) for i in range(len(regs))
            ]
    )

    fig.update_layout(
            xaxis_title="Tid",
            yaxis_title="kW / kVAr / V / A ",
            margin=dict(l=40, r=20, t=20, b=40),
            uirevision="constant",
    )
    return fig


if __name__ == "__main__":
    app.run(debug=True)