import pandas as pd
import streamlit as st

from utils import charts, metrics, ui

all_reviews, view, selection = ui.context()

ui.page_header("Customers", "Who writes reviews, what they buy and whether satisfaction differs by age.")
ui.filter_summary(all_reviews, view, selection)
ui.require_data(view, selection)

ages = metrics.age_table(view)
if ages.empty:
    st.info("No reviewer ages are available for this selection.")
    st.stop()

sizeable = ages[ages["reviews"] >= 30]
if len(sizeable) >= 2:
    lowest = sizeable.loc[sizeable["recommend"].idxmin()]
    highest = sizeable.loc[sizeable["recommend"].idxmax()]
    spread = (highest["recommend"] - lowest["recommend"]) * 100
    size = "small" if spread < 8 else "noticeable"
    with st.container(key="headline"):
        st.markdown(f"Differences between age groups are **{size}**: recommendation runs from "
                    f"**{lowest['recommend']:.0%}** ({lowest['age_band']}) to **{highest['recommend']:.0%}** "
                    f"({highest['age_band']}), a gap of {spread:.0f} points.")

one, two, three = st.columns(3, gap="medium")
with one:
    st.subheader("Reviews")
    charts.show(charts.columns(
        ages["age_band"], ages["reviews"], height=300,
        hover=[f"Age {r.age_band}<br><b>{r.reviews:,}</b> reviews" for r in ages.itertuples()],
    ), "age_volume")
    st.caption("Number of reviews by reviewer age.")
with two:
    st.subheader("Would recommend")
    charts.show(charts.dot_interval(
        ages["age_band"], ages["recommend"], ages["rec_low"], ages["rec_high"],
        reference=view["recommended"].mean(), height=300), "age_recommend")
    st.caption("Lines show the 95% range; the dashed line is the selection average.")
with three:
    st.subheader("Average rating")
    errors = ages["rating_err"].fillna(0)
    charts.show(charts.dot_interval(
        ages["age_band"], ages["rating"], (ages["rating"] - errors).clip(lower=1),
        (ages["rating"] + errors).clip(upper=5), reference=view["rating"].mean(), fmt=".2f", height=300), "age_rating")
    st.caption("The axis is zoomed in, so small gaps look larger.")

st.subheader("What each age group reviews")
mix = pd.crosstab(view["age_band"], view["department"], normalize="index")
sizes_by_department = view["department"].value_counts()
named = [d for d in sizes_by_department.index if d != "Not stated"] or list(sizes_by_department.index)
charts.show(charts.heatmap(mix[named]), "age_departments")
st.caption("Percentage of each age group's reviews by department. Rows are ages.")

st.subheader("What each age group complains about")
shares, sizes = metrics.signal_by_group(view, "age_band", min_reviews=100)
if shares.empty:
    st.info("An age group needs at least 100 written reviews to appear here.")
else:
    order = shares.mean().sort_values(ascending=False).index
    charts.show(charts.heatmap(shares[order]), "age_complaints")
    st.caption("Percentage of each age group's written reviews mentioning the complaint.")

with st.expander("View the age figures as a table"):
    shown = ages.assign(recommend=ages["recommend"] * 100)
    st.dataframe(shown[["age_band", "reviews", "rating", "recommend"]], hide_index=True, width="stretch",
                 column_config={"age_band": "Age", "reviews": "Reviews",
                                "rating": st.column_config.NumberColumn("Average rating", format="%.2f"),
                                "recommend": st.column_config.NumberColumn("Would recommend", format="%.1f%%")})
st.caption("These are people who chose to leave a review, not all of the retailer's customers.")
