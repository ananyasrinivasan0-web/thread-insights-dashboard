import streamlit as st, plotly.express as px, plotly.graph_objects as go
from utils.data import load_data,filter_data
from utils.common import page_setup,no_data
from utils.style import section,insight_card,chart_theme,PINK,PLUM,BLUE,TAN
df=filter_data(load_data()); no_data(df)
page_setup("02 / CUSTOMER PROFILE","Understand the customer behind the review","Explore the age profile of reviewers, compare satisfaction across cohorts and see where advocacy is strongest.")
age=df[df["Age"].notna()]
ag=df[df["Age Group"]!="Not stated"].groupby("Age Group",observed=False).agg(reviews=("Rating","count"),rating=("Rating","mean"),recommend=("Recommended IND","mean")).reindex(["Under 25","25–34","35–44","45–54","55–64","65+"]).reset_index()
a,b=st.columns(2)
with a:
    section("The age curve","A view of review participation by reviewer age.","CUSTOMER MIX")
    fig=px.histogram(age,x="Age",nbins=28,color_discrete_sequence=[PINK],opacity=.92)
    fig.update_traces(marker_line_width=0)
    fig.update_layout(bargap=.08)
    st.plotly_chart(chart_theme(fig,345),use_container_width=True)
with b:
    section("Cohort contribution","How many rated reviews each age segment contributes.","SEGMENT SCALE")
    fig=px.bar(ag,x="Age Group",y="reviews",color="rating",color_continuous_scale=["#732553","#85A3B2","#FF5C8D"],hover_data={"rating":":.2f"})
    fig.update_layout(coloraxis_colorbar=dict(title="Avg rating",thickness=10,len=.7))
    st.plotly_chart(chart_theme(fig,345),use_container_width=True)
st.markdown("")
section("Satisfaction by age cohort","The heatmap uses each cohort's percentage mix, making groups comparable even when review counts differ.","RATING COMPOSITION")
valid=df.dropna(subset=["Age Group","Rating"])
cross=valid.groupby(["Age Group","Rating"],observed=False).size().unstack(fill_value=0).reindex(index=["Under 25","25–34","35–44","45–54","55–64","65+"],columns=[1,2,3,4,5],fill_value=0)
pct=cross.div(cross.sum(axis=1).replace(0,1),axis=0)*100
fig=px.imshow(pct,aspect="auto",color_continuous_scale=["#1E3442","#732553","#FF5C8D"],text_auto=".0f",
 labels=dict(x="Star rating",y="Customer age cohort",color="Share (%)"))
fig.update_traces(hovertemplate="Age cohort %{y}<br>Rating %{x}<br>%{z:.1f}% of cohort ratings<extra></extra>")
st.plotly_chart(chart_theme(fig,330),use_container_width=True)
section("Advocacy and satisfaction are not identical","Compare average star rating with recommendation rate across cohorts.","COHORT COMPARISON")
cohort=df[df["Age Group"]!="Not stated"].groupby("Age Group",observed=False).agg(avg_rating=("Rating","mean"),recommend=("Recommended IND","mean"),reviews=("Rating","count")).reindex(["Under 25","25–34","35–44","45–54","55–64","65+"]).reset_index()
cohort["recommend"]*=100
fig=go.Figure()
fig.add_trace(go.Bar(x=cohort["Age Group"],y=cohort["recommend"],name="Recommendation rate",marker_color=PINK,opacity=.86))
fig.add_trace(go.Scatter(x=cohort["Age Group"],y=cohort["avg_rating"]*20,name="Average rating (scaled to %)",mode="lines+markers",line=dict(color=BLUE,width=3),marker=dict(size=8)))
fig.update_layout(yaxis_title="Rate / scaled rating (%)",barmode="group",legend=dict(orientation="h",y=1.12))
st.plotly_chart(chart_theme(fig,350),use_container_width=True)
if len(cohort.dropna(subset=["avg_rating"])):
    c=cohort.dropna(subset=["avg_rating"]).sort_values("avg_rating").iloc[0]
    d=cohort.dropna(subset=["recommend"]).sort_values("recommend").iloc[-1]
    x,y=st.columns(2)
    with x: insight_card("COHORT TO UNDERSTAND",f"{c['Age Group']} · {c['avg_rating']:.2f}/5",f"Lowest average rating among cohorts in this view, from {int(c['reviews']):,} rated reviews.")
    with y: insight_card("STRONGEST ADVOCACY",f"{d['Age Group']} · {d['recommend']:.1f}%",f"Recommendation rate among valid responses for this age cohort.")
st.caption("Age describes reviewers who submitted feedback in this dataset; it should not be interpreted as the retailer's full customer demographic.")
