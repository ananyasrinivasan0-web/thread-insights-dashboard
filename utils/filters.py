"""Global sidebar filters.

The widgets are drawn from app.py, so a selection stays in place when the user
changes page, and each one is mirrored into the URL so a filtered view can be
shared as a link.
"""
from dataclasses import dataclass

import pandas as pd
import streamlit as st

FILTER_KEYS = ("department", "class", "division", "age")


@dataclass(frozen=True)
class Selection:
    departments: tuple = ()
    classes: tuple = ()
    divisions: tuple = ()
    ages: tuple = ()

    @property
    def active(self) -> bool:
        return bool(self.departments or self.classes or self.divisions or self.ages)

    def describe(self) -> list:
        chips = []
        for name, values in (("Department", self.departments), ("Class", self.classes),
                             ("Division", self.divisions), ("Age", self.ages)):
            if values:
                shown = ", ".join(values[:3]) + (f" +{len(values) - 3}" if len(values) > 3 else "")
                chips.append(f"{name}: {shown}")
        return chips


def apply(df: pd.DataFrame, selection: Selection) -> pd.DataFrame:
    """An empty list means "everything", so nothing is hidden by default."""
    mask = pd.Series(True, index=df.index)
    if selection.departments:
        mask &= df["department"].isin(selection.departments)
    if selection.classes:
        mask &= df["product_class"].isin(selection.classes)
    if selection.divisions:
        mask &= df["division"].isin(selection.divisions)
    if selection.ages:
        mask &= df["age_band"].isin(selection.ages)
    return df[mask]


def clear() -> None:
    for key in FILTER_KEYS:
        st.session_state[key] = []


def render_sidebar(df: pd.DataFrame) -> Selection:
    with st.sidebar:
        st.markdown("**Filters**")
        departments = st.multiselect(
            "Department", sorted(df["department"].unique()), key="department",
            placeholder="All departments", bind="query-params",
        )
        scoped = df[df["department"].isin(departments)] if departments else df
        class_options = sorted(scoped["product_class"].unique())
        # Drop classes that no longer belong to the chosen departments.
        chosen = st.session_state.get("class")
        if chosen and any(c not in class_options for c in chosen):
            st.session_state["class"] = [c for c in chosen if c in class_options]
        classes = st.multiselect(
            "Product class", class_options, key="class", placeholder="All classes", bind="query-params",
        )
        divisions = st.multiselect(
            "Size division", sorted(df["division"].unique()), key="division",
            placeholder="All divisions", bind="query-params",
        )
        ages = st.pills("Reviewer age", list(df["age_band"].cat.categories), selection_mode="multi",
                        key="age", bind="query-params", help="Leave empty to include every age.")
        selection = Selection(tuple(departments), tuple(classes), tuple(divisions), tuple(ages))
        st.button("Clear filters", on_click=clear, disabled=not selection.active,
                  icon=":material/filter_alt_off:", width="stretch")
    return selection
