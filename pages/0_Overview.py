import streamlit as st
import pandas as pd
import plotly.express as px
from utils.style import inject_style,hero,section,insight_card,chart_theme,PINK,PLUM,BLUE,TAN
from utils.data import load_data,filter_data
from utils.common import kpis,no_data

inject_style()
all_df=load_data()
df=filter_data(all_df)
no_data(df)
hero("RETAIL CUSTOMER INTELLIGENCE  /  OVERVIEW","Know what customers love. Find what needs attention.",
     "A product-feedback command centre for understanding customer satisfaction, category performance and the language behind every review.")
kpis(df)
st.markdown("")
rated=df.dropna(subset=["Rating"])
positive=rated["Rating"].ge(4).mean()*100 if len(rated) else 0
negative=rated["Rating"].le(2).mean()*100 if len(rated) else 0
recommend=df["Recommended IND"].dropna().mean()*100 if df["Recommended IND"].notna().any() else 0
dep=df[df["Department Name_Display"]!="Not stated"].groupby("Department Name_Display").agg(reviews=("Rating","count"),rating=("Rating","mean"),low=("Rating",lambda s:s.le(2).mean()*100)).reset_index()
top=dep.sort_values("reviews",ascending=False).head(1)
risk=dep[dep["reviews"]>=20].sort_values("low",ascending=False).head(1)
age=df[df["Age Group"]!="Not stated"].groupby("Age Group",observed=False).size().sort_values(ascending=False)
topage=age.index[0] if len(age) else "Not available"
c1,c2,c3=st.columns(3)
with c1: insight_card("CUSTOMER ADVOCACY",f"{recommend:.1f}% recommend",f"{positive:.1f}% of rated feedback is 4–5 stars. Compare these two measures: recommendation intent and star satisfaction are related, but not interchangeable.")
with c2:
    if len(top): insight_card("LARGEST FEEDBACK POOL",str(top.iloc[0]["Department Name_Display"]),f"{int(top.iloc[0]['reviews']):,} rated reviews form the largest department-level feedback pool in this selection.")
    else: insight_card("LARGEST FEEDBACK POOL","Not enough data","Select a broader department range to compare feedback volume.")
with c3:
    if len(risk): insight_card("QUALITY WATCHLIST",str(risk.iloc[0]["Department Name_Display"]),f"{risk.iloc[0]['low']:.1f}% of its rated reviews are 1–2 stars. This is a review signal to investigate, not proof of a product defect.")
    else: insight_card("QUALITY WATCHLIST","No stable signal","At least 20 rated reviews are required for this watchlist.")
st.markdown("")
left,right=st.columns([1.2,1])
with left:
    section("Where feedback is concentrated","Review volume shows where customers are speaking most—not where revenue is highest.","CATEGORY LANDSCAPE")
    if len(dep):
        fig=px.treemap(dep,path=["Department Name_Display"],values="reviews",color="rating",
          color_continuous_scale=["#732553","#85A3B2","#FF5C8D"],range_color=[3.5,4.5],
          hover_data={"reviews":":,", "rating":":.2f","low":":.1f"})
        fig.update_traces(texttemplate="<b>%{label}</b><br>%{value:,} reviews",textfont=dict(size=13),marker=dict(line=dict(color="#142030",width=3)))
        st.plotly_chart(chart_theme(fig,390),use_container_width=True)
    else: st.info("No department categories in this filter selection.")
with right:
    section("Who is contributing feedback?","The age mix of reviewers helps frame the customer segments represented in this dataset.","CUSTOMER PROFILE")
    ag=df[df["Age Group"]!="Not stated"].groupby("Age Group",observed=False).size().reindex(["Under 25","25–34","35–44","45–54","55–64","65+"],fill_value=0).reset_index(name="Reviews")
    fig=px.bar(ag,x="Age Group",y="Reviews",color="Reviews",color_continuous_scale=["#1E3442",BLUE,PINK])
    fig.update_layout(coloraxis_showscale=False); fig.update_traces(marker_line_width=0)
    st.plotly_chart(chart_theme(fig,390),use_container_width=True)
    st.markdown(f'<div class="mini-note">The largest age cohort in the current selection is <b style="color:{PINK}">{topage}</b>. This describes review participation, not the age distribution of all customers.</div>',unsafe_allow_html=True)
st.markdown("")
section("The portfolio at a glance","Use the detail views to move from these top-line signals into segment and product-level diagnosis.","YOUR WORKSPACE")
a,b,c=st.columns(3)
with a: insight_card("01 / PERFORMANCE","Portfolio pulse","Track rating distribution, advocacy and department-level feedback concentration.")
with b: insight_card("02 / CUSTOMERS","Customer segments","Compare age cohorts, satisfaction mix and recommendation behaviour.")
with c: insight_card("03 / PRODUCTS","Category intelligence","Find classes with high review volume, weaker ratings or elevated low-star share.")
d,e=st.columns(2)
with d: insight_card("04 / LANGUAGE","Review intelligence","Explore recurring phrases and differences between written sentiment and star ratings.")
with e: insight_card("05 / ACTION","Strategic signals","Turn the strongest patterns into a prioritised investigation list.")
st.caption("Data note: this dataset contains reviews, not transactions, returns, inventory or revenue. It has no review-date field, so the dashboard does not infer sales or time trends.")
