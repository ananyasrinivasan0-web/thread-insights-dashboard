import pandas as pd
import streamlit as st

from utils import ui
from utils.signals import COMPILED, LABELS

PAGE_SIZE = 10
SORTS = {
    "Most helpful": (["helpful", "rating"], [False, True]),
    "Lowest rating": (["rating", "helpful"], [True, False]),
    "Highest rating": (["rating", "helpful"], [False, False]),
    "Longest": (["length", "helpful"], [False, False]),
}

all_reviews, view, selection = ui.context()

ui.page_header("Reviews", "Search what customers wrote and export the evidence.")
ui.filter_summary(all_reviews, view, selection)
ui.require_data(view, selection)

query = st.text_input("Search titles and review text", placeholder="Try: size 8, 5'4, runs small, soft fabric",
                      icon=":material/search:", key="review_query").strip()
one, two, three = st.columns([1.1, 1, 1.2], gap="large")
stars = one.pills("Stars", [1, 2, 3, 4, 5], selection_mode="multi", format_func=lambda s: f"{s}★",
                  key="review_stars", help="Leave empty to include every rating.")
recommend = two.segmented_control("Recommendation", ["Any", "Yes", "No"], default="Any", required=True,
                                  key="review_recommend")
signals = three.multiselect("Mentions any of these complaints", list(LABELS), format_func=LABELS.get,
                            placeholder="Any review", key="review_signals")

rows = view[view["has_text"]]
patterns = []
if query:
    needle = ui.search_pattern(query)
    text = (rows["title"] + " " + rows["text"]).str.lower().str.replace("’", "'", regex=False)
    rows = rows[text.str.contains(needle.pattern, regex=True)]
    patterns.append(needle)
if stars:
    rows = rows[rows["rating"].isin(stars)]
if recommend != "Any":
    rows = rows[rows["recommended"] == (1 if recommend == "Yes" else 0)]
if signals:
    rows = rows[rows[[f"sig_{k}" for k in signals]].any(axis=1)]
    for key in signals:
        patterns += COMPILED[key]

left, middle, right = st.columns([2, 1.2, 1], vertical_alignment="bottom", gap="large")
if len(rows):
    noun = "written review" if len(rows) == 1 else "written reviews"
    left.markdown(f"**{len(rows):,} {noun}** · average {rows['rating'].mean():.2f}★ · "
                  f"{rows['recommended'].mean():.0%} recommend")
else:
    left.markdown("**0 written reviews**")
order = middle.selectbox("Sort by", list(SORTS), key="review_sort")
export = rows[["product_id", "product_class", "department", "division", "age", "rating", "recommended",
               "helpful", "title", "text"]]
right.download_button("Download results (CSV)", ui.to_csv(export), "reviews.csv", "text/csv",
                      icon=":material/download:", disabled=rows.empty, on_click="ignore", width="stretch")

if rows.empty:
    st.info("No reviews match. Shorten the search, or clear the star, recommendation or complaint choices.")
    st.stop()

columns, ascending = SORTS[order]
ordered = rows.assign(length=rows["text"].str.len()).sort_values(columns, ascending=ascending, kind="stable")
pages = (len(ordered) - 1) // PAGE_SIZE + 1
# A new search or filter gets a new key, so paging starts again at page 1.
page_key = f"review_page|{selection}|{query}|{stars}|{recommend}|{signals}|{order}"
start = (st.session_state.get(page_key, 1) - 1) * PAGE_SIZE
ui.review_cards(ordered.iloc[start: start + PAGE_SIZE], patterns)
if pages > 1:
    st.pagination(pages, key=page_key)
