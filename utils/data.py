import streamlit as st
import pandas as pd
import numpy as np

DATA_PATH = "data/clothing_reviews.csv"
AGE_ORDER = ["Under 25","25–34","35–44","45–54","55–64","65+","Not stated"]

@st.cache_data(show_spinner="Preparing customer review data…")
def load_data():
    df = pd.read_csv(DATA_PATH)
    df.columns = [c.strip() for c in df.columns]
    df = df.drop(columns=["Unnamed: 0"], errors="ignore")
    required = ["Clothing ID","Age","Title","Review Text","Rating","Recommended IND",
                "Positive Feedback Count","Division Name","Department Name","Class Name"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Dataset is missing expected columns: " + ", ".join(missing))
    for c in ["Age","Rating","Recommended IND","Positive Feedback Count","Clothing ID"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in ["Title","Review Text","Division Name","Department Name","Class Name"]:
        df[c] = df[c].fillna("").astype(str).str.strip()
    df["Age"] = df["Age"].where(df["Age"].between(1,110))
    df["Rating"] = df["Rating"].where(df["Rating"].between(1,5))
    df["Recommended IND"] = df["Recommended IND"].where(df["Recommended IND"].isin([0,1]))
    df["Positive Feedback Count"] = df["Positive Feedback Count"].clip(lower=0).fillna(0)
    df["Age Group"] = pd.cut(df["Age"], bins=[0,24,34,44,54,64,120],
        labels=AGE_ORDER[:-1], include_lowest=True).astype("object")
    df["Age Group"] = df["Age Group"].where(df["Age Group"].notna(), "Not stated")
    df["Rating Sentiment"] = np.select([df["Rating"].le(2),df["Rating"].eq(3),df["Rating"].ge(4)],
        ["Negative","Neutral","Positive"], default="Unrated")
    df["Review Text Clean"] = (df["Title"] + " " + df["Review Text"]).str.lower()
    df["Review Text Clean"] = df["Review Text Clean"].str.replace(r"[^a-z\s']", " ", regex=True).str.replace(r"\s+"," ",regex=True).str.strip()
    for c in ["Division Name","Department Name","Class Name"]:
        df[c+"_Display"] = df[c].replace("", "Not stated")
    return df

def filter_data(df):
    st.sidebar.markdown("## Refine the analysis")
    st.sidebar.caption("FILTERS APPLY ACROSS ALL VIEWS")
    divisions = sorted(df["Division Name_Display"].unique())
    selected_div = st.sidebar.multiselect("Division", divisions, default=divisions, key="flt_div")
    d1 = df[df["Division Name_Display"].isin(selected_div)]
    departments = sorted(d1["Department Name_Display"].unique())
    selected_dep = st.sidebar.multiselect("Department", departments, default=departments, key="flt_dep")
    d2 = d1[d1["Department Name_Display"].isin(selected_dep)]
    classes = sorted(d2["Class Name_Display"].unique())
    selected_cls = st.sidebar.multiselect("Product class", classes, default=classes, key="flt_cls")
    ages = AGE_ORDER
    selected_age = st.sidebar.multiselect("Customer age", ages, default=ages, key="flt_age")
    ratings = st.sidebar.multiselect("Star rating", [1,2,3,4,5], default=[1,2,3,4,5], key="flt_rating")
    rec = st.sidebar.selectbox("Recommendation", ["All responses","Recommended","Not recommended"], key="flt_rec")
    out = d2[
        d2["Class Name_Display"].isin(selected_cls)
        & d2["Age Group"].isin(selected_age)
        & (d2["Rating"].isna() | d2["Rating"].isin(ratings))
    ]
    if rec == "Recommended": out = out[out["Recommended IND"] == 1]
    elif rec == "Not recommended": out = out[out["Recommended IND"] == 0]
    st.sidebar.markdown("---")
    st.sidebar.markdown(f'<div class="filter-count"><b>{len(out):,}</b><span>reviews in current view</span></div>', unsafe_allow_html=True)
    if st.sidebar.button("↺  Reset all filters", use_container_width=True):
        for k in ["flt_div","flt_dep","flt_cls","flt_age","flt_rating","flt_rec"]:
            st.session_state.pop(k, None)
        st.rerun()
    return out
