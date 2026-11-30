import streamlit as st, plotly.express as px, plotly.graph_objects as go
from utils.data import load_data,filter_data
from utils.common import page_setup,no_data
from utils.style import section,insight_card,chart_theme,PINK,PLUM,BLUE,TAN
df=filter_data(load_data()); no_data(df)
page_setup("03 / CATEGORY INTELLIGENCE","See performance beyond the average","Compare category scale, satisfaction and low-rating signals to identify where deeper product investigation may pay off.")
rated=df.dropna(subset=["Rating"])
dep=df.groupby("Department Name_Display").agg(reviews=("Rating","count"),avg=("Rating","mean"),low=("Rating",lambda s:s.le(2).mean()*100),recommend=("Recommended IND","mean")).reset_index()
dep=dep[dep["Department Name_Display"]!="Not stated"]
a,b=st.columns(2)
with a:
    section("Category scale","Review count by department. Hover for rating quality indicators.","FEEDBACK VOLUME")
    fig=px.bar(dep.sort_values("reviews"),x="reviews",y="Department Name_Display",orientation="h",color="avg",color_continuous_scale=["#732553","#85A3B2","#FF5C8D"],range_color=[3.5,4.5],hover_data={"avg":":.2f","low":":.1f"})
    fig.update_layout(coloraxis_showscale=False); fig.update_xaxes(title="Rated reviews"); fig.update_yaxes(title="")
    st.plotly_chart(chart_theme(fig,350),use_container_width=True)
with b:
    section("Satisfaction benchmark","Average rating by department. The scale is fixed from 1 to 5.","QUALITY SIGNAL")
    fig=go.Figure(go.Bar(x=dep.sort_values("avg")["avg"],y=dep.sort_values("avg")["Department Name_Display"],orientation="h",marker=dict(colors=dep.sort_values("avg")["avg"],colorscale=[[0,"#732553"],[.5,"#85A3B2"],[1,"#FF5C8D"]],cmin=3.5,cmax=4.5),text=dep.sort_values("avg")["avg"].map(lambda x:f"{x:.2f}"),textposition="outside"))
    fig.update_xaxes(range=[1,5],title="Average star rating"); fig.update_yaxes(title="")
    st.plotly_chart(chart_theme(fig,350),use_container_width=True)
st.markdown("")
classes=df.groupby(["Department Name_Display","Class Name_Display"]).agg(reviews=("Rating","count"),avg=("Rating","mean"),low=("Rating",lambda s:s.le(2).mean()*100)).reset_index()
classes=classes[(classes["Class Name_Display"]!="Not stated") & classes["avg"].notna()]
section("Class-level opportunity map","Bubble size represents review volume. Lower ratings and larger low-star shares deserve closer inspection; use the hover details before prioritising.","PRODUCT DIAGNOSTICS")
if len(classes):
    fig=px.scatter(classes,x="avg",y="low",size="reviews",color="Department Name_Display",hover_name="Class Name_Display",size_max=52,opacity=.86,
      hover_data={"reviews":":,","avg":":.2f","low":":.1f"})
    medx=classes["avg"].median(); medy=classes["low"].median()
    fig.add_vline(x=medx,line_dash="dot",line_color=BLUE,opacity=.8)
    fig.add_hline(y=medy,line_dash="dot",line_color=BLUE,opacity=.8)
    fig.update_xaxes(title="Average rating (higher is better)",range=[1,5])
    fig.update_yaxes(title="1–2 star share (%)")
    st.plotly_chart(chart_theme(fig,440),use_container_width=True)
    st.markdown('<div class="mini-note">Top-left bubbles combine below-median average rating with above-median low-star share: a useful watchlist quadrant. Bubble size adds context, but small classes should be interpreted cautiously.</div>',unsafe_allow_html=True)
st.markdown("")
section("Category watchlist","Sorted by the share of 1–2 star reviews, with review counts visible for context.","INVESTIGATION QUEUE")
watch=classes[classes["reviews"]>=20].sort_values(["low","reviews"],ascending=[False,False]).head(12).copy()
watch=watch.rename(columns={"Department Name_Display":"Department","Class Name_Display":"Product class","reviews":"Rated reviews","avg":"Average rating","low":"1–2 star share (%)"})
watch["Average rating"]=watch["Average rating"].round(2); watch["1–2 star share (%)"]=watch["1–2 star share (%)"].round(1)
st.dataframe(watch[["Department","Product class","Rated reviews","Average rating","1–2 star share (%)"]],use_container_width=True,hide_index=True)
st.caption("The 20-review threshold is a practical display guardrail, not a statistical significance test. Review data cannot establish product defect rates or commercial impact.")
