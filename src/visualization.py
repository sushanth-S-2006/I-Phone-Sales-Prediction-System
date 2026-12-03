"""Readable Matplotlib charts used by the Streamlit dashboard."""

import pandas as pd
import plotly.graph_objects as go

from src.analysis import monthly_sales, yearly_sales

CHART_THEMES = {
    "Light": {
        "background": "#ffffff",
        "text": "#536176",
        "grid": "#e7ebf2",
        "accent": "#4968f5",
        "secondary": "#16a6a1",
    },
    "Dark": {
        "background": "#192231",
        "text": "#c2cede",
        "grid": "#344154",
        "accent": "#89a5ff",
        "secondary": "#42c5bd",
    },
    "Midnight": {
        "background": "#0f172a",
        "text": "#c3cce0",
        "grid": "#27344b",
        "accent": "#a99aff",
        "secondary": "#42c5bd",
    },
}


def style_forecast_axis(figure, axis, theme: str = "Light"):
    """Apply the dashboard's chart palette to Matplotlib figures and axes."""
    palette = CHART_THEMES[theme]
    figure.patch.set_facecolor(palette["background"])
    axis.set_facecolor(palette["background"])
    axis.title.set_color(palette["text"])
    axis.xaxis.label.set_color(palette["text"])
    axis.yaxis.label.set_color(palette["text"])
    axis.tick_params(colors=palette["text"], labelsize=9)
    axis.grid(color=palette["grid"], linewidth=0.8, alpha=0.9)
    for spine in axis.spines.values():
        spine.set_color(palette["grid"])
    legend = axis.get_legend()
    if legend is not None:
        legend.get_frame().set_facecolor(palette["background"])
        legend.get_frame().set_edgecolor(palette["grid"])
        for label in legend.get_texts():
            label.set_color(palette["text"])
    return palette


def _style_plotly_figure(figure, title: str, theme: str, *, horizontal_bar: bool = False):
    palette = CHART_THEMES[theme]
    figure.update_layout(
        title={"text": title, "x": 0.02, "xanchor": "left"},
        height=360,
        margin={"l": 145 if horizontal_bar else 54, "r": 24, "t": 66, "b": 54},
        paper_bgcolor=palette["background"],
        plot_bgcolor=palette["background"],
        font={"family": "Inter, sans-serif", "color": palette["text"], "size": 12},
        title_font={"family": "Space Grotesk, sans-serif", "size": 17},
        hoverlabel={
            "bgcolor": palette["background"],
            "bordercolor": palette["grid"],
            "font": {"family": "Inter, sans-serif", "color": palette["text"], "size": 12},
        },
        hovermode="closest",
        showlegend=False,
    )
    figure.update_xaxes(
        showgrid=True,
        gridcolor=palette["grid"],
        zeroline=False,
        linecolor=palette["grid"],
        tickfont={"color": palette["text"]},
    )
    figure.update_yaxes(
        showgrid=False,
        zeroline=False,
        linecolor=palette["grid"],
        tickfont={"color": palette["text"]},
    )
    return figure


def _bar_chart(
    data: pd.DataFrame, category: str, value: str, title: str, label: str, theme: str = "Light"
):
    palette = CHART_THEMES[theme]
    figure = go.Figure()
    if data.empty:
        figure.add_annotation(
            text="No data for this selection", x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False
        )
        return _style_plotly_figure(figure, title, theme, horizontal_bar=True)
    totals = data.groupby(category, as_index=False)[value].sum().sort_values(value, ascending=False)
    value_format = "$%{x:,.0f}" if "revenue" in value or "price" in value else "%{x:,.0f}"
    figure.add_trace(
        go.Bar(
            x=totals[value],
            y=totals[category],
            orientation="h",
            marker={"color": palette["accent"], "line": {"width": 0}},
            customdata=totals[category],
            hovertemplate=f"<b>%{{customdata}}</b><br>{label}: {value_format}<extra></extra>",
        )
    )
    figure.update_layout(
        xaxis_title=label,
        yaxis_title=None,
        yaxis={"categoryorder": "array", "categoryarray": totals[category].tolist()[::-1]},
    )
    return _style_plotly_figure(figure, title, theme, horizontal_bar=True)


def monthly_line_chart(data: pd.DataFrame, value: str, title: str, y_label: str, theme: str = "Light"):
    palette = CHART_THEMES[theme]
    monthly = monthly_sales(data)
    figure = go.Figure()
    if monthly.empty:
        figure.add_annotation(
            text="No monthly data for this selection",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )
    else:
        value_format = "$%{y:,.0f}" if "revenue" in value or "price" in value else "%{y:,.0f}"
        figure.add_trace(
            go.Scatter(
                x=monthly["date"],
                y=monthly[value],
                mode="lines+markers",
                line={"color": palette["accent"], "width": 3},
                marker={"color": palette["accent"], "size": 7},
                hovertemplate=f"%{{x|%b %Y}}<br>{y_label}: {value_format}<extra></extra>",
            )
        )
    figure.update_layout(xaxis_title="Month", yaxis_title=y_label)
    figure.update_xaxes(tickangle=-20)
    return _style_plotly_figure(figure, title, theme)


def yearly_revenue_chart(data: pd.DataFrame, theme: str = "Light"):
    palette = CHART_THEMES[theme]
    yearly = yearly_sales(data)
    figure = go.Figure()
    if yearly.empty:
        figure.add_annotation(
            text="No yearly data for this selection", x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False
        )
    else:
        figure.add_trace(
            go.Bar(
                x=yearly["year"],
                y=yearly["revenue"],
                marker={"color": palette["secondary"]},
                hovertemplate="Year: %{x}<br>Revenue: $%{y:,.0f}<extra></extra>",
            )
        )
    figure.update_layout(xaxis_title="Year", yaxis_title="Revenue")
    return _style_plotly_figure(figure, "Yearly revenue trend", theme)


def revenue_by_model_chart(data: pd.DataFrame, theme: str = "Light"):
    return _bar_chart(data, "iphone_model", "revenue", "Revenue by iPhone model", "Revenue", theme)


def units_by_country_chart(data: pd.DataFrame, theme: str = "Light"):
    return _bar_chart(data, "country", "units_sold", "Units sold by country", "Units sold", theme)


def sales_channel_chart(data: pd.DataFrame, theme: str = "Light"):
    return _bar_chart(data, "sales_channel", "revenue", "Revenue by sales channel", "Revenue", theme)


def storage_capacity_chart(data: pd.DataFrame, theme: str = "Light"):
    chart_data = data.copy()
    if not chart_data.empty:
        chart_data["storage_gb"] = chart_data["storage_gb"].astype(str) + " GB"
    return _bar_chart(
        chart_data, "storage_gb", "units_sold", "Units sold by storage capacity", "Units sold", theme
    )


def revenue_distribution_chart(data: pd.DataFrame, theme: str = "Light"):
    palette = CHART_THEMES[theme]
    figure = go.Figure()
    if data.empty:
        figure.add_annotation(
            text="No data for this selection", x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False
        )
    else:
        figure.add_trace(
            go.Histogram(
                x=data["revenue"],
                nbinsx=30,
                marker={"color": palette["secondary"]},
                hovertemplate="Revenue: $%{x:,.0f}<br>Records: %{y:,}<extra></extra>",
            )
        )
    figure.update_layout(xaxis_title="Revenue", yaxis_title="Record count", bargap=0.08)
    return _style_plotly_figure(figure, "Revenue distribution by sales record", theme)
