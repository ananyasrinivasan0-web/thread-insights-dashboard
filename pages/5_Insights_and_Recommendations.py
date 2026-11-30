import streamlit as st, pandas as pd, plotly.express as px
from utils.data import load_data,filter_data
from utils.common import page_setup,no_data
from utils.style import section,insight_card,chart_theme,PINK,PLUM,BLUE
df=filter_data(load_data()); no_data(df)
page_setup("05 / STRATEGIC SIGNALS","From feedback to focused action","A live decision brief: the strongest patterns in the selected data, why they matter and what to investigate next.")
rated=df.dropna(subset=["Rating"]); rec=df["Recommended IND"].dropna()
avg=rated["Rating"].mean(); low=rated["Rating"].le(2).mean()*100 if len(rated) else 0
rec_rate=rec.mean()*100 if len(rec) else 0
dep=df.groupby("Department Name_Display").agg(reviews=("Rating","count"),avg=("Rating","mean"),low=("Rating",lambda s:s.le(2).mean()*100)).reset_index()
dep=dep[dep["Department Name_Display"]!="Not stated"]
cl=df.groupby(["Department Name_Display","Class Name_Display"]).agg(reviews=("Rating","count"),avg=("Rating","mean"),low=("Rating",lambda s:s.le(2).mean()*100)).reset_index()
cl=cl[(cl["Department Name_Display"]!="Not stated")&(cl["Class Name_Display"]!="Not stated")]
st.markdown("")
m1,m2,m3=st.columns(3)
with m1: st.metric("PORTFOLIO RATING",f"{avg:.2f} / 5" if avg==avg else "—")
with m2: st.metric("LOW-RATING EXPOSURE",f"{low:.1f}%")
with m3: st.metric("RECOMMENDATION RATE",f"{rec_rate:.1f}%")
st.markdown("")
section("The signals worth your attention","Ranked using current review volume and rating outcomes. Each item includes its evidence base.","EXECUTIVE READOUT")
cards=[]
if len(dep):
    largest=dep.sort_values("reviews",ascending=False).iloc[0]
    cards.append(("01 / REACH",f"{largest['Department Name_Display']} owns the largest feedback footprint",f"{int(largest['reviews']):,} rated reviews in this view. Prioritise this department for broad voice-of-customer monitoring because it represents the largest visible feedback pool."))
    stable=dep[dep["reviews"]>=max(20,dep["reviews"].quantile(.25))]
    if len(stable):
        weakest=stable.sort_values("avg").iloc[0]
        cards.append(("02 / SATISFACTION",f"{weakest['Department Name_Display']} has the lowest mean rating",f"{weakest['avg']:.2f}/5 across {int(weakest['reviews']):,} rated reviews. Break the department into product classes and inspect the review language before deciding on a corrective action."))
eligible=cl[cl["reviews"]>=20]
if len(eligible):
    risk=eligible.sort_values(["low","reviews"],ascending=[False,False]).iloc[0]
    cards.append(("03 / QUALITY WATCH",f"{risk['Class Name_Display']} has the highest low-star share",f"{risk['low']:.1f}% 1–2 star reviews across {int(risk['reviews']):,} ratings. Validate the recurring complaint themes and compare similar products before escalating."))
if low>0:
    cards.append(("04 / CUSTOMER FRICTION",f"{low:.1f}% of ratings are 1–2 stars",f"Use the review explorer to isolate these low-rating reviews. Group recurring themes such as fit, fabric feel or construction only when the text supports them."))
for i in range(0,len(cards),2):
    cols=st.columns(2)
    for col,item in zip(cols,cards[i:i+2]):
        with col: insight_card(*item)
st.markdown("")
section("A practical investigation sequence","Move from the broadest evidence to a testable product question.","RECOMMENDED WORKFLOW")
steps=[
("01","Locate the signal","Start with the department or class with the largest review count or highest low-star share."),
("02","Read the underlying reviews","Inspect a sample of original customer comments. Separate fit, sizing, fabric, style and construction only where the wording supports it."),
("03","Check consistency","Compare the pattern across age cohorts and adjacent classes. Confirm the signal is not driven by a very small sample."),
("04","Close the loop","Share representative review evidence with merchandising and product teams; define what additional data would confirm a business impact.")
]
cols=st.columns(4)
for col,(num,title,body) in zip(cols,steps):
    with col: insight_card(f"STEP {num}",title,body)
st.markdown("")
section("Department priority matrix","High review volume paired with high low-star share can help focus investigation effort.","PRIORITISATION")
if len(dep):
    medn=dep["reviews"].median(); medlow=dep["low"].median()
    fig=px.scatter(dep,x="reviews",y="low",size="reviews",color="avg",hover_name="Department Name_Display",size_max=54,color_continuous_scale=["#732553","#85A3B2","#FF5C8D"],range_color=[3.5,4.5],hover_data={"avg":":.2f","low":":.1f","reviews":":,"})
    fig.add_vline(x=medn,line_dash="dot",line_color=BLUE); fig.add_hline(y=medlow,line_dash="dot",line_color=BLUE)
    fig.update_xaxes(title="Rated review volume"); fig.update_yaxes(title="1–2 star share (%)")
    st.plotly_chart(chart_theme(fig,400),use_container_width=True)
st.caption("This page produces analytical leads, not causal conclusions. The dataset does not include sales, returns, stock, product attributes or review dates; commercial impact and trends cannot be established from these reviews alone.")
with st.expander("How the indicators are calculated"):
    st.write("Average rating is the mean of valid 1–5 star ratings. Low-rating exposure is the share of valid ratings equal to 1 or 2. Recommendation rate is the mean of valid binary recommendation responses. Department/class signals are calculated on the current filter selection. A 20-review minimum is used for class-level watchlist signals.")
