import streamlit as st, plotly.express as px, plotly.graph_objects as go
from utils.data import load_data,filter_data
from utils.common import page_setup,kpis,no_data
from utils.style import section,insight_card,chart_theme,PINK,PLUM,BLUE,TAN
df=filter_data(load_data()); no_data(df)
page_setup("01 / PORTFOLIO PULSE","The health of the customer relationship","Read the rating mix, understand what drives advocacy and identify where feedback is concentrated.")
kpis(df)
rated=df.dropna(subset=["Rating"]); recdf=df.dropna(subset=["Rating","Recommended IND"])
pos=rated["Rating"].ge(4).mean()*100; low=rated["Rating"].le(2).mean()*100
r1,r2=st.columns([.92,1.08])
with r1:
    section("The rating spectrum","Share of all valid star ratings in the current view.","SATISFACTION")
    dist=rated["Rating"].astype(int).value_counts().reindex([1,2,3,4,5],fill_value=0).rename_axis("Rating").reset_index(name="Reviews")
    fig=px.pie(dist,names="Rating",values="Reviews",hole=.72,color="Rating",color_discrete_map={1:PLUM,2:"#A95B86",3:BLUE,4:"#E9A0B7",5:PINK})
    fig.update_traces(textinfo="none",hovertemplate="Rating %{label}<br>%{value:,} reviews<extra></extra>",marker=dict(line=dict(color="#1E3442",width=3)))
    fig.add_annotation(text=f"<b>{pos:.1f}%</b><br><span style='font-size:11px'>4–5 STAR</span>",showarrow=False,font=dict(size=24,color=TAN))
    st.plotly_chart(chart_theme(fig,360),use_container_width=True)
with r2:
    section("Advocacy rises with satisfaction","Percentage recommending the item, segmented by star rating.","RECOMMENDATION")
    rec=recdf.groupby("Rating")["Recommended IND"].mean().mul(100).reindex([1,2,3,4,5]).reset_index(name="Recommend %")
    fig=go.Figure()
    fig.add_trace(go.Bar(x=rec["Rating"],y=rec["Recommend %"],marker=dict(color=[PLUM,"#A95B86",BLUE,"#E9A0B7",PINK],line=dict(width=0)),text=rec["Recommend %"].map(lambda x:f"{x:.1f}%"),textposition="outside",cliponaxis=False))
    fig.update_yaxes(range=[0,115],title="Recommendation rate")
    fig.update_xaxes(title="Star rating",tickmode="array",tickvals=[1,2,3,4,5])
    st.plotly_chart(chart_theme(fig,360),use_container_width=True)
st.markdown("")
dep=df[df["Department Name_Display"]!="Not stated"].groupby("Department Name_Display").agg(reviews=("Rating","count"),mean_rating=("Rating","mean"),low_share=("Rating",lambda s:s.le(2).mean()*100)).reset_index().sort_values("reviews",ascending=True)
section("Where the feedback lives","Department review volume alongside average rating. Large bars indicate more customer feedback, not more sales.","DEPARTMENT PERFORMANCE")
fig=go.Figure()
fig.add_trace(go.Bar(x=dep["reviews"],y=dep["Department Name_Display"],orientation="h",marker=dict(color=dep["mean_rating"],colorscale=[[0,"#732553"],[.5,"#85A3B2"],[1,"#FF5C8D"]],cmin=3.5,cmax=4.5,line=dict(width=0)),customdata=dep[["mean_rating","low_share"]],hovertemplate="<b>%{y}</b><br>%{x:,} reviews<br>Average rating %{customdata[0]:.2f}<br>1–2 star share %{customdata[1]:.1f}%<extra></extra>"))
fig.update_layout(coloraxis_showscale=False); fig.update_xaxes(title="Number of rated reviews"); fig.update_yaxes(title="")
st.plotly_chart(chart_theme(fig,360),use_container_width=True)
if len(dep):
    best=dep.sort_values("mean_rating",ascending=False).iloc[0]; worst=dep.sort_values("low_share",ascending=False).iloc[0]
    x,y=st.columns(2)
    with x: insight_card("HIGHEST AVERAGE RATING",f"{best['Department Name_Display']} · {best['mean_rating']:.2f}/5",f"Based on {int(best['reviews']):,} rated reviews in this view.")
    with y: insight_card("HIGHEST LOW-STAR SHARE",f"{worst['Department Name_Display']} · {worst['low_share']:.1f}%",f"1–2 star share across {int(worst['reviews']):,} rated reviews. Review text can help explain the pattern.")
st.caption("All statistics recalculate when the shared filters change. Ratings without a valid 1–5 value are excluded from rating calculations.")
