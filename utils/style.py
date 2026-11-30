import streamlit as st
BG="#142030"; PANEL="#1E3442"; TAN="#E9D8C8"; PLUM="#732553"; PINK="#FF5C8D"; BLUE="#85A3B2"; MUTED="#A9BAC3"
def inject_style():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root{{--bg:{BG};--panel:{PANEL};--cream:{TAN};--plum:{PLUM};--pink:{PINK};--mist:{BLUE};--muted:{MUTED};}}
    html,body,[class*="css"]{{font-family:'DM Sans',sans-serif;}}
    .stApp{{background:radial-gradient(ellipse at 88% 2%,rgba(255,92,141,.10),transparent 26%),radial-gradient(ellipse at 5% 72%,rgba(133,163,178,.06),transparent 30%),var(--bg);}}
    [data-testid="stHeader"]{{background:rgba(20,32,48,.9);}}
    .block-container{{padding:1.7rem 2.6rem 3rem;max-width:1600px;}}
    [data-testid="stMainBlockContainer"]{{animation:enter .4s ease-out both;}}
    @keyframes enter{{from{{opacity:.15;transform:translateY(8px)}}to{{opacity:1;transform:translateY(0)}}}}
    [data-testid="stSidebar"]{{background:linear-gradient(180deg,#1B3040,#142030);border-right:1px solid rgba(233,216,200,.09);}}
    [data-testid="stSidebarNav"]{{padding:0 .65rem 1rem;}}
    [data-testid="stSidebarNav"] a{{border-radius:9px;margin:3px 0;padding:.55rem .7rem;color:rgba(233,216,200,.72)!important;font-size:.84rem;transition:all .18s ease;}}
    [data-testid="stSidebarNav"] a:hover{{background:rgba(255,92,141,.10);color:#fff!important;}}
    [data-testid="stSidebarNav"] a[aria-current="page"]{{background:linear-gradient(90deg,rgba(255,92,141,.2),rgba(115,37,83,.17));color:#fff!important;border-left:2px solid {PINK};}}
    [data-testid="stSidebar"] h2{{font:700 .68rem 'Manrope';letter-spacing:.15em;text-transform:uppercase;color:{BLUE}!important;}}
    [data-testid="stSidebar"] label{{font-size:.78rem!important;color:{TAN}!important;}}
    h1,h2,h3{{font-family:'Manrope',sans-serif!important;color:{TAN}!important;}}
    h1{{font-size:2.35rem!important;font-weight:800!important;letter-spacing:-.055em!important;line-height:1.08!important;}}
    h2{{font-size:1.35rem!important;font-weight:750!important;letter-spacing:-.035em!important;}}
    h3{{font-size:.78rem!important;letter-spacing:.12em!important;text-transform:uppercase;color:{BLUE}!important;}}
    p,.stMarkdown,label{{color:{TAN};}}
    [data-testid="stCaptionContainer"] p{{color:{MUTED}!important;font-size:.76rem;}}
    .hero{{position:relative;overflow:hidden;min-height:245px;padding:2.15rem 2.4rem;border-radius:20px;margin:0 0 1.35rem;background:linear-gradient(112deg,#1E3442 0%,#203746 43%,#4B2946 76%,#732553 100%);border:1px solid rgba(233,216,200,.12);box-shadow:0 18px 55px rgba(0,0,0,.17);}}
    .hero:before{{content:'';position:absolute;width:360px;height:360px;right:4%;top:-175px;border:1px solid rgba(255,92,141,.28);border-radius:50%;box-shadow:0 0 0 28px rgba(255,92,141,.035),0 0 0 62px rgba(255,92,141,.025),0 0 80px rgba(255,92,141,.14);}}
    .hero:after{{content:'';position:absolute;width:190px;height:190px;right:16%;bottom:-125px;border-radius:50%;background:radial-gradient(circle,rgba(255,92,141,.35),transparent 70%);}}
    .hero-content{{position:relative;z-index:2;max-width:830px;}}
    .eyebrow{{color:{PINK};font:700 .66rem 'Manrope';letter-spacing:.2em;text-transform:uppercase;margin-bottom:1rem;}}
    .hero h1{{margin:0 0 .7rem!important;max-width:850px;}}
    .hero p{{color:rgba(233,216,200,.77)!important;font-size:.96rem;line-height:1.55;max-width:760px;margin:0;}}
    .hero-foot{{display:flex;gap:1.3rem;margin-top:1.4rem;color:rgba(233,216,200,.58);font-size:.65rem;letter-spacing:.1em;text-transform:uppercase;}}
    .hero-foot b{{color:{PINK};margin-right:.4rem;}}
    .section-eyebrow{{color:{PINK};font:700 .62rem 'Manrope';letter-spacing:.16em;text-transform:uppercase;margin-bottom:.25rem;}}
    .section-title{{font:750 1.2rem 'Manrope';letter-spacing:-.04em;color:{TAN};margin-bottom:.18rem;}}
    .section-desc{{font-size:.8rem;color:{MUTED};margin-bottom:.85rem;line-height:1.5;}}
    .insight-card{{background:linear-gradient(140deg,rgba(30,52,66,.9),rgba(30,52,66,.48));border:1px solid rgba(133,163,178,.16);border-radius:15px;padding:1rem 1.1rem;height:100%;}}
    .insight-card .tag{{color:{PINK};font:700 .61rem 'Manrope';letter-spacing:.13em;text-transform:uppercase;margin-bottom:.45rem;}}
    .insight-card .headline{{color:{TAN};font:700 1.05rem 'Manrope';letter-spacing:-.025em;margin-bottom:.35rem;}}
    .insight-card .body{{color:rgba(233,216,200,.72);font-size:.8rem;line-height:1.5;}}
    .big-stat{{font:800 2.1rem 'Manrope';letter-spacing:-.06em;color:{TAN};}}
    .big-stat-label{{font:700 .62rem 'Manrope';letter-spacing:.13em;text-transform:uppercase;color:{BLUE};}}
    .mini-note{{font-size:.73rem;color:{MUTED};line-height:1.5;}}
    .filter-count{{display:flex;flex-direction:column;padding:.6rem .2rem;color:{MUTED};}}
    .filter-count b{{font:800 1.35rem 'Manrope';color:{PINK};}}
    .filter-count span{{font-size:.7rem;letter-spacing:.06em;text-transform:uppercase;}}
    div[data-testid="stMetric"]{{background:linear-gradient(145deg,rgba(30,52,66,.98),rgba(30,52,66,.68));border:1px solid rgba(133,163,178,.18);border-radius:15px;padding:1rem 1.05rem;min-height:110px;transition:all .18s ease;}}
    div[data-testid="stMetric"]:hover{{transform:translateY(-3px);border-color:rgba(255,92,141,.65);box-shadow:0 12px 28px rgba(0,0,0,.18);}}
    div[data-testid="stMetric"] label{{color:{BLUE}!important;font:700 .62rem 'Manrope'!important;letter-spacing:.1em;text-transform:uppercase;}}
    div[data-testid="stMetric"] [data-testid="stMetricValue"]{{color:{TAN};font:750 1.55rem 'Manrope';letter-spacing:-.05em;}}
    [data-testid="stPlotlyChart"]{{background:linear-gradient(145deg,rgba(30,52,66,.62),rgba(30,52,66,.25));border:1px solid rgba(133,163,178,.14);border-radius:15px;padding:.4rem;}}
    [data-testid="stDataFrame"]{{border:1px solid rgba(133,163,178,.15);border-radius:12px;overflow:hidden;}}
    [data-testid="stVerticalBlockBorderWrapper"]{{background:rgba(30,52,66,.48);border:1px solid rgba(133,163,178,.16);border-radius:14px;}}
    .stButton>button{{border-radius:9px;border:1px solid rgba(255,92,141,.5);background:rgba(255,92,141,.1);color:#FFE6EF;font-weight:600;transition:all .18s ease;}}
    .stButton>button:hover{{background:{PINK};color:{BG};transform:translateY(-1px);}}
    hr{{border-color:rgba(133,163,178,.15)!important;margin:1.25rem 0!important;}}
    @media(max-width:900px){{.block-container{{padding:1rem}}.hero{{padding:1.4rem;min-height:0}}h1{{font-size:1.8rem!important}}}}
    </style>
    """,unsafe_allow_html=True)

def hero(kicker,title,subtitle):
    st.markdown(f"""<div class="hero"><div class="hero-content"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p><div class="hero-foot"><span><b>✳</b>THREAD INSIGHTS</span><span><b>✳</b>CUSTOMER INTELLIGENCE</span><span><b>✳</b>FILTERED VIEW</span></div></div></div>""",unsafe_allow_html=True)

def section(title,desc=None,kicker="INSIGHT"):
    st.markdown(f'<div class="section-eyebrow">{kicker}</div><div class="section-title">{title}</div>{f"<div class=section-desc>{desc}</div>" if desc else ""}',unsafe_allow_html=True)

def insight_card(tag,headline,body):
    st.markdown(f'<div class="insight-card"><div class="tag">{tag}</div><div class="headline">{headline}</div><div class="body">{body}</div></div>',unsafe_allow_html=True)

def chart_theme(fig,height=None):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color=TAN,family="DM Sans,Arial"),
      margin=dict(l=16,r=16,t=38,b=18),legend=dict(bgcolor="rgba(0,0,0,0)",font=dict(size=10)),
      hoverlabel=dict(bgcolor=PANEL,font_color=TAN),colorway=[PINK,BLUE,PLUM,"#E9A0B7","#B5C8CF"])
    fig.update_xaxes(gridcolor="rgba(133,163,178,.12)",zerolinecolor="rgba(133,163,178,.16)",tickfont=dict(size=10))
    fig.update_yaxes(gridcolor="rgba(133,163,178,.12)",zerolinecolor="rgba(133,163,178,.16)",tickfont=dict(size=10))
    if height: fig.update_layout(height=height)
    return fig
