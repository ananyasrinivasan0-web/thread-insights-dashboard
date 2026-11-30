import streamlit as st

st.set_page_config(
    page_title="Thread Insights | Retail Intelligence",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.sidebar.markdown("""
<div style="padding:.6rem .65rem 1.1rem;border-bottom:1px solid rgba(233,216,200,.12);margin-bottom:.75rem">
  <div style="font:800 1.05rem Manrope,sans-serif;letter-spacing:-.04em;color:#E9D8C8">THREAD<span style="color:#FF5C8D">.</span></div>
  <div style="font:600 .58rem 'DM Sans',sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#85A3B2;margin-top:.25rem">Retail intelligence</div>
</div>
""", unsafe_allow_html=True)

pages = [
    st.Page("pages/0_Overview.py", title="Overview", icon="✳", default=True),
    st.Page("pages/1_Executive_Overview.py", title="Portfolio pulse", icon="📊"),
    st.Page("pages/2_Customer_Insights.py", title="Customer segments", icon="👥"),
    st.Page("pages/3_Product_Performance.py", title="Category intelligence", icon="🧥"),
    st.Page("pages/4_Voice_of_Customer.py", title="Review intelligence", icon="💬"),
    st.Page("pages/5_Insights_and_Recommendations.py", title="Strategic signals", icon="✨"),
]
selected_page = st.navigation(pages, position="sidebar")
selected_page.run()
