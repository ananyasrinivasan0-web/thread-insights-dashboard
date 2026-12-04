import streamlit as st

from utils import charts, metrics, ui

LEVELS = {"Departments": "department", "Product classes": "product_class", "Products": "product_id"}

all_reviews, view, selection = ui.context()

ui.page_header("Compare", "Put two departments, classes or products side by side and check whether the gap is real.")
ui.filter_summary(all_reviews, view, selection)
ui.require_data(view, selection)

level = st.segmented_control("Compare", list(LEVELS), default="Product classes", required=True, key="compare_level")
column = LEVELS[level]
counts = view[column].value_counts()
options = [o for o in counts[counts >= 10].index.tolist()]
if len(options) < 2:
    st.info(f"At least two {level.lower()} with 10 or more reviews are needed. Remove a filter to continue.")
    st.stop()


def label(value) -> str:
    name = f"Product {value}" if column == "product_id" else str(value)
    return f"{name} ({counts[value]:,} reviews)"


left, right = st.columns(2, gap="large")
first = left.selectbox("First", options, index=0, format_func=label, key=f"compare_a_{column}")
second = right.selectbox("Second", options, index=1, format_func=label, key=f"compare_b_{column}")
if first == second:
    st.info("Choose two different items to compare.")
    st.stop()

name_a, name_b = (f"Product {v}" if column == "product_id" else str(v) for v in (first, second))
a, b = view[view[column] == first], view[view[column] == second]
stats_a, stats_b = metrics.headline_stats(a), metrics.headline_stats(b)

st.subheader("Is the difference real?")
verdicts = []
for title, field, better in (("Would recommend", "recommended", "higher"), ("1–2 star reviews", "low", "lower")):
    diff, lower, upper = metrics.rate_difference(int(a[field].sum()), len(a), int(b[field].sum()), len(b))
    if lower > 0 or upper < 0:
        leader = name_a if (diff > 0) == (better == "higher") else name_b
        verdict = f"**{leader} does better.** The gap is unlikely to be chance."
    else:
        verdict = "**Too close to call.** The gap could easily be chance."
    verdicts.append((title, a[field].mean(), b[field].mean(), diff, lower, upper, verdict))

for column_box, (title, rate_a, rate_b, diff, lower, upper, verdict) in zip(st.columns(2, gap="large"), verdicts):
    with column_box.container(border=True):
        st.markdown(f"**{title}**")
        one, two = st.columns(2)
        one.metric(name_a, f"{rate_a:.1%}")
        two.metric(name_b, f"{rate_b:.1%}")
        st.markdown(verdict)
        st.caption(f"{name_a} minus {name_b}: {diff * 100:+.1f} points (95% range {lower * 100:+.1f} to {upper * 100:+.1f}).")

st.caption(f"Average rating: {name_a} {stats_a['rating']:.2f}, {name_b} {stats_b['rating']:.2f}. "
           f"Reviews: {stats_a['reviews']:,} and {stats_b['reviews']:,}.")

left, right = st.columns([1, 1.25], gap="large")
with left:
    st.subheader("Rating mix")
    stars = [1, 2, 3, 4, 5]
    charts.show(charts.grouped(
        [f"{s}★" for s in stars],
        {name_a: a["rating"].value_counts(normalize=True).reindex(stars, fill_value=0),
         name_b: b["rating"].value_counts(normalize=True).reindex(stars, fill_value=0)},
        height=420), "compare_ratings")
with right:
    st.subheader("Complaints")
    table_a = metrics.signal_table(a).set_index("complaint")
    table_b = metrics.signal_table(b).set_index("complaint")
    order = (table_a["share"].fillna(0) + table_b["share"].fillna(0)).sort_values(ascending=False)
    names = order[order > 0].index.tolist()
    if not names:
        st.info("Neither has a tracked complaint.")
    else:
        charts.show(charts.grouped(
            names, {name_a: table_a.loc[names, "share"], name_b: table_b.loc[names, "share"]},
            height=420, horizontal=True), "compare_complaints")

st.markdown(f"**Sizing, {name_a}.** {metrics.sizing_verdict(a)}")
st.markdown(f"**Sizing, {name_b}.** {metrics.sizing_verdict(b)}")
