import pandas as pd
import streamlit as st

from utils import charts, metrics, ui

ORDERS = {
    "Needs attention": None,
    "Highest rated": (["rating", "reviews"], [False, False]),
    "Lowest rated": (["rating", "reviews"], [True, False]),
    "Most reviewed": (["reviews", "rating"], [False, False]),
}


def pick_from_table() -> None:
    """Clicking a table row opens that product."""
    rows = st.session_state["product_table"]["selection"]["rows"]
    ids = st.session_state.get("_product_ids", [])
    if rows and rows[0] < len(ids):
        st.session_state["product_id"] = ids[rows[0]]


all_reviews, view, selection = ui.context()

ui.page_header("Products", "Rank individual items, then open one to see what its reviewers say.")
ui.filter_summary(all_reviews, view, selection)
ui.require_data(view, selection)

controls = st.columns([1.4, 1], gap="large", vertical_alignment="bottom")
with controls[0]:
    order = st.segmented_control("Sort by", list(ORDERS), default="Needs attention", required=True, key="product_order",
                                 wrap=True)  # wraps instead of scrolling off-screen on phones
with controls[1]:
    minimum = st.slider("Minimum reviews per product", 5, 100, 20, step=5, key="product_minimum")

table = metrics.group_table(view, "product_id", benchmark="product_class", min_reviews=minimum)
if table.empty:
    st.info(f"No product has {minimum} or more reviews in this selection. Lower the minimum or remove a filter.")
    st.stop()
if ORDERS[order]:  # "Needs attention" is the order group_table already returns
    columns, ascending = ORDERS[order]
    table = table.sort_values(columns, ascending=ascending, ignore_index=True)
ids = [int(i) for i in table["product_id"]]
st.session_state["_product_ids"] = ids

ui.priority_table(table, "product_id", "Product ID", key="product_table", extra={"product_class": "Class"},
                  on_select=pick_from_table, selection_mode="single-row", height=388)
left, right = st.columns([3, 1], vertical_alignment="center")
left.caption(f"{len(table):,} products. Select a row to open its profile. Benchmark = the 1–2 star share of the "
             "product's class within the current filters.")
export = table.rename(columns={"low_share": "low_star_share", "ci_low": "low_star_95_lower",
                               "ci_high": "low_star_95_upper", "excess": "extra_low_ratings",
                               "complaint": "top_complaint"})
right.download_button("Download table (CSV)", ui.to_csv(export), "products.csv", "text/csv",
                      icon=":material/download:", on_click="ignore", width="stretch")

st.divider()
if st.session_state.get("product_id") not in ids:
    st.session_state["product_id"] = ids[0]
labels = {int(r.product_id): f"Product {r.product_id} ({r.product_class}, {r.reviews:,} reviews)"
          for r in table.itertuples()}
chosen = st.selectbox("Product profile", ids, format_func=labels.get, key="product_id")

item = view[view["product_id"] == chosen]
row = table[table["product_id"] == chosen].iloc[0]
peers = view[view["product_class"] == row["product_class"]]
stats, peer_stats = metrics.headline_stats(item), metrics.headline_stats(peers)

st.subheader(f"Product {chosen}, {row['product_class']}")
low_range = f"95% range {row['ci_low']:.0%} to {row['ci_high']:.0%}"
with st.container(horizontal=True, gap="small"):
    note = f"vs {row['product_class']} average"
    st.metric("Reviews", f"{stats['reviews']:,}", border=True, width="stretch", height="stretch")
    st.metric("Average rating", f"{stats['rating']:.2f}", f"{stats['rating'] - peer_stats['rating']:+.2f}",
              border=True, width="stretch", height="stretch", delta_description=note)
    st.metric("Would recommend", f"{stats['recommend']:.0%}",
              f"{(stats['recommend'] - peer_stats['recommend']) * 100:+.0f} pts", border=True, width="stretch", height="stretch",
              delta_description=note)
    st.metric("1–2 star reviews", f"{stats['low']:.0%}", f"{(stats['low'] - peer_stats['low']) * 100:+.0f} pts",
              delta_color="inverse", help=low_range, border=True, width="stretch", height="stretch", delta_description=note)

st.markdown(f"**Sizing.** {metrics.sizing_verdict(item)}")

left, right = st.columns([1, 1.5], gap="large")
with left:
    st.markdown("**Star ratings**")
    counts = item["rating"].value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)
    charts.show(charts.columns(
        [f"{s}★" for s in counts.index], counts.values, text=counts.values,
        colour=[charts.RATING_COLOURS[s] for s in counts.index], height=320,
        hover=[f"{n} reviews gave {s}★" for s, n in counts.items()],
    ), "product_ratings")
with right:
    st.markdown(f"**Complaints compared with other {row['product_class']}**")
    mine = metrics.signal_table(item).set_index("complaint")
    others = metrics.signal_table(peers[peers["product_id"] != chosen]).set_index("complaint")
    names = mine[mine["reviews"] > 0].sort_values("share", ascending=False).head(6).index.tolist()
    if not names:
        st.info("No tracked complaint appears in this product's reviews.")
    elif others["share"].isna().all():
        charts.show(charts.hbar(names, mine.loc[names, "share"], text=[f"{v:.0%}" for v in mine.loc[names, "share"]]),
                    "product_complaints")
        st.caption("There are no other products in this class to compare with under the current filters.")
    else:
        charts.show(charts.grouped(
            names, {f"Product {chosen}": mine.loc[names, "share"], "Rest of class": others.loc[names, "share"]},
            height=320, horizontal=True), "product_complaints")

st.markdown("**What reviewers say**")
critical_tab, positive_tab = st.tabs(["Critical (1–3 stars)", "Positive (4–5 stars)"])
for tab, rows, empty in (
    (critical_tab, item[item["rating"] <= 3], "No 1–3 star reviews for this product."),
    (positive_tab, item[item["rating"] >= 4], "No 4–5 star reviews for this product."),
):
    with tab:
        picks = rows[rows["has_text"]].sort_values(["helpful", "rating"], ascending=[False, True]).head(3)
        if picks.empty:
            st.info(empty)
        else:
            st.caption("The three marked most helpful by other shoppers.")
            ui.review_cards(picks)
