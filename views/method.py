import pandas as pd
import streamlit as st

from utils import metrics, ui
from utils.signals import LABELS

all_reviews, _, _ = ui.context()

ui.page_header("How it works", "Definitions, methods and the limits of this data.")

st.subheader("The data")
st.markdown(
    f"""[Women's E-Commerce Clothing Reviews](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews)
from Kaggle: **{len(all_reviews):,} reviews** of **{all_reviews['product_id'].nunique():,} products**.
{int(all_reviews['has_text'].sum()):,} have a title or text and count as “written reviews”; the rest are star ratings only.
{int((all_reviews['text'] == '').sum()):,} have no review text and {int((all_reviews['title'] == '').sum()):,} have no title.
Review text in the source is capped at about 500 characters, so some reviews end mid-sentence.
Blank departments and classes are shown as “Not stated”. The source's misspelling “Initmates” is shown as “Intimates”.

There are **no dates, sales, returns or prices**, so the dashboard cannot show trends over time or commercial impact.
Review counts measure feedback, not sales."""
)

st.subheader("Definitions")
st.markdown(
    """
- **Would recommend:** the share of reviews with the “recommended” box ticked.
- **1–2 star reviews:** the share of reviews rating the item 1 or 2.
- **Benchmark:** the 1–2 star share a row is compared with. Classes are compared with the whole selection; products
  with their own class.
- **Extra low ratings:** actual 1–2 star reviews minus the number expected at the benchmark rate. A large product with
  a slightly high rate can outrank a tiny one with a very high rate.
- **Evidence:** *Clearly above* means the lower end of the 95% Wilson interval is above the benchmark. When many
  products are checked at once, a few will pass by chance, so read the reviews before acting.
"""
)

st.subheader("How complaints are detected")
st.markdown(
    "Each complaint is a short list of word patterns, such as “runs small” or “see-through”. A match is ignored when "
    "a negation sits just before it, as in “not too long”. The patterns miss many phrasings and sometimes catch the "
    "wrong thing, so treat counts as a guide, usually on the low side, and read the highlighted examples."
)
table = metrics.signal_table(all_reviews)
table = table.set_index("key").loc[list(LABELS)].reset_index()
table["low_share"] *= 100
st.dataframe(
    table[["complaint", "reviews", "low_share"]], hide_index=True, width="stretch",
    column_config={"complaint": "Complaint", "reviews": "Reviews mentioning it",
                   "low_share": st.column_config.NumberColumn("Of those, 1–2★", format="%.0f%%")},
)

st.subheader("Other methods")
st.markdown(
    """
- **Wording comparison:** log-odds ratio with an informative prior (Monroe, Colaresi and Quinn, 2008), counting each
  phrase once per review.
- **Comparing two items:** 95% interval for the difference between two proportions (Newcombe's method).
- **Review analyzer:** TF-IDF features with logistic regression. Its test results are shown on that page.
"""
)
