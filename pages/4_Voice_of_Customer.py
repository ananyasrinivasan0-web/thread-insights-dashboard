import streamlit as st, pandas as pd, plotly.express as px
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from utils.data import load_data,filter_data
from utils.common import page_setup,no_data
from utils.style import section,insight_card,chart_theme,PINK,PLUM,BLUE,TAN
df=filter_data(load_data()); no_data(df)
page_setup("04 / REVIEW INTELLIGENCE","Listen to the language behind the stars","Move beyond the score: examine the words customers use, the themes that recur and the reviews that merit a closer read.")
textdf=df[df["Review Text Clean"].str.len()>0].copy()
if len(textdf):
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        @st.cache_data(show_spinner="Reading review sentiment…")
        def score_text(texts):
            analyzer=SentimentIntensityAnalyzer()
            return [analyzer.polarity_scores(t)["compound"] for t in texts]
        textdf["Text score"]=score_text(tuple(textdf["Review Text Clean"].tolist()))
        textdf["Written tone"]=textdf["Text score"].map(lambda x:"Positive" if x>=.05 else ("Negative" if x<=-.05 else "Neutral"))
        pos=(textdf["Written tone"]=="Positive").mean()*100
        neg=(textdf["Written tone"]=="Negative").mean()*100
        x,y,z=st.columns(3)
        with x: st.metric("POSITIVE WRITTEN TONE",f"{pos:.1f}%")
        with y: st.metric("NEGATIVE WRITTEN TONE",f"{neg:.1f}%")
        with z: st.metric("TEXTS ANALYSED",f"{len(textdf):,}")
        a,b=st.columns([.85,1.15])
        with a:
            section("How the written tone breaks down","VADER compound sentiment, grouped into positive, neutral and negative.","TEXT SENTIMENT")
            counts=textdf["Written tone"].value_counts().reindex(["Negative","Neutral","Positive"],fill_value=0).rename_axis("Tone").reset_index(name="Reviews")
            fig=px.pie(counts,names="Tone",values="Reviews",hole=.68,color="Tone",color_discrete_map={"Negative":PLUM,"Neutral":BLUE,"Positive":PINK})
            fig.update_traces(textinfo="percent",marker=dict(line=dict(color="#1E3442",width=3)))
            st.plotly_chart(chart_theme(fig,330),use_container_width=True)
        with b:
            section("When words and stars disagree","A row-normalised view of written tone within each rating sentiment group.","SENTIMENT CROSS-CHECK")
            cross=pd.crosstab(textdf["Rating Sentiment"],textdf["Written tone"],normalize="index")*100
            cross=cross.reindex(index=["Negative","Neutral","Positive"],columns=["Negative","Neutral","Positive"],fill_value=0)
            fig=px.imshow(cross,aspect="auto",text_auto=".0f",color_continuous_scale=["#1E3442","#732553","#FF5C8D"],labels=dict(x="Written tone",y="Rating-based sentiment",color="Within rating group (%)"))
            st.plotly_chart(chart_theme(fig,330),use_container_width=True)
        st.caption("VADER is a general-purpose lexicon model. It does not fully understand garment fit, product context, sarcasm or negation in every case; treat it as a directional signal.")
    except Exception as e:
        st.warning("Text sentiment scoring is unavailable. Install the requirements to enable this analysis.")
        st.caption(str(e))
st.markdown("")
section("The phrases customers repeat","Common unigrams, bigrams or trigrams across review titles and bodies. Frequency is not the same as importance or sentiment.","LANGUAGE PATTERNS")
n=st.selectbox("Explore phrase length",["Two-word phrases","Three-word phrases","Single words"],index=0)
ngram={"Single words":(1,1),"Two-word phrases":(2,2),"Three-word phrases":(3,3)}[n]
corpus=textdf["Review Text Clean"].tolist()
if corpus and any(corpus):
    try:
        vec=CountVectorizer(stop_words="english",ngram_range=ngram,min_df=3,max_features=30)
        mat=vec.fit_transform(corpus); sums=mat.sum(axis=0).A1
        terms=sorted(zip(vec.get_feature_names_out(),sums),key=lambda t:t[1],reverse=True)[:22]
        termdf=pd.DataFrame(terms,columns=["Phrase","Mentions"]).sort_values("Mentions")
        fig=px.bar(termdf,x="Mentions",y="Phrase",orientation="h",color="Mentions",color_continuous_scale=["#732553",PINK])
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_theme(fig,470),use_container_width=True)
    except ValueError: st.info("There are not enough repeated terms for this filter selection.")
st.markdown("")
section("Find the customer evidence","Search the review corpus and inspect original text alongside its product context.","REVIEW EXPLORER")
q=st.text_input("Search review text or title",placeholder="e.g. runs small, soft fabric, true to size")
view=df.copy()
if q.strip(): view=view[view["Review Text Clean"].str.contains(q.strip(),case=False,na=False)]
rating_filter=st.multiselect("Narrow by star rating",[1,2,3,4,5],default=[1,2,3,4,5],key="review_rating")
view=view[view["Rating"].isin(rating_filter)]
st.caption(f"{len(view):,} matching reviews · showing up to 250")
show=view[["Rating","Recommended IND","Age","Department Name_Display","Class Name_Display","Title","Review Text","Positive Feedback Count"]].head(250).rename(columns={"Department Name_Display":"Department","Class Name_Display":"Product class","Positive Feedback Count":"Helpful votes"})
st.dataframe(show,use_container_width=True,hide_index=True)
