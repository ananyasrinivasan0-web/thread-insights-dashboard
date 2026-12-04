"""Plotly chart builders with one shared look.

Colour carries one meaning throughout: pink marks problems, blue marks the
neutral or positive side. Amber only appears as the second item in comparisons.
The three were checked for colour-blind separation on the dark background.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PINK = "#E8497C"
BLUE = "#3D93BD"
AMBER = "#BE8527"
CREAM = "#E9D8C8"
MUTED = "#9FB4C1"
PAGE = "#142030"
PANEL = "#1B2B3A"
GRID = "rgba(159,180,193,0.14)"
RATING_COLOURS = {1: "#F2578A", 2: "#A64D72", 3: "#55646F", 4: "#4A7F9C", 5: "#4FA8D4"}
SEQUENTIAL = [[0, "#1B2B3A"], [0.35, "#59324E"], [0.7, "#A9406A"], [1, "#F2578A"]]
BODY_FONT = "DM Sans, sans-serif"


def _finish(fig: go.Figure, height: int, legend: bool = False) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=BODY_FONT, color=CREAM, size=13),
        margin=dict(l=4, r=12, t=34 if legend else 8, b=4),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title_text="", traceorder="normal"),
        hoverlabel=dict(bgcolor=PAGE, bordercolor=MUTED, font=dict(family=BODY_FONT, color=CREAM)),
        bargap=0.32,
        barcornerradius=3,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, automargin=True, tickfont=dict(color=MUTED),
                     title_font=dict(color=MUTED, size=12), fixedrange=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True, tickfont=dict(color=MUTED),
                     title_font=dict(color=MUTED, size=12), fixedrange=True)
    return fig


def show(fig: go.Figure, key: str) -> None:
    st.plotly_chart(fig, key=key, theme=None, width="stretch", config={"displayModeBar": False})


def hbar(labels, values, *, colour=BLUE, text=None, hover=None, title=None, height=None, percent=False) -> go.Figure:
    """Horizontal bars, first row at the top."""
    labels, values = list(labels), list(values)
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h", marker_color=colour, text=text,
        textposition="outside", cliponaxis=False, textfont=dict(color=CREAM, size=12),
        customdata=hover, hovertemplate="%{customdata}<extra></extra>" if hover is not None else "%{y}: %{x}<extra></extra>",
    ))
    _finish(fig, height or max(180, 34 * len(labels) + 50))
    top = max([v for v in values if pd.notna(v)] or [1])
    fig.update_xaxes(range=[0, top * 1.18 or 1], showgrid=False, showticklabels=False, title_text=title)
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(color=CREAM))
    if percent:
        fig.update_xaxes(tickformat=".0%")
    return fig


def columns(labels, values, *, colour=BLUE, text=None, hover=None, height=280, y_title=None) -> go.Figure:
    labels = [str(label) for label in labels]
    fig = go.Figure(go.Bar(
        x=labels, y=list(values), marker_color=colour, text=text, textposition="outside", cliponaxis=False,
        textfont=dict(color=CREAM, size=12), customdata=hover,
        hovertemplate="%{customdata}<extra></extra>" if hover is not None else "%{x}: %{y}<extra></extra>",
    ))
    _finish(fig, height)
    fig.update_xaxes(type="category", showgrid=False, tickangle=0, tickfont=dict(size=11))
    fig.update_yaxes(title_text=y_title, rangemode="tozero")
    return fig


def rating_mix(df: pd.DataFrame, by: str, height: int | None = None) -> go.Figure:
    """100% bars of star ratings per group, ordered by low-star share."""
    counts = pd.crosstab(df[by], df["rating"]).reindex(columns=[1, 2, 3, 4, 5], fill_value=0)
    share = counts.div(counts.sum(axis=1), axis=0)
    share = share.loc[(share[1] + share[2]).sort_values(ascending=False).index]
    labels = [f"{name}  ({counts.loc[name].sum():,})" for name in share.index]
    fig = go.Figure()
    for stars in [1, 2, 3, 4, 5]:
        fig.add_bar(
            x=share[stars], y=labels, orientation="h", name=f"{stars}★",
            marker=dict(color=RATING_COLOURS[stars], line=dict(color=PAGE, width=1)),
            customdata=np.stack([list(share.index), counts[stars]], axis=-1),
            hovertemplate=f"%{{customdata[0]}}<br><b>%{{x:.1%}}</b> gave {stars}★ (%{{customdata[1]}} reviews)<extra></extra>",
        )
    _finish(fig, height or max(190, 38 * len(labels) + 80), legend=True)
    fig.update_layout(barmode="stack", barcornerradius=0)
    fig.update_xaxes(range=[0, 1], tickformat=".0%", showgrid=False)
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(color=CREAM))
    return fig


def heatmap(shares: pd.DataFrame, height: int | None = None) -> go.Figure:
    values = shares.to_numpy() * 100
    fig = go.Figure(go.Heatmap(
        z=values, x=list(shares.columns), y=[str(i) for i in shares.index], colorscale=SEQUENTIAL, zmin=0,
        xgap=2, ygap=2, text=values, texttemplate="%{text:.0f}", textfont=dict(size=12, color=CREAM),
        hovertemplate="%{y}<br>%{x}: <b>%{z:.1f}%</b> of written reviews<extra></extra>", showscale=False,
    ))
    _finish(fig, height or max(220, 34 * len(shares) + 110))
    # Slant the column names where they fit, stand them upright on narrow screens.
    fig.update_xaxes(side="top", showgrid=False, autotickangles=[-30, -60, -90],
                     tickfont=dict(color=CREAM))
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(color=CREAM))
    return fig


def sizing(table: pd.DataFrame, by: str) -> go.Figure:
    """Diverging bars: "runs small" to the left, "runs large" to the right."""
    names = list(table[by])
    fig = go.Figure()
    fig.add_bar(y=names, x=-table["small"], orientation="h", name="Small or tight", marker_color=BLUE,
                customdata=table["small"], hovertemplate="%{y}: <b>%{customdata:.1%}</b> say small or tight<extra></extra>")
    fig.add_bar(y=names, x=table["large"], orientation="h", name="Large or loose", marker_color=AMBER,
                hovertemplate="%{y}: <b>%{x:.1%}</b> say large or loose<extra></extra>")
    _finish(fig, max(220, 32 * len(names) + 90), legend=True)
    reach = float(max(table["small"].max(), table["large"].max())) * 1.15 or 0.1
    step = 0.05 if reach > 0.08 else 0.02
    ticks = np.arange(-np.floor(reach / step), np.floor(reach / step) + 1) * step
    fig.update_layout(barmode="relative")
    fig.update_xaxes(range=[-reach, reach], tickvals=ticks, ticktext=[f"{abs(t):.0%}" for t in ticks],
                     zeroline=True, zerolinecolor=MUTED, zerolinewidth=1)
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(color=CREAM))
    return fig


def dot_interval(labels, values, low, high, *, colour=BLUE, fmt=".0%", reference=None, height=280) -> go.Figure:
    """Dots with 95% intervals; a dashed line marks the overall value."""
    values = np.asarray(values, dtype=float)
    fig = go.Figure(go.Scatter(
        x=[str(v) for v in labels], y=values, mode="markers", marker=dict(size=11, color=colour),
        error_y=dict(type="data", symmetric=False, array=np.asarray(high) - values,
                     arrayminus=values - np.asarray(low), color=MUTED, thickness=1.5, width=5),
        customdata=np.stack([low, high], axis=-1),
        hovertemplate=f"%{{x}}: <b>%{{y:{fmt}}}</b><br>95% range %{{customdata[0]:{fmt}}} to %{{customdata[1]:{fmt}}}<extra></extra>",
    ))
    _finish(fig, height)
    fig.update_xaxes(tickangle=0, tickfont=dict(size=11))
    if reference is not None:
        fig.add_hline(y=reference, line=dict(color=CREAM, width=1, dash="dash"), opacity=0.55)
    fig.update_xaxes(type="category", showgrid=False)
    fig.update_yaxes(tickformat=fmt)
    return fig


def grouped(labels, series: dict, *, height=300, horizontal=False) -> go.Figure:
    """Two series side by side. series maps a name to a list of proportions."""
    labels = [str(v) for v in labels]
    fig = go.Figure()
    for (name, values), colour in zip(series.items(), [BLUE, AMBER]):
        x, y = (values, labels) if horizontal else (labels, values)
        fig.add_bar(x=x, y=y, name=name, marker_color=colour, orientation="h" if horizontal else "v",
                    hovertemplate=(f"{name}<br>%{{y}}: <b>%{{x:.1%}}</b><extra></extra>" if horizontal
                                   else f"{name}<br>%{{x}}: <b>%{{y:.1%}}</b><extra></extra>"))
    _finish(fig, height, legend=True)
    fig.update_layout(barmode="group", bargroupgap=0.08)
    if horizontal:
        fig.update_xaxes(tickformat=".0%")
        fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(color=CREAM))
    else:
        fig.update_xaxes(type="category", showgrid=False)
        fig.update_yaxes(tickformat=".0%")
    return fig
