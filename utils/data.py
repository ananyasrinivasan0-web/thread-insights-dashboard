"""Load the review file and prepare it once per server process."""
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.signals import SIGNALS, find_signals, normalise, says_true_to_size

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "clothing_reviews.csv"

AGE_BINS = [0, 24, 34, 44, 54, 64, 200]
AGE_LABELS = ["18–24", "25–34", "35–44", "45–54", "55–64", "65+"]
UNKNOWN = "Not stated"

COLUMNS = {
    "Clothing ID": "product_id",
    "Age": "age",
    "Title": "title",
    "Review Text": "text",
    "Rating": "rating",
    "Recommended IND": "recommended",
    "Positive Feedback Count": "helpful",
    "Division Name": "division",
    "Department Name": "department",
    "Class Name": "product_class",
}

SIGNAL_COLUMNS = [f"sig_{key}" for key in SIGNALS]


def prepare(raw: pd.DataFrame) -> pd.DataFrame:
    raw = raw.rename(columns=lambda c: c.strip())
    missing = [c for c in COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError("Dataset is missing expected columns: " + ", ".join(missing))

    df = raw[list(COLUMNS)].rename(columns=COLUMNS)
    for column in ["product_id", "age", "rating", "recommended", "helpful"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    usable = df["rating"].between(1, 5) & df["recommended"].isin([0, 1]) & df["product_id"].notna()
    df = df[usable].reset_index(drop=True)
    df["helpful"] = df["helpful"].fillna(0).clip(lower=0)
    for column in ["product_id", "rating", "recommended", "helpful"]:
        df[column] = df[column].astype(int)

    for column in ["title", "text"]:
        df[column] = df[column].fillna("").astype(str).str.strip()
    for column in ["division", "department", "product_class"]:
        df[column] = df[column].fillna("").astype(str).str.strip().replace("", UNKNOWN)
    df["division"] = df["division"].replace("Initmates", "Intimates")  # typo in the source file

    df["age_band"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS)

    full_text = [normalise(f"{title}. {text}" if title else text) for title, text in zip(df["title"], df["text"])]
    found = [find_signals(t) for t in full_text]
    for key in SIGNALS:
        df[f"sig_{key}"] = [key in f for f in found]
    df["has_text"] = [bool(t) for t in full_text]
    df["has_problem"] = [bool(f) for f in found]
    df["true_to_size"] = [says_true_to_size(t) for t in full_text]
    df["low"] = df["rating"] <= 2
    return df


@st.cache_data(show_spinner="Reading and tagging the reviews (first visit only)…")
def load_reviews() -> pd.DataFrame:
    return prepare(pd.read_csv(DATA_PATH))
