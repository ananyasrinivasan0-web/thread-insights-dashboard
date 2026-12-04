import pandas as pd
import streamlit as st

from utils import charts, metrics, ui


def headline(view: pd.DataFrame, complaints: pd.DataFrame) -> str:
    stats = metrics.headline_stats(view)
    sentence = f"**{stats['recommend']:.0%} of reviewers recommend** what they bought."
    known = complaints[complaints["reviews"] >= 20]
    if not known.empty:
        frequent = known.iloc[0]
        harmful = known.sort_values("low_share", ascending=False).iloc[0]
        sentence += (f" The most frequent complaint is **{frequent['complaint'].lower()}** "
                     f"({frequent['share']:.1%} of written reviews). The one most tied to low ratings is "
                     f"**{harmful['complaint'].lower()}**: {harmful['low_share']:.0%} of those reviews give "
                     f"1 or 2 stars, against {stats['low']:.0%} overall.")
    return sentence


def brief(view, selection, complaints, classes) -> str:
    stats = metrics.headline_stats(view)
    lines = [
        "# Customer review brief", "",
        f"Filters: {'; '.join(selection.describe()) if selection.active else 'none'}", "",
        f"- Reviews: {stats['reviews']:,}",
        f"- Average rating: {stats['rating']:.2f} / 5",
        f"- Would recommend: {stats['recommend']:.1%}",
        f"- 1–2 star reviews: {stats['low']:.1%}", "",
        "## Product classes to look at first", "",
        "| Class | Reviews | 1–2 star | Extra low ratings | Evidence | Top complaint |",
        "|---|---:|---:|---:|---|---|",
    ]
    for r in classes[classes["excess"] > 0].head(5).itertuples():
        lines.append(f"| {r.product_class} | {r.reviews:,} | {r.low_share:.1%} | {r.excess:+.0f} | {r.status} | {r.complaint} |")
    lines += ["", "## Most frequent complaints", "", "| Complaint | Reviews | Share of written reviews | 1–2 star |",
              "|---|---:|---:|---:|"]
    for r in complaints[complaints["reviews"] > 0].head(5).itertuples():
        lines.append(f"| {r.complaint} | {r.reviews:,} | {r.share:.1%} | {r.low_share:.0%} |")
    lines += ["", "Source: customer reviews only. The data has no sales, returns or dates."]
    return "\n".join(lines)


all_reviews, view, selection = ui.context()

ui.page_header("Overview", "How customers rate their purchases, and where product teams should look first.")
ui.filter_summary(all_reviews, view, selection)
ui.require_data(view, selection)

complaints = metrics.signal_table(view)
with st.container(key="headline"):
    st.markdown(headline(view, complaints))

ui.kpi_row(view, all_reviews, selection.active)

st.subheader("Where to look first")
level = st.segmented_control("Rank by", ["Product classes", "Products"], default="Product classes",
                             required=True, label_visibility="collapsed", key="overview_level")
if level == "Products":
    ranked = metrics.group_table(view, "product_id", benchmark="product_class", min_reviews=20)
    id_column, id_label, extra = "product_id", "Product ID", {"product_class": "Class"}
    note = "Products with at least 20 reviews, each compared with its own product class."
else:
    ranked = metrics.group_table(view, "product_class", min_reviews=20)
    id_column, id_label, extra = "product_class", "Class", {}
    note = "Classes with at least 20 reviews, each compared with the whole selection."
ranked = ranked[ranked["excess"] > 0].head(6)
if ranked.empty:
    st.info("Nothing with 20 or more reviews has more 1–2 star ratings than its benchmark.")
else:
    ui.priority_table(ranked, id_column, id_label, key="overview_priority", extra=extra)
st.caption(f"{note} Rows with clear evidence come first, then those with the most extra 1–2 star reviews.")
st.page_link("views/products.py", label="Open product profiles", icon=":material/arrow_forward:")

present = complaints[complaints["reviews"] > 0]
if not present.empty:
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("How often each complaint appears")
        charts.show(charts.hbar(
            present["complaint"], present["share"], colour=charts.BLUE,
            text=[f"{v:.1%}" for v in present["share"]],
            hover=[f"{c}<br><b>{n:,}</b> reviews" for c, n in zip(present["complaint"], present["reviews"])],
        ), "overview_frequency")
        st.caption("Share of written reviews that mention it, at any star rating.")
    with right:
        st.subheader("How badly it hurts ratings")
        severity = present[present["reviews"] >= 20].sort_values("low_share", ascending=False)
        if severity.empty:
            st.info("No complaint has 20 or more mentions in this selection.")
        else:
            charts.show(charts.hbar(
                severity["complaint"], severity["low_share"], colour=charts.PINK,
                text=[f"{v:.0%}" for v in severity["low_share"]],
                hover=[f"{c}<br><b>{v:.1%}</b> of {n:,} reviews give 1–2★" for c, v, n in
                       zip(severity["complaint"], severity["low_share"], severity["reviews"])],
            ), "overview_severity")
            st.caption(f"Share of those reviews giving 1 or 2 stars. All reviews here: {view['low'].mean():.0%}.")
    st.page_link("views/complaints.py", label="Break complaints down by product class", icon=":material/arrow_forward:")

st.subheader("Ratings by department")
sizes = view["department"].value_counts()
large = view[view["department"].isin(sizes[sizes >= 20].index)]
if large.empty:
    st.info("A department needs at least 20 reviews to appear here.")
else:
    charts.show(charts.rating_mix(large, "department"), "overview_mix")
    st.caption("Departments with at least 20 reviews, sorted by share of 1–2 star reviews. "
               "Review counts are in brackets.")

st.download_button(
    "Download this view as a brief",
    brief(view, selection, complaints, metrics.group_table(view, "product_class", min_reviews=20)),
    file_name="review-brief.md", mime="text/markdown", icon=":material/download:", on_click="ignore",
)
