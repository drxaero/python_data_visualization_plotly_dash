import logging
from pathlib import Path

import dash_bootstrap_components as dbc
import flask
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, State, callback, clientside_callback, dcc, html
from dash.exceptions import PreventUpdate
from dash_bootstrap_templates import load_figure_template
from plotly.graph_objects import Figure

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

dbc_css = "https://cdn.jsdelivr.net/gh/AnnMarieW/dash-bootstrap-templates/dbc.min.css"  # Provides class "dbc"
dbc_class = "dbc"

# Pick other themes from "https://dash-bootstrap-components.opensource.faculty.ai/docs/themes/explorer/"
dbc_light_theme = "lumen"
dbc_dark_theme = "darkly"

DEFAULT_CONTINENT = "Europe"

DATA_DIR = Path(__file__).parent / "data"
_raw_resorts = pd.read_csv(DATA_DIR / "resorts.csv", encoding="ISO-8859-1")

# Numeric columns users can plot (excludes ID/coordinates and the derived rank columns added below)
metric_columns = _raw_resorts.select_dtypes("number").drop(columns=["ID", "Latitude", "Longitude"]).columns.tolist()

resorts = _raw_resorts.assign(
    country_elevation_rank=lambda x: x.groupby("Country", as_index=False)["Highest point"].rank(ascending=False),
    country_price_rank=lambda x: x.groupby("Country", as_index=False)["Price"].rank(ascending=False),
    country_slope_rank=lambda x: x.groupby("Country", as_index=False)["Total slopes"].rank(ascending=False),
    country_cannon_rank=lambda x: x.groupby("Country", as_index=False)["Snow cannons"].rank(ascending=False),
)


server = flask.Flask(__name__)
app1 = Dash(
    __name__,
    server=server,
    url_base_pathname="/",
    external_stylesheets=[
        dbc_css,
        getattr(dbc.themes, dbc_light_theme.upper()),
        dbc.icons.BOOTSTRAP,
    ],
)
app1.title = "Interactive Dashboard Demo"

load_figure_template([dbc_dark_theme, dbc_light_theme])


html_map_title_id = "html-map-title"
dcc_price_slider_id = "dcc-price-slider"
dcc_summer_ski_checklist_id = "dcc-summer-ski-checklist"
dcc_night_ski_checklist_id = "dcc-night-ski-checklist"
dcc_snow_park_checklist_id = "dcc-snow-park-checklist"
dcc_resort_map_graph_id = "dcc-resort-map"

html_country_title_id = "html-country-title"
dcc_continent_dropdown_id = "dcc-continent-dropdown"
dcc_country_dropdown_id = "dcc-country-dropdown"
dcc_col_picker_dropdown_id = "dcc-col-picker-dropdown"
dcc_metric_bar_graph_id = "dcc-metric-bar-graph"
dbc_resort_name_card_id = "dbc-resort-name-card"
dbc_elevation_kpi_card_id = "dbc-elevation-kpi-card"
dbc_price_kpi_card_id = "dbc-price-kpi-card"
dbc_slope_kpi_card_id = "dbc-slope-kpi-card"
dbc_cannon_kpi_card_id = "dbc-cannon-kpi-card"

nav_bar_id = "nav-bar"
nav_bar_toggler_id = "nav-bar-toggler"
nav_bar_collapse_id = "nav-bar-collapse"
color_mode_switch_id = "color-mode-switch"

color_mode_switch = html.Span(
    children=[
        dbc.Label(class_name="bi bi-moon mb-0", html_for=color_mode_switch_id),
        dbc.Switch(id=color_mode_switch_id, value=False, class_name="d-inline-block ms-1", persistence=True),
        dbc.Label(class_name="bi bi-sun mb-0", html_for=color_mode_switch_id),
    ],
)

nav_bar = dbc.Navbar(
    dbc.Container(
        children=[
            dbc.NavbarBrand("Janus", href="https://drxaero.github.io/"),
            dbc.NavbarToggler(id=nav_bar_toggler_id, n_clicks=0),
            dbc.Collapse(
                children=[
                    dbc.Nav(
                        children=[
                            dbc.NavItem(
                                dbc.NavLink(
                                    "CV",
                                    href="https://www.linkedin.com/in/januscheng/",
                                    external_link=True,
                                )
                            ),
                        ],
                        navbar=True,
                        class_name="me-auto",
                    ),
                    color_mode_switch,
                ],
                id=nav_bar_collapse_id,
                navbar=True,
            ),
        ],
        fluid=True,
    ),
    id=nav_bar_id,
    sticky="top",
    class_name="navbar-expand mb-1 py-0",
    dark=False,
)


app1.layout = dbc.Container(
    children=[
        nav_bar,
        dbc.Row(
            dbc.Tabs(
                children=[
                    dbc.Tab(
                        label="Resort Map",
                        children=[
                            html.H1(id=html_map_title_id, style={"textAlign": "center"}),
                            dbc.Row(
                                [
                                    dbc.Col(
                                        [
                                            dbc.Card(
                                                [
                                                    html.Div("Price Limit"),
                                                    dcc.Slider(
                                                        id=dcc_price_slider_id,
                                                        min=0,
                                                        max=150,
                                                        step=25,
                                                        value=150,
                                                        className=dbc_class,
                                                    ),
                                                    html.Hr(),
                                                    html.Div("Feature Preferences"),
                                                    dcc.Checklist(
                                                        id=dcc_summer_ski_checklist_id,
                                                        options=[{"label": "Has Summer Skiing", "value": "Yes"}],
                                                        value=[],
                                                        className=dbc_class,
                                                    ),
                                                    dcc.Checklist(
                                                        id=dcc_night_ski_checklist_id,
                                                        options=[{"label": "Has Night Skiing", "value": "Yes"}],
                                                        value=[],
                                                        className=dbc_class,
                                                    ),
                                                    dcc.Checklist(
                                                        id=dcc_snow_park_checklist_id,
                                                        options=[{"label": "Has Snow Park", "value": "Yes"}],
                                                        value=[],
                                                        className=dbc_class,
                                                    ),
                                                ]
                                            ),
                                        ],
                                        lg=3,
                                        class_name="mb-5",
                                    ),
                                    dbc.Col([dcc.Graph(id=dcc_resort_map_graph_id)], lg=9, class_name="mb-5"),
                                ]
                            ),
                        ],
                    ),
                    dbc.Tab(
                        label="Country Profiler",
                        children=[
                            html.H1(id=html_country_title_id, style={"textAlign": "center"}),
                            dbc.Row(
                                [
                                    dbc.Col(
                                        [
                                            html.Div("Select A Continent:"),
                                            dcc.Dropdown(
                                                id=dcc_continent_dropdown_id,
                                                options=resorts["Continent"].unique(),
                                                value=DEFAULT_CONTINENT,
                                                className=dbc_class,
                                            ),
                                            html.Hr(),
                                            html.Div("Select A Country:"),
                                            dcc.Dropdown(
                                                id=dcc_country_dropdown_id,
                                                options=sorted(
                                                    resorts.loc[resorts["Continent"] == DEFAULT_CONTINENT, "Country"]
                                                    .unique()
                                                    .tolist()
                                                ),
                                                value="Norway",
                                                className=dbc_class,
                                            ),
                                            html.Hr(),
                                            html.Div("Select A Metric to Plot:"),
                                            dcc.Dropdown(
                                                id=dcc_col_picker_dropdown_id,
                                                options=metric_columns,
                                                value="Price",
                                                className=dbc_class,
                                            ),
                                        ],
                                        md=3,
                                        class_name="mb-5",
                                    ),
                                    dbc.Col(
                                        [
                                            dcc.Graph(id=dcc_metric_bar_graph_id),
                                        ],
                                        md=6,
                                        class_name="mb-5",
                                    ),
                                    dbc.Col(
                                        [
                                            html.Div("Resort Report Card"),
                                            dbc.Card(
                                                id=dbc_resort_name_card_id,
                                                style={"textAlign": "center", "fontSize": 20},
                                            ),
                                            dbc.Row(
                                                [
                                                    dbc.Col(
                                                        [
                                                            dbc.Card(id=dbc_elevation_kpi_card_id),
                                                            dbc.Card(id=dbc_price_kpi_card_id),
                                                        ]
                                                    ),
                                                    dbc.Col(
                                                        [
                                                            dbc.Card(id=dbc_slope_kpi_card_id),
                                                            dbc.Card(id=dbc_cannon_kpi_card_id),
                                                        ]
                                                    ),
                                                ]
                                            ),
                                        ],
                                        md=3,
                                        class_name="mb-5",
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            class_name="px-3 gx-0",  # you can remove "gx-0" if you don't see the horizontal scroll bar
        ),
    ],
    fluid=True,
    class_name="gx-0",  # ensuring no paddings at both start and end of nav-bar
)


def get_template(is_light: bool) -> str:
    return dbc_light_theme if is_light else dbc_dark_theme


@callback(
    Output(nav_bar_id, "color"),
    Output(html_map_title_id, "children"),
    Output(dcc_resort_map_graph_id, "figure"),
    Input(color_mode_switch_id, "value"),
    Input(dcc_price_slider_id, "value"),
    Input(dcc_summer_ski_checklist_id, "value"),
    Input(dcc_night_ski_checklist_id, "value"),
    Input(dcc_snow_park_checklist_id, "value"),
)
def snow_map(
    is_light: bool, price: int, summer_ski: list[str], night_ski: list[str], snow_park: list[str]
) -> tuple[str, str, Figure]:
    logger.debug(
        "Snow Map Callback Triggered with Inputs: %s, %s, %s, %s, %s",
        is_light,
        price,
        summer_ski,
        night_ski,
        snow_park,
    )

    if price is None:
        raise PreventUpdate

    title = f"Resorts with a ticket price up to ${price}."

    df = resorts.loc[(resorts["Price"] <= price)]

    if "Yes" in summer_ski:
        df = df.loc[(df["Summer skiing"] == "Yes")]

    if "Yes" in night_ski:
        df = df.loc[(df["Nightskiing"] == "Yes")]

    if "Yes" in snow_park:
        df = df.loc[(df["Snowparks"] == "Yes")]

    fig = px.density_map(
        df,
        lat="Latitude",
        lon="Longitude",
        z="Total slopes",
        hover_name="Resort",
        center={"lat": 45, "lon": -100},
        zoom=2.5,
        height=600,
        map_style="open-street-map",
        color_continuous_scale="blues",
        template=get_template(is_light),
        opacity=0.8,
    ).update_layout(margin_t=40, margin_r=40, margin_b=40, margin_l=40)

    color = "light" if is_light else "dark"

    return color, title, fig


@callback(
    Output(dcc_country_dropdown_id, "options"),
    Output(dcc_country_dropdown_id, "value"),
    Input(dcc_continent_dropdown_id, "value"),
    prevent_initial_call=True,
)
def country_select(continent: str) -> tuple[list[str], str]:
    logger.debug("Country Select Callback Triggered with Continent: %s", continent)

    countries = sorted(resorts.query("Continent == @continent")["Country"].unique().tolist())
    return countries, countries[0]


@callback(
    Output(html_country_title_id, "children"),
    Output(dcc_metric_bar_graph_id, "figure"),
    Output(dcc_metric_bar_graph_id, "hoverData"),
    Input(color_mode_switch_id, "value"),
    Input(dcc_country_dropdown_id, "value"),
    Input(dcc_col_picker_dropdown_id, "value"),
)
def plot_bar(is_light: bool, country: str, metric: str) -> tuple[str, Figure]:
    logger.debug("Plot Bar Callback Triggered with Inputs: %s, %s, %s", is_light, country, metric)

    if not country or not metric:
        raise PreventUpdate

    title = f"Top Resort Metrics in {country} by {metric}"

    df = resorts.query("Country == @country").sort_values(metric, ascending=False)
    fig = (
        px.bar(df, x="Resort", y=metric, custom_data=["Resort"], template=get_template(is_light))
        .update_xaxes(showticklabels=False)
        .update_layout(margin_t=60, margin_r=60, margin_b=60, margin_l=60)
    )

    # Point the report card at the top resort of the chart that was just drawn
    top_resort_hover_data = {"points": [{"customdata": [df["Resort"].iloc[0]]}]}

    return title, fig, top_resort_hover_data


@callback(
    Output(dbc_resort_name_card_id, "children"),
    Output(dbc_elevation_kpi_card_id, "children"),
    Output(dbc_price_kpi_card_id, "children"),
    Output(dbc_slope_kpi_card_id, "children"),
    Output(dbc_cannon_kpi_card_id, "children"),
    Input(dcc_metric_bar_graph_id, "hoverData"),
)
def update_line(hoverData) -> tuple[str, str, str, str, str]:
    if not hoverData:
        raise PreventUpdate

    logger.debug("Update Line Callback Triggered with Hover Data: %s", hoverData)

    resort = hoverData["points"][0]["customdata"][0]
    row = resorts.loc[resorts["Resort"] == resort].iloc[0]

    return (
        row["Resort"],
        f"Elevation Rank: {int(row['country_elevation_rank'])}",
        f"Price Rank: {int(row['country_price_rank'])}",
        f"Slope Rank: {int(row['country_slope_rank'])}",
        f"Cannon Rank: {int(row['country_cannon_rank'])}",
    )


@callback(
    Output(nav_bar_collapse_id, "is_open"),
    Input(nav_bar_toggler_id, "n_clicks"),
    State(nav_bar_collapse_id, "is_open"),
)
def toggle_navbar_collapse(n: int, is_open: bool) -> bool:
    if n:
        return not is_open
    return is_open


clientside_callback(
    """
    (switchOn) => {
       document.documentElement.setAttribute('data-bs-theme', switchOn ? 'light' : 'dark');
       return window.dash_clientside.no_update
    }
    """,
    Output(color_mode_switch_id, "id"),
    Input(color_mode_switch_id, "value"),
)


@app1.server.route("/ping")
def ping():
    """
    To enable health check
    """
    data = {"status": "ok"}
    return data, 200


if __name__ == "__main__":
    app1.run(host="127.0.0.1", port=8091, debug=True)  # Docker serves via gunicorn (see start-app)
