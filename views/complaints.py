import streamlit as st

from utils import charts, metrics, ui
from utils.signals import COMPILED, LABELS


@st.cache_data(show_spinner="Comparing the wording of low and high ratings…", max_entries=20)
def terms_for(selection_key, _view):
    return metrics.distinctive_terms(_view)


all_reviews, view, selection = ui.context()

ui.page_header("Complaints and sizing", "What goes wrong, in which product classes, and in the customer's own words.")
ui.filter_summary(all_reviews, view, selection)
ui.require_data(view, selection)

complaints = metrics.signal_table(view)
present = complaints[complaints["reviews"] > 0]
if present.empty:
    st.info("No tracked complaint appears in these reviews. Broaden the filters to see more.")
    st.stop()

by_class, fit, wording, evidence = st.tabs(["By product class", "Sizing", "Wording", "Read examples"])

with by_class:
    st.subheader("Share of written reviews mentioning each complaint")
    minimum = st.segmented_control("Show classes with at least this many written reviews", [25, 100, 500],
                                   default=100, required=True, key="heat_minimum")
    shares, sizes = metrics.signal_by_group(view, "product_class", minimum)
    if shares.empty:
        st.info("No product class is that large in this selection. Choose a lower number.")
    else:
        shares = shares.loc[sizes.sort_values(ascending=False).index, present["complaint"]]
        charts.show(charts.heatmap(shares), "heat_class")
        st.caption("Numbers are percentages. Classes are ordered from most to least reviewed. "
                   "Darker pink means the complaint comes up more often.")
        with st.expander("View as a table"):
            table = (shares * 100).round(1)
            table.insert(0, "Written reviews", sizes.loc[table.index])
            st.dataframe(table, width="stretch")
            st.download_button("Download (CSV)", ui.to_csv(table.reset_index()), "complaints-by-class.csv",
                               "text/csv", on_click="ignore")

with fit:
    st.subheader("Does it run small or large?")
    st.markdown(metrics.sizing_verdict(view))
    sizes = metrics.sizing_table(view, "product_class", min_reviews=100)
    if sizes.empty:
        st.info("A class needs at least 100 written reviews to appear here. Broaden the filters.")
    else:
        charts.show(charts.sizing(sizes, "product_class"), "sizing_chart")
        st.caption("Share of each class's written reviews. Classes at the top lean small; at the bottom, large. "
                   "A complaint about one body area, such as “too tight in the arms”, also counts.")
        with st.expander("View as a table, including “true to size” mentions"):
            shown = sizes.assign(small=sizes["small"] * 100, large=sizes["large"] * 100, true=sizes["true"] * 100)
            st.dataframe(
                shown[["product_class", "reviews", "small", "large", "true"]], hide_index=True, width="stretch",
                column_config={
                    "product_class": "Class", "reviews": "Written reviews",
                    "small": st.column_config.NumberColumn("Small or tight", format="%.1f%%"),
                    "large": st.column_config.NumberColumn("Large or loose", format="%.1f%%"),
                    "true": st.column_config.NumberColumn("True to size", format="%.1f%%"),
                })

with wording:
    st.subheader("Words that separate low ratings from high ones")
    low, high = terms_for(selection, view)
    if low.empty and high.empty:
        st.info("This needs at least 30 reviews with 1–2 stars and 30 with 4–5 stars.")
    else:
        n_low = int((view["has_text"] & view["low"]).sum())
        n_high = int((view["has_text"] & (view["rating"] >= 4)).sum())
        left, right = st.columns(2, gap="large")
        for column, frame, count, total, title, colour, key in (
            (left, low, "low_reviews", n_low, "Typical of 1–2 star reviews", charts.PINK, "words_low"),
            (right, high, "high_reviews", n_high, "Typical of 4–5 star reviews", charts.BLUE, "words_high"),
        ):
            with column:
                st.markdown(f"**{title}**")
                if frame.empty:
                    st.info("Nothing stands out.")
                    continue
                share = frame[count] / total
                charts.show(charts.hbar(
                    frame["phrase"], share, colour=colour, text=[f"{v:.1%}" for v in share],
                    hover=[f"“{r.phrase}”<br>{r.low_reviews:,} low-star and {r.high_reviews:,} high-star reviews"
                           for r in frame.itertuples()],
                ), key)
        st.caption("Bars show the share of that rating group using the phrase. Phrases are ordered by how strongly "
                   "they distinguish the two groups, not by frequency. Three-star reviews are left out.")

with evidence:
    st.subheader("Read the reviews behind a complaint")
    options = present["key"].tolist()
    counts = dict(zip(present["key"], present["reviews"]))
    left, right = st.columns([2, 1], gap="large", vertical_alignment="bottom")
    key = left.selectbox("Complaint", options, format_func=lambda k: f"{LABELS[k]} ({counts[k]:,} reviews)",
                         key="evidence_signal")
    group = right.segmented_control("Rating", ["All", "1–3 stars", "4–5 stars"], default="All", required=True,
                                    key="evidence_rating")
    rows = view[view[f"sig_{key}"]]
    if group == "1–3 stars":
        rows = rows[rows["rating"] <= 3]
    elif group == "4–5 stars":
        rows = rows[rows["rating"] >= 4]
    happy = view[view[f"sig_{key}"]]["rating"].ge(4).mean()
    st.caption(f"{happy:.0%} of reviews with this complaint still give 4 or 5 stars, "
               "so average ratings alone would hide it. Matching words are highlighted.")
    if rows.empty:
        st.info("No reviews match that rating group.")
    else:
        ui.review_cards(rows.sort_values("helpful", ascending=False).head(5), COMPILED[key])
