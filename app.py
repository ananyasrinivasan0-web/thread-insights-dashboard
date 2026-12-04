import streamlit as st

st.set_page_config(
    page_title="Thread Insights | Customer review analytics",
    page_icon=":material/checkroom:",
    layout="wide",
    initial_sidebar_state="auto",
)

from utils import data, filters, ui  # noqa: E402  (set_page_config must run first)

ui.inject_css()
st.logo("static/logo.svg", size="large")

page = st.navigation({
    "": [
        st.Page("views/overview.py", title="Overview", icon=":material/space_dashboard:", default=True),
    ],
    "Investigate": [
        st.Page("views/products.py", title="Products", icon=":material/checkroom:"),
        st.Page("views/complaints.py", title="Complaints and sizing", icon=":material/report:"),
        st.Page("views/compare.py", title="Compare", icon=":material/compare_arrows:"),
        st.Page("views/customers.py", title="Customers", icon=":material/groups:"),
    ],
    "Evidence": [
        st.Page("views/reviews.py", title="Reviews", icon=":material/reviews:"),
        st.Page("views/analyzer.py", title="Review analyzer", icon=":material/psychology:"),
        st.Page("views/method.py", title="How it works", icon=":material/help:"),
    ],
})

reviews = data.load_reviews()
selection = filters.render_sidebar(reviews)
st.session_state["_context"] = (reviews, filters.apply(reviews, selection), selection)

page.run()
