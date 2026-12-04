"""Shared interface pieces: page header, KPI row, review cards and tables."""
import html
import re

import pandas as pd
import streamlit as st

from utils.filters import Selection, clear
from utils.metrics import headline_stats

SMALL_SAMPLE = 30


def inject_css() -> None:
    st.html("""
    <style>
      [data-testid="stMainBlockContainer"] { max-width: 1440px; padding-top: 3.5rem; }
      h1 { letter-spacing: -0.025em; margin-bottom: 0; }
      h2, h3 { letter-spacing: -0.012em; }
      .st-key-headline { border-left: 4px solid #E8497C; background: #1B2B3A;
                         border-radius: 0 .6rem .6rem 0; padding: .9rem 1.25rem; }
      .st-key-headline p { font-size: 1.08rem; line-height: 1.6; max-width: 85ch; margin: 0; }
      .st-key-headline [data-testid="stMarkdownContainer"] { margin-bottom: 0; }
      .review { border: 1px solid #2E4659; border-radius: .6rem; padding: .85rem 1.1rem;
                margin-bottom: .65rem; background: #1B2B3A; }
      .review-top { display: flex; flex-wrap: wrap; gap: .35rem 1rem; align-items: baseline;
                    font-size: .82rem; color: #9FB4C1; }
      .review-stars { letter-spacing: .08em; color: #E9D8C8; font-size: .95rem; }
      .review-low .review-stars { color: #F2578A; }
      .review-title { font-weight: 700; margin-top: .45rem; }
      .review-body { margin-top: .3rem; line-height: 1.55; max-width: 92ch; overflow-wrap: anywhere; }
      .review mark { background: #E9D8C8; color: #142030; border-radius: 3px; padding: 0 2px; }
      .review-tags { margin-top: .55rem; display: flex; flex-wrap: wrap; gap: .35rem; }
      .review-tag { font-size: .74rem; border: 1px solid #E8497C; border-radius: 99px;
                    padding: .1rem .6rem; color: #FFB3CA; }
    </style>
    """)


def context():
    """Return (all reviews, filtered reviews, filter selection) prepared by app.py."""
    return st.session_state["_context"]


def page_header(title: str, description: str) -> None:
    st.title(title)
    st.caption(description)


def filter_summary(all_df: pd.DataFrame, view: pd.DataFrame, selection: Selection) -> None:
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        if selection.active:
            st.badge(f"{len(view):,} of {len(all_df):,} reviews", color="primary", width="content")
            for chip in selection.describe():
                st.badge(chip, color="gray", width="content")
        else:
            st.badge(f"All {len(all_df):,} reviews", color="gray", width="content")


def require_data(view: pd.DataFrame, selection: Selection) -> None:
    """Stop with a way out when filters leave nothing; warn when they leave very little."""
    if view.empty:
        st.info("No reviews match these filters. Remove a filter in the sidebar, or clear them all.")
        st.button("Clear filters", key="clear_empty", on_click=clear, type="primary")
        st.stop()
    if len(view) < SMALL_SAMPLE:
        noun = "review matches" if len(view) == 1 else "reviews match"
        st.warning(f"Only {len(view)} {noun}. Percentages from a sample this small can swing widely.")


def kpi_row(view: pd.DataFrame, all_df: pd.DataFrame, filtered: bool) -> None:
    now, base = headline_stats(view), headline_stats(all_df)

    def delta(key, scale, unit, decimals):
        if not filtered or pd.isna(now[key]):
            return None
        change = (now[key] - base[key]) * scale
        return f"{change:+.{decimals}f}{unit}" if round(change, decimals) else None

    def percent(value):
        return "—" if pd.isna(value) else f"{value:.1%}"

    cards = [
        ("Reviews", f"{now['reviews']:,}", None, "normal", f"Covering {now['products']:,} products."),
        ("Average rating", "—" if pd.isna(now["rating"]) else f"{now['rating']:.2f}",
         delta("rating", 1, "", 2), "normal", "Mean star rating, from 1 to 5."),
        ("Would recommend", percent(now["recommend"]), delta("recommend", 100, " pts", 1), "normal",
         "Share of reviewers who ticked “recommended”."),
        ("1–2 star reviews", percent(now["low"]), delta("low", 100, " pts", 1), "inverse",
         "Share of reviews rating the item 1 or 2 stars."),
        ("Report a problem", percent(now["problem"]), delta("problem", 100, " pts", 1), "inverse",
         "Share of written reviews that mention at least one tracked complaint, at any star rating."),
    ]
    with st.container(horizontal=True, gap="small"):
        for label, value, change, colour, note in cards:
            st.metric(label, value, change, delta_color=colour, help=note, border=True, width="stretch", height="stretch",
                      delta_description="vs all reviews" if change else None)


def highlight(text: str, patterns: list) -> str:
    """Escape text for HTML and wrap every match of any pattern in <mark>."""
    lowered = text.lower().replace("’", "'")
    spans = []
    if len(lowered) == len(text):
        for pattern in patterns:
            spans += [m.span() for m in pattern.finditer(lowered) if m.end() > m.start()]
    out, position = [], 0
    for start, end in sorted(spans):
        if start < position:
            continue
        out += [html.escape(text[position:start]), "<mark>", html.escape(text[start:end]), "</mark>"]
        position = end
    out.append(html.escape(text[position:]))
    return "".join(out)


def search_pattern(query: str):
    """A literal, case-insensitive pattern, so characters like ( or ' are safe to type."""
    return re.compile(re.escape(query.lower().replace("’", "'")))


def review_cards(rows: pd.DataFrame, patterns: list | None = None) -> None:
    from utils.signals import LABELS

    patterns = patterns or []
    cards = []
    for row in rows.itertuples():
        stars = "★" * row.rating + "☆" * (5 - row.rating)
        tags = "".join(f'<span class="review-tag">{html.escape(label)}</span>'
                       for key, label in LABELS.items() if getattr(row, f"sig_{key}"))
        title = f'<div class="review-title">{highlight(row.title, patterns)}</div>' if row.title else ""
        body = highlight(row.text, patterns) if row.text else "<em>No written comment.</em>"
        votes = f"<span>{row.helpful} found this helpful</span>" if row.helpful else ""
        cards.append(
            f'<div class="review{" review-low" if row.rating <= 2 else ""}">'
            f'<div class="review-top"><span class="review-stars" aria-label="{row.rating} out of 5 stars">{stars}</span>'
            f'<span>{"Recommends" if row.recommended else "Does not recommend"}</span>'
            f"<span>Product {row.product_id}, {html.escape(row.product_class)}</span>"
            f"<span>Age {int(row.age) if pd.notna(row.age) else 'not stated'}</span>{votes}</div>"
            f'{title}<div class="review-body">{body}</div>'
            f'{f"<div class=review-tags>{tags}</div>" if tags else ""}</div>'
        )
    if cards:
        st.html("".join(cards))


def priority_table(table: pd.DataFrame, id_column: str, id_label: str, key: str, extra: dict | None = None, **kwargs):
    """The ranked "where to look first" table used on several pages."""
    extra = extra or {}
    shown = table.copy()
    shown["low_pct"] = shown["low_share"] * 100
    shown["benchmark_pct"] = shown["benchmark"] * 100
    shown["recommend_pct"] = shown["recommend"] * 100
    order = [id_column, *extra, "reviews", "excess", "low_pct", "benchmark_pct", "status", "rating",
             "recommend_pct", "complaint"]
    config = {
        id_column: st.column_config.TextColumn(id_label, pinned=True),
        **{column: st.column_config.TextColumn(label) for column, label in extra.items()},
        "reviews": st.column_config.NumberColumn("Reviews", format="%d"),
        "excess": st.column_config.NumberColumn(
            "Extra low ratings", format="%+.0f",
            help="1–2 star reviews above the number expected at the benchmark rate."),
        "low_pct": st.column_config.NumberColumn("1–2★", format="%.1f%%"),
        "benchmark_pct": st.column_config.NumberColumn(
            "Benchmark", format="%.1f%%", help="The 1–2 star share this row is compared with."),
        "status": st.column_config.TextColumn(
            "Evidence", help="“Clearly above” means the whole 95% range sits above the benchmark."),
        "rating": st.column_config.NumberColumn("Avg rating", format="%.2f"),
        "recommend_pct": st.column_config.NumberColumn("Recommend", format="%.0f%%"),
        "complaint": st.column_config.TextColumn(
            "Top complaint", help="Most frequent tracked complaint in this row’s 1–3 star reviews."),
    }
    shown[id_column] = shown[id_column].astype(str)
    return st.dataframe(shown[order], column_config=config, hide_index=True, width="stretch", key=key, **kwargs)


def to_csv(df: pd.DataFrame) -> bytes:
    """CSV that spreadsheet programs will not run as formulas."""
    safe = df.copy()
    for column in safe.columns:
        if not pd.api.types.is_numeric_dtype(safe[column]):
            values = safe[column].astype(str)
            safe[column] = values.where(~values.str.match(r"^[=+\-@\t\r]"), "'" + values)
    return safe.to_csv(index=False).encode("utf-8-sig")
