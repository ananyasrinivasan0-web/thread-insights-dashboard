import streamlit as st
from utils.style import hero,inject_style
def page_setup(kicker,title,subtitle):
    inject_style(); hero(kicker,title,subtitle)
def kpis(df):
    n=len(df); rated=df["Rating"].dropna()
    avg=rated.mean()
    validrec=df["Recommended IND"].dropna()
    rec=validrec.mean()*100 if len(validrec) else float("nan")
    pos=rated.ge(4).mean()*100 if len(rated) else float("nan")
    neg=rated.le(2).mean()*100 if len(rated) else float("nan")
    cols=st.columns(5)
    vals=[("REVIEWS IN VIEW",f"{n:,}"),("AVERAGE RATING",f"{avg:.2f} / 5" if avg==avg else "—"),
          ("RECOMMENDATION RATE",f"{rec:.1f}%" if rec==rec else "—"),("4–5 STAR SHARE",f"{pos:.1f}%" if pos==pos else "—"),
          ("1–2 STAR SHARE",f"{neg:.1f}%" if neg==neg else "—")]
    for col,(label,value) in zip(cols,vals): col.metric(label,value)
def no_data(df):
    if df.empty: st.warning("No reviews match this combination. Broaden the filters to continue."); st.stop()
