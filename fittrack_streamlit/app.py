import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime, date

# ─── Robust .env loading ────────────────────────────────────────
_ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")

def _load_env_file(path):
    """Read .env directly — bypasses dotenv/environ propagation issues."""
    if not os.path.exists(path):
        return {}
    vals = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals

_env_vals = _load_env_file(_ENV_PATH)
for _k, _v in _env_vals.items():
    os.environ.setdefault(_k, _v)

try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=_ENV_PATH, override=False)
except ImportError:
    pass

import anthropic

def get_anthropic_client():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to .env or your environment.")
    return anthropic.Anthropic(api_key=api_key)



AI_MODEL = "claude-sonnet-4-5"
st.set_page_config(page_title="FitTrack", page_icon="🫀", layout="wide",
                   initial_sidebar_state="expanded")

# ═══════════════════════════════════════════════════════════════
#  CSS
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&display=swap');

*,*::before,*::after{box-sizing:border-box}
html,body,[class*="css"],.stApp{
  font-family:'Plus Jakarta Sans',-apple-system,BlinkMacSystemFont,sans-serif;
  background:#F2F2F7!important;color:#1C1C1E!important;
  -webkit-font-smoothing:antialiased;
}
#MainMenu,footer,header{visibility:hidden}
.block-container{padding:0!important;max-width:100%!important}
[data-testid="stAppViewContainer"]{background:#F2F2F7}

[data-testid="stSidebar"]{
  background:rgba(255,255,255,0.92)!important;
  backdrop-filter:blur(24px) saturate(200%)!important;
  border-right:1px solid rgba(60,60,67,0.1)!important;
  box-shadow:2px 0 20px rgba(0,0,0,0.05)!important;
}
[data-testid="stSidebarContent"]{padding:0!important}

.logo-block{padding:28px 20px 20px;border-bottom:1px solid rgba(60,60,67,0.1)}
.logo-row{display:flex;align-items:center;gap:11px}
.logo-gem{width:36px;height:36px;border-radius:10px;flex-shrink:0;
  background:linear-gradient(150deg,#FF3B30 0%,#FF6B35 100%);
  display:flex;align-items:center;justify-content:center;
  font-size:18px;box-shadow:0 4px 14px rgba(255,59,48,0.32)}
.logo-name{font-size:17px;font-weight:800;color:#1C1C1E;letter-spacing:-.5px}
.logo-tag{font-size:11px;color:#8E8E93;margin-top:5px;letter-spacing:.1px;font-weight:400}

.nav-head{font-size:10px;font-weight:700;letter-spacing:.9px;text-transform:uppercase;
  color:#C7C7CC;padding:20px 20px 7px}
[data-testid="stRadio"]>label{display:none!important}
[data-testid="stRadio"]>div{display:flex!important;flex-direction:column!important;gap:2px!important;padding:0 10px!important}
[data-testid="stRadio"]>div>label{
  display:flex!important;align-items:center!important;padding:10px 12px!important;
  border-radius:11px!important;font-size:14px!important;font-weight:500!important;
  color:#3C3C43!important;cursor:pointer!important;border:none!important;
  transition:background .15s,color .15s!important;margin:0!important;letter-spacing:-.1px!important}
[data-testid="stRadio"]>div>label:hover{background:rgba(0,0,0,0.04)!important;color:#1C1C1E!important}
[data-testid="stRadio"]>div>label[data-checked="true"]{
  background:rgba(0,122,255,0.1)!important;color:#007AFF!important;font-weight:600!important}
[data-testid="stRadio"]>div>label>div:first-child{display:none!important}

.sb-chip{display:flex;align-items:center;justify-content:space-between;
  margin:3px 20px;padding:9px 13px;background:rgba(118,118,128,0.08);
  border-radius:10px;font-size:12px;color:#8E8E93}
.sb-chip-val{font-weight:700;font-size:13px;color:#1C1C1E}
.sb-status{display:flex;align-items:center;gap:7px;margin:4px 20px;padding:9px 13px;
  background:rgba(118,118,128,0.06);border-radius:10px;font-size:12px;color:#8E8E93}
.dot-green{width:7px;height:7px;border-radius:50%;background:#34C759;
  box-shadow:0 0 0 2px rgba(52,199,89,.2);flex-shrink:0}
.dot-gray{width:7px;height:7px;border-radius:50%;background:#C7C7CC;flex-shrink:0}

.pg-wrap{padding:36px 40px 0}
.pg-eye{font-size:11px;font-weight:700;letter-spacing:.8px;text-transform:uppercase;color:#007AFF;margin-bottom:5px}
.pg-title{font-size:30px;font-weight:800;color:#1C1C1E;letter-spacing:-.8px;line-height:1.1;margin-bottom:5px}
.pg-sub{font-size:15px;color:#8E8E93;font-weight:400;letter-spacing:-.1px;margin-bottom:4px}

.divider{height:1px;background:rgba(60,60,67,0.1);margin:28px 0}
.sh{font-size:18px;font-weight:700;color:#1C1C1E;letter-spacing:-.4px;margin:4px 0 16px}
.sh-sm{font-size:14px;font-weight:700;color:#1C1C1E;letter-spacing:-.2px;margin:4px 0 12px}

[data-testid="metric-container"]{
  background:#fff!important;border:1px solid rgba(60,60,67,0.1)!important;
  border-radius:18px!important;padding:20px 22px!important;
  box-shadow:0 1px 3px rgba(0,0,0,0.04),0 4px 16px rgba(0,0,0,0.03)!important;
  transition:box-shadow .2s,transform .2s!important}
[data-testid="metric-container"]:hover{
  box-shadow:0 4px 12px rgba(0,0,0,0.07),0 12px 32px rgba(0,0,0,0.06)!important;
  transform:translateY(-1px)!important}
[data-testid="stMetricLabel"]{font-size:11px!important;font-weight:600!important;
  color:#8E8E93!important;letter-spacing:.3px!important;text-transform:uppercase!important}
[data-testid="stMetricValue"]{font-size:28px!important;font-weight:800!important;
  color:#1C1C1E!important;letter-spacing:-.6px!important;line-height:1.1!important}
[data-testid="stMetricDelta"]{font-size:12px!important;font-weight:500!important}

[data-testid="stTabs"] [data-baseweb="tab-list"]{
  background:transparent!important;border-bottom:1px solid rgba(60,60,67,0.1)!important;
  padding:0 40px!important;gap:0!important}
[data-testid="stTabs"] [data-baseweb="tab"]{
  font-size:13px!important;font-weight:500!important;color:#8E8E93!important;
  padding:13px 18px!important;border-bottom:2.5px solid transparent!important;
  background:transparent!important;margin:0!important;letter-spacing:-.1px!important;transition:color .15s!important}
[data-testid="stTabs"] [data-baseweb="tab"]:hover{color:#1C1C1E!important}
[data-testid="stTabs"] [aria-selected="true"]{color:#007AFF!important;border-bottom-color:#007AFF!important;font-weight:700!important}
[data-testid="stTabs"] [data-baseweb="tab-panel"]{padding:28px 40px!important}

[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,
[data-testid="stSelectbox"] label,[data-testid="stDateInput"] label,
[data-testid="stTextArea"] label,[data-testid="stMultiSelect"] label,
[data-testid="stSlider"] label,[data-testid="stCheckbox"] label{
  font-size:11px!important;font-weight:700!important;color:#8E8E93!important;
  letter-spacing:.4px!important;text-transform:uppercase!important;margin-bottom:5px!important}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stDateInput"] input{
  background:rgba(118,118,128,0.08)!important;border:1.5px solid rgba(60,60,67,0.12)!important;
  border-radius:11px!important;color:#1C1C1E!important;
  font-family:'Plus Jakarta Sans',sans-serif!important;
  font-size:14px!important;font-weight:500!important;padding:11px 14px!important;transition:all .18s!important}
[data-testid="stTextInput"] input:focus,[data-testid="stNumberInput"] input:focus{
  background:#fff!important;border-color:#007AFF!important;
  box-shadow:0 0 0 3.5px rgba(0,122,255,0.14)!important;outline:none!important}
[data-testid="stSelectbox"] [data-baseweb="select"]>div{
  background:rgba(118,118,128,0.08)!important;border:1.5px solid rgba(60,60,67,0.12)!important;
  border-radius:11px!important;color:#1C1C1E!important;font-size:14px!important;font-weight:500!important}
[data-testid="stTextArea"] textarea{
  background:rgba(118,118,128,0.08)!important;border:1.5px solid rgba(60,60,67,0.12)!important;
  border-radius:11px!important;color:#1C1C1E!important;
  font-family:'Plus Jakarta Sans',sans-serif!important;font-size:14px!important;padding:12px 14px!important}

.stButton>button{
  border-radius:12px!important;font-family:'Plus Jakarta Sans',sans-serif!important;
  font-weight:700!important;font-size:14px!important;letter-spacing:-.2px!important;
  padding:13px 28px!important;width:100%!important;transition:all .2s!important;cursor:pointer!important}
.stButton>button[kind="primary"]{
  background:#007AFF!important;color:#fff!important;border:none!important;
  box-shadow:0 2px 8px rgba(0,122,255,0.3)!important}
.stButton>button[kind="primary"]:hover{background:#0066DD!important;transform:translateY(-2px)!important}
.stButton>button[kind="secondary"]{
  background:rgba(118,118,128,0.1)!important;color:#3C3C43!important;
  border:1.5px solid rgba(60,60,67,0.14)!important;font-size:13px!important}
.stButton>button[kind="secondary"]:hover{background:rgba(118,118,128,0.18)!important;transform:translateY(-1px)!important}

[data-testid="stDownloadButton"] button{
  background:rgba(0,122,255,0.07)!important;color:#007AFF!important;
  border:1.5px solid rgba(0,122,255,0.2)!important;border-radius:12px!important;
  font-family:'Plus Jakarta Sans',sans-serif!important;font-weight:600!important;
  font-size:13px!important;padding:10px 18px!important;width:100%!important;transition:all .18s!important}
[data-testid="stDownloadButton"] button:hover{
  background:rgba(0,122,255,0.12)!important;transform:translateY(-1px)!important}

[data-testid="stFormSubmitButton"] button{
  background:#007AFF!important;color:#fff!important;border:none!important;
  border-radius:12px!important;font-family:'Plus Jakarta Sans',sans-serif!important;
  font-weight:700!important;font-size:15px!important;padding:14px 32px!important;
  width:100%!important;box-shadow:0 2px 10px rgba(0,122,255,0.32)!important;transition:all .2s!important}
[data-testid="stFormSubmitButton"] button:hover{background:#0066DD!important;transform:translateY(-2px)!important}

[data-testid="stChatInput"] button{background:#007AFF!important;border-radius:10px!important}
[data-testid="stChatInput"] button:hover{background:#0066DD!important;transform:scale(1.06)!important}

[data-testid="stChatMessage"]{
  background:#fff!important;border:1px solid rgba(60,60,67,0.1)!important;
  border-radius:16px!important;padding:16px 20px!important;margin-bottom:8px!important;
  box-shadow:0 1px 4px rgba(0,0,0,0.04)!important}
[data-testid="stChatInput"]>div{
  background:#fff!important;border:1.5px solid rgba(60,60,67,0.12)!important;
  border-radius:16px!important;box-shadow:0 2px 16px rgba(0,0,0,0.07)!important}
[data-testid="stChatInput"] textarea{
  background:transparent!important;border:none!important;color:#1C1C1E!important;
  font-size:14px!important;font-weight:500!important}

[data-testid="stAlert"]{border-radius:14px!important;font-size:14px!important}
[data-testid="stExpander"]{
  background:#fff!important;border:1px solid rgba(60,60,67,0.1)!important;
  border-radius:16px!important;box-shadow:0 1px 4px rgba(0,0,0,0.04)!important}
[data-testid="stDataFrame"]{
  border:1px solid rgba(60,60,67,0.1)!important;border-radius:16px!important;
  overflow:hidden!important;box-shadow:0 1px 4px rgba(0,0,0,0.05)!important}

::-webkit-scrollbar{width:5px;height:5px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:rgba(60,60,67,0.15);border-radius:99px}
hr{border:none!important;border-top:1px solid rgba(60,60,67,0.1)!important;margin:24px 0!important}

.fc{background:#fff;border:1px solid rgba(60,60,67,0.1);border-radius:20px;
  padding:28px 28px 24px;margin-bottom:14px;
  box-shadow:0 1px 3px rgba(0,0,0,0.03),0 6px 20px rgba(0,0,0,0.04)}
.fc-head{display:flex;align-items:center;gap:10px;margin-bottom:20px}
.fc-icon{width:28px;height:28px;border-radius:8px;display:flex;
  align-items:center;justify-content:center;font-size:14px;flex-shrink:0}
.fc-label{font-size:14px;font-weight:700;color:#1C1C1E;letter-spacing:-.2px}
.fc-ref{font-size:11px;color:#8E8E93;font-weight:400;margin-left:6px}

.hg{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:20px}
.hc{background:#fff;border:1px solid rgba(60,60,67,0.1);border-radius:18px;
  padding:20px 20px 18px;box-shadow:0 1px 3px rgba(0,0,0,0.04)}
.hc-eye{font-size:10px;font-weight:700;letter-spacing:.4px;text-transform:uppercase;
  color:#8E8E93;margin-bottom:8px}
.hc-val{font-size:24px;font-weight:800;color:#1C1C1E;letter-spacing:-.6px;line-height:1;margin-bottom:3px}
.hc-unit{font-size:12px;color:#AEAEB2;font-weight:400}
.hc-ref{font-size:11px;color:#C7C7CC;margin-top:7px}
.badge{display:inline-flex;align-items:center;gap:3px;padding:3px 10px;
  border-radius:99px;font-size:11px;font-weight:700;letter-spacing:.1px;margin-top:6px}
.b-g{background:rgba(52,199,89,.1);color:#30A852}
.b-y{background:rgba(255,149,0,.1);color:#E68900}
.b-r{background:rgba(255,59,48,.1);color:#D93025}

.ai-wrap{background:#fff;border:1px solid rgba(60,60,67,0.1);border-radius:20px;
  padding:26px 30px;box-shadow:0 2px 8px rgba(0,0,0,0.05),0 8px 28px rgba(0,0,0,0.05);
  font-size:14px;line-height:1.8;color:#3C3C43}
.ai-top{display:flex;align-items:center;gap:12px;margin-bottom:18px;
  padding-bottom:16px;border-bottom:1px solid rgba(60,60,67,0.08)}
.ai-av{width:32px;height:32px;border-radius:50%;
  background:linear-gradient(145deg,#007AFF,#5E5CE6);
  display:flex;align-items:center;justify-content:center;
  font-size:15px;color:#fff;flex-shrink:0;font-weight:700}
.ai-nm{font-size:14px;font-weight:700;color:#1C1C1E;letter-spacing:-.2px}
.ai-lbl{font-size:11px;color:#8E8E93;margin-top:1px}

.welcome{display:flex;flex-direction:column;align-items:center;
  justify-content:center;padding:80px 32px;text-align:center}
.w-icon{width:76px;height:76px;border-radius:22px;
  background:linear-gradient(150deg,#FF3B30,#FF6B35);
  display:flex;align-items:center;justify-content:center;
  font-size:36px;margin-bottom:24px;box-shadow:0 10px 28px rgba(255,59,48,0.28)}
.w-title{font-size:26px;font-weight:800;color:#1C1C1E;letter-spacing:-.7px;margin-bottom:10px}
.w-body{font-size:15px;color:#8E8E93;max-width:360px;line-height:1.65;margin-bottom:32px}

.app-ft{text-align:center;padding:28px;font-size:12px;color:#C7C7CC;
  border-top:1px solid rgba(60,60,67,0.08);margin-top:48px;letter-spacing:.1px}

[data-testid="stSpinner"]{color:#007AFF!important}
.stCaption,[data-testid="stCaptionContainer"]{font-size:12px!important;color:#8E8E93!important}
</style>
""", unsafe_allow_html=True)

# ═══ CONSTANTS ════════════════════════════════════════════════════
WORKOUT_CSV = "fittrack_workouts.csv"
HEALTH_CSV  = "fittrack_health.csv"
BLUE="#007AFF"; GREEN="#34C759"; RED="#FF3B30"; AMBER="#FF9500"
PURPLE="#5E5CE6"; TEAL="#5AC8FA"; PINK="#FF2D55"
PAL=[BLUE,GREEN,AMBER,PURPLE,RED,TEAL,PINK]

PCFG=dict(
    template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#8E8E93",family="Plus Jakarta Sans",size=12),
    margin=dict(l=4,r=4,t=42,b=4),
    legend=dict(bgcolor="rgba(0,0,0,0)",font=dict(size=11),bordercolor="rgba(0,0,0,0)"),
    title_font=dict(family="Plus Jakarta Sans",size=15,color="#1C1C1E"),
)
def sc(fig,h=360):
    fig.update_layout(**PCFG,height=h)
    fig.update_xaxes(gridcolor="rgba(60,60,67,0.07)",zerolinecolor="rgba(60,60,67,0.1)",
                     tickfont=dict(size=11,color="#8E8E93"),linecolor="rgba(60,60,67,0.08)")
    fig.update_yaxes(gridcolor="rgba(60,60,67,0.07)",zerolinecolor="rgba(60,60,67,0.1)",
                     tickfont=dict(size=11,color="#8E8E93"),linecolor="rgba(0,0,0,0)")
    return fig

# ═══ FILE HELPERS ═════════════════════════════════════════════════
WC=["Date","Name","Age","Gender","Activity","Intensity","Duration_min",
    "Calories_burned","Heart_rate_avg","Sleep_hours","Water_glasses","Weight_kg","Mood","Notes"]
HC=["Date","Name","Age","Gender","Systolic_BP","Diastolic_BP","Heart_rate",
    "Blood_glucose","Total_cholesterol","HDL","LDL","Triglycerides",
    "BMI","Temperature_C","Oxygen_saturation","Notes"]

def lcsv(p,c):
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame(columns=c)

def srow(p,row,c):
    df=pd.concat([lcsv(p,c),pd.DataFrame([row])],ignore_index=True)
    df.to_csv(p,index=False); return df

def cal_est(a,d,i):
    r={"Running":10,"Cycling":8,"Swimming":9,"HIIT":12,"Yoga":3.5,"Weight Training":6,
       "Walking":4,"Pilates":4.5,"Boxing":10,"Other":6}
    m={"Low":0.75,"Medium":1.0,"High":1.3}
    return int(r.get(a,6)*d*m.get(i,1.0))

def bplbl(s,d):
    if s<120 and d<80: return "Normal","b-g"
    if s<130: return "Elevated","b-y"
    if s<140 or d<90: return "Stage 1 High","b-y"
    return "Stage 2 High","b-r"

def glbl(g):
    if g<70: return "Low","b-r"
    if g<=99: return "Normal","b-g"
    if g<=125: return "Pre-diabetic","b-y"
    return "Diabetic range","b-r"

def clbl(c):
    if c<200: return "Desirable","b-g"
    if c<240: return "Borderline","b-y"
    return "High","b-r"

def blbl(b):
    if b<18.5: return "Underweight","b-y"
    if b<25: return "Normal","b-g"
    if b<30: return "Overweight","b-y"
    return "Obese","b-r"

def badge(lbl,cls): return f'<span class="badge {cls}">{lbl}</span>'

def hcard(eye,val,unit,lbl,cls,ref):
    return f"""<div class="hc">
      <div class="hc-eye">{eye}</div>
      <div class="hc-val">{val}<span class="hc-unit"> {unit}</span></div>
      {badge(lbl,cls)}<div class="hc-ref">Ref {ref}</div></div>"""

# ═══ CLAUDE AI HELPERS ════════════════════════════════════════════
def claude_complete(system_prompt: str, user_prompt: str):
    client = get_anthropic_client()
    resp = client.messages.create(
        model=AI_MODEL,
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return resp.content[0].text

def claude_chat(system_prompt: str, history: list, user_msg: str) -> str:
    client = get_anthropic_client()
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": user_msg})
    resp = client.messages.create(
        model=AI_MODEL,
        max_tokens=1024,
        system=system_prompt,
        messages=messages,
    )
    return resp.content[0].text

# ═══ SIDEBAR ══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""<div class="logo-block">
      <div class="logo-row">
        <div class="logo-gem">🫀</div>
        <div class="logo-name">FitTrack</div>
      </div>
      <div class="logo-tag">Health tracker powered by Claude AI</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="nav-head">Menu</div>', unsafe_allow_html=True)
    page=st.radio("p",["🏠  Dashboard","🏋️  Log Workout","🩺  Health Record",
                        "📈  Analytics","✦  AI Insights","💬  Chat","📋  Records"],
                  label_visibility="collapsed")

    try:
        get_anthropic_client()
        ai_on = True
    except Exception:
        ai_on = False

    st.markdown('<div class="nav-head">AI</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sb-status"><span class="{"dot-green" if ai_on else "dot-gray"}"></span>'
                f'{"Claude connected" if ai_on else "Claude not ready"}</div>',
                unsafe_allow_html=True)

    wdf=lcsv(WORKOUT_CSV,WC); hdf=lcsv(HEALTH_CSV,HC)
    st.markdown('<div class="nav-head">Data</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sb-chip"><span>Workouts</span><span class="sb-chip-val">{len(wdf)}</span></div>',unsafe_allow_html=True)
    st.markdown(f'<div class="sb-chip"><span>Health records</span><span class="sb-chip-val">{len(hdf)}</span></div>',unsafe_allow_html=True)
    st.markdown("<div style='height:10px'></div>",unsafe_allow_html=True)

    with st.container():
        st.markdown('<div style="padding:0 10px">', unsafe_allow_html=True)
        if len(wdf): st.download_button("↓  Export workout data",wdf.to_csv(index=False).encode(),"workouts.csv","text/csv",use_container_width=True)
        if len(hdf): st.download_button("↓  Export health data",hdf.to_csv(index=False).encode(),"health.csv","text/csv",use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ═══ HELPERS ══════════════════════════════════════════════════════
def load_sample_to_app():
    if os.path.exists("sample_workout.csv") and os.path.exists("sample_health.csv"):
        import shutil
        shutil.copy("sample_workout.csv", WORKOUT_CSV)
        shutil.copy("sample_health.csv", HEALTH_CSV)
        return True
    return False

def phdr(eye,title,sub=""):
    s=f'<div class="pg-wrap"><div class="pg-eye">{eye}</div><div class="pg-title">{title}</div>'
    if sub: s+=f'<div class="pg-sub">{sub}</div>'
    st.markdown(s+"</div>",unsafe_allow_html=True)
    st.markdown("<div style='height:28px'></div>",unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════
if "Dashboard" in page:
    hr=datetime.now().hour
    greet="Good morning" if hr<12 else "Good afternoon" if hr<17 else "Good evening"

    wdf=lcsv(WORKOUT_CSV,WC); hdf=lcsv(HEALTH_CSV,HC)

    if len(wdf)==0 and len(hdf)==0:
        st.markdown("""
        <style>
        .empty-state{display:flex;flex-direction:column;align-items:center;justify-content:center;
          padding:100px 32px;text-align:center;min-height:60vh}
        .es-ring{width:100px;height:100px;border-radius:28px;margin:0 auto 32px;
          background:linear-gradient(150deg,#FF3B30,#FF6B35);
          display:flex;align-items:center;justify-content:center;font-size:44px;
          box-shadow:0 20px 60px rgba(255,59,48,0.25),0 0 0 1px rgba(255,59,48,0.1)}
        .es-title{font-size:32px;font-weight:800;color:#1C1C1E;letter-spacing:-.9px;margin-bottom:12px}
        .es-body{font-size:16px;color:#8E8E93;max-width:420px;line-height:1.7;margin-bottom:40px}
        .es-steps{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;max-width:560px;margin:0 auto 40px}
        .es-step{background:#fff;border:1px solid rgba(60,60,67,0.1);border-radius:16px;padding:18px 16px;text-align:left}
        .es-step-num{font-size:11px;font-weight:700;letter-spacing:.5px;text-transform:uppercase;color:#007AFF;margin-bottom:8px}
        .es-step-txt{font-size:13px;color:#3C3C43;line-height:1.5;font-weight:500}
        </style>
        <div class="empty-state">
          <div class="es-ring">🫀</div>
          <div class="es-title">Welcome to FitTrack</div>
          <div class="es-body">Your personal health command centre. Log workouts, track biomarkers, and get AI-powered insights — all stored locally on your device.</div>
          <div class="es-steps">
            <div class="es-step"><div class="es-step-num">Step 1</div><div class="es-step-txt">Log a workout or health record from the sidebar</div></div>
            <div class="es-step"><div class="es-step-num">Step 2</div><div class="es-step-txt">Track trends over time in Analytics</div></div>
            <div class="es-step"><div class="es-step-num">Step 3</div><div class="es-step-txt">Get AI insights powered by Claude</div></div>
          </div>
        </div>""",unsafe_allow_html=True)
        c1,c2,c3=st.columns([1,2,1])
        with c2:
            if st.button("Load sample data to explore →",type="primary",use_container_width=True):
                if load_sample_to_app():
                    st.success("Sample data loaded! Reloading…"); st.rerun()
                else:
                    st.info("Place sample_workout.csv and sample_health.csv in the app folder first.")
    else:
        # ── prep data ──────────────────────────────────────────────
        if len(wdf):
            wdf["Date"]=pd.to_datetime(wdf["Date"])
            for c in ["Calories_burned","Duration_min","Heart_rate_avg","Sleep_hours","Weight_kg"]:
                wdf[c]=pd.to_numeric(wdf[c],errors="coerce")
            wdf_sorted=wdf.sort_values("Date")
            last7=wdf_sorted[wdf_sorted["Date"]>=pd.Timestamp.now()-pd.Timedelta(days=7)]
            prev7=wdf_sorted[(wdf_sorted["Date"]>=pd.Timestamp.now()-pd.Timedelta(days=14))&
                             (wdf_sorted["Date"]<pd.Timestamp.now()-pd.Timedelta(days=7))]

        if len(hdf):
            hdf["Date"]=pd.to_datetime(hdf["Date"])
            for c in ["Systolic_BP","Diastolic_BP","Blood_glucose","Total_cholesterol","BMI","Heart_rate","Oxygen_saturation"]:
                hdf[c]=pd.to_numeric(hdf[c],errors="coerce")

        # ── hero greeting banner ───────────────────────────────────
        now=datetime.now()
        day_name=now.strftime("%A")
        date_str=now.strftime("%B %d, %Y")
        total_sessions=len(wdf) if len(wdf) else 0
        total_kcal=int(wdf["Calories_burned"].sum()) if len(wdf) else 0
        last_activity=wdf_sorted["Activity"].iloc[-1] if len(wdf) else "—"
        last_date=wdf_sorted["Date"].iloc[-1].strftime("%b %d") if len(wdf) else "—"

        st.markdown(f"""
        <style>
        .db-hero{{
          margin:0;padding:36px 40px 32px;
          background:linear-gradient(135deg,#1C1C1E 0%,#2C2C2E 100%);
          position:relative;overflow:hidden;
        }}
        .db-hero::before{{content:'';position:absolute;top:-60px;right:-60px;
          width:280px;height:280px;border-radius:50%;
          background:radial-gradient(circle,rgba(255,59,48,0.18) 0%,transparent 70%);pointer-events:none}}
        .db-hero::after{{content:'';position:absolute;bottom:-80px;left:30%;
          width:200px;height:200px;border-radius:50%;
          background:radial-gradient(circle,rgba(0,122,255,0.12) 0%,transparent 70%);pointer-events:none}}
        .db-hero-top{{display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:16px}}
        .db-hero-left{{}}
        .db-hero-eyebrow{{font-size:11px;font-weight:700;letter-spacing:1px;text-transform:uppercase;
          color:rgba(255,255,255,0.4);margin-bottom:8px}}
        .db-hero-greeting{{font-size:34px;font-weight:800;color:#fff;letter-spacing:-.9px;line-height:1.1;margin-bottom:6px}}
        .db-hero-date{{font-size:14px;color:rgba(255,255,255,0.45);font-weight:400}}
        .db-hero-pills{{display:flex;gap:8px;flex-wrap:wrap;margin-top:24px}}
        .db-pill{{display:inline-flex;align-items:center;gap:6px;padding:7px 14px;
          background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.1);
          border-radius:99px;font-size:12px;font-weight:600;color:rgba(255,255,255,0.75)}}
        .db-pill-dot{{width:6px;height:6px;border-radius:50%;background:#34C759;flex-shrink:0}}
        .db-pill-dot-amber{{width:6px;height:6px;border-radius:50%;background:#FF9500;flex-shrink:0}}
        .db-hero-stats{{display:flex;gap:28px;align-items:flex-end}}
        .db-hs{{text-align:right}}
        .db-hs-val{{font-size:28px;font-weight:800;color:#fff;letter-spacing:-.6px;line-height:1}}
        .db-hs-lbl{{font-size:11px;color:rgba(255,255,255,0.4);font-weight:500;margin-top:3px;letter-spacing:.2px}}

        .db-kpi-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:24px 40px 0}}
        .db-kpi{{background:#fff;border:1px solid rgba(60,60,67,0.1);border-radius:20px;
          padding:22px 22px 18px;position:relative;overflow:hidden;
          box-shadow:0 1px 3px rgba(0,0,0,0.04),0 4px 16px rgba(0,0,0,0.03);
          transition:transform .2s,box-shadow .2s}}
        .db-kpi:hover{{transform:translateY(-2px);box-shadow:0 6px 24px rgba(0,0,0,0.08)}}
        .db-kpi-accent{{position:absolute;top:0;left:0;right:0;height:3px;border-radius:20px 20px 0 0}}
        .db-kpi-icon{{width:36px;height:36px;border-radius:10px;display:flex;align-items:center;
          justify-content:center;font-size:16px;margin-bottom:14px}}
        .db-kpi-val{{font-size:26px;font-weight:800;color:#1C1C1E;letter-spacing:-.6px;line-height:1;margin-bottom:4px}}
        .db-kpi-unit{{font-size:12px;color:#AEAEB2;font-weight:400;margin-left:3px}}
        .db-kpi-lbl{{font-size:11px;font-weight:600;color:#8E8E93;letter-spacing:.3px;text-transform:uppercase;margin-bottom:10px}}
        .db-kpi-delta{{display:inline-flex;align-items:center;gap:3px;font-size:11px;font-weight:700;
          padding:3px 8px;border-radius:99px;margin-top:4px}}
        .db-kpi-delta-up{{background:rgba(52,199,89,.1);color:#30A852}}
        .db-kpi-delta-dn{{background:rgba(255,59,48,.1);color:#D93025}}
        .db-kpi-delta-neu{{background:rgba(118,118,128,.08);color:#8E8E93}}

        .db-section{{padding:28px 40px 0}}
        .db-section-head{{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}}
        .db-section-title{{font-size:17px;font-weight:700;color:#1C1C1E;letter-spacing:-.3px}}
        .db-section-sub{{font-size:12px;color:#8E8E93}}

        .db-card{{background:#fff;border:1px solid rgba(60,60,67,0.1);border-radius:20px;
          padding:24px;box-shadow:0 1px 3px rgba(0,0,0,0.03),0 4px 16px rgba(0,0,0,0.03)}}

        .db-health-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}
        .db-hc{{background:#fff;border:1px solid rgba(60,60,67,0.1);border-radius:18px;
          padding:20px;box-shadow:0 1px 3px rgba(0,0,0,0.04);position:relative;overflow:hidden}}
        .db-hc-bar{{position:absolute;left:0;top:0;bottom:0;width:4px;border-radius:18px 0 0 18px}}
        .db-hc-inner{{padding-left:8px}}
        .db-hc-eye{{font-size:10px;font-weight:700;letter-spacing:.5px;text-transform:uppercase;
          color:#8E8E93;margin-bottom:10px}}
        .db-hc-val{{font-size:22px;font-weight:800;color:#1C1C1E;letter-spacing:-.5px;line-height:1;margin-bottom:4px}}
        .db-hc-unit{{font-size:11px;color:#AEAEB2;font-weight:400}}
        .db-hc-ref{{font-size:11px;color:#C7C7CC;margin-top:8px}}

        .db-activity-row{{display:flex;align-items:center;gap:12px;padding:10px 0;
          border-bottom:1px solid rgba(60,60,67,0.06)}}
        .db-activity-row:last-child{{border-bottom:none}}
        .db-act-icon{{width:36px;height:36px;border-radius:10px;display:flex;align-items:center;
          justify-content:center;font-size:16px;flex-shrink:0;background:rgba(0,122,255,0.08)}}
        .db-act-name{{font-size:13px;font-weight:600;color:#1C1C1E}}
        .db-act-date{{font-size:11px;color:#8E8E93;margin-top:1px}}
        .db-act-cal{{margin-left:auto;font-size:13px;font-weight:700;color:#1C1C1E}}
        .db-act-dur{{font-size:11px;color:#8E8E93;text-align:right;margin-top:1px}}
        .db-bar-wrap{{flex:1;max-width:80px}}
        .db-bar-bg{{background:rgba(0,122,255,0.07);border-radius:99px;height:4px;overflow:hidden}}
        .db-bar-fill{{height:100%;border-radius:99px;background:#007AFF}}

        .db-streak{{display:flex;gap:4px;align-items:flex-end;height:48px}}
        .db-streak-day{{flex:1;border-radius:4px 4px 0 0;min-height:4px;transition:height .3s}}
        </style>

        <div class="db-hero">
          <div class="db-hero-top">
            <div class="db-hero-left">
              <div class="db-hero-eyebrow">{day_name} · {date_str}</div>
              <div class="db-hero-greeting">{greet} 👋</div>
              <div class="db-hero-date">Here's your health & fitness snapshot</div>
              <div class="db-hero-pills">
                <div class="db-pill"><span class="db-pill-dot"></span>AI connected</div>
                <div class="db-pill"><span class="db-pill-dot-amber"></span>Last activity: {last_activity} on {last_date}</div>
              </div>
            </div>
            <div class="db-hero-stats">
              <div class="db-hs">
                <div class="db-hs-val">{total_sessions}</div>
                <div class="db-hs-lbl">Total sessions</div>
              </div>
              <div class="db-hs">
                <div class="db-hs-val">{total_kcal:,}</div>
                <div class="db-hs-lbl">Total kcal burned</div>
              </div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── KPI cards ──────────────────────────────────────────────
        if len(wdf):
            avg_cal   = wdf["Calories_burned"].mean()
            avg_sleep = wdf["Sleep_hours"].mean()
            avg_hr    = wdf["Heart_rate_avg"].mean()
            wt_series = wdf_sorted["Weight_kg"].dropna()
            cur_wt    = wt_series.iloc[-1] if len(wt_series) else None
            wt_delta  = (wt_series.iloc[-1]-wt_series.iloc[0]) if len(wt_series)>1 else None

            # 7-day vs prev-7 deltas
            cal7  = last7["Calories_burned"].mean() if len(last7) else avg_cal
            calp  = prev7["Calories_burned"].mean() if len(prev7) else avg_cal
            cal_d = ((cal7-calp)/calp*100) if calp else 0
            slp7  = last7["Sleep_hours"].mean() if len(last7) else avg_sleep
            slpp  = prev7["Sleep_hours"].mean() if len(prev7) else avg_sleep
            slp_d = ((slp7-slpp)/slpp*100) if slpp else 0
            hr7   = last7["Heart_rate_avg"].mean() if len(last7) else avg_hr
            hrp   = prev7["Heart_rate_avg"].mean() if len(prev7) else avg_hr
            hr_d  = ((hr7-hrp)/hrp*100) if hrp else 0
            ses7  = len(last7)
            sesp  = len(prev7)
            ses_d = ses7-sesp

            def delta_html(v, unit="", higher_is_better=True, is_abs=False):
                if is_abs:
                    sign="+"+str(int(v)) if v>0 else str(int(v))
                    cls="db-kpi-delta-up" if (v>0)==higher_is_better else "db-kpi-delta-dn"
                    return f'<div class="db-kpi-delta {cls}">{sign} vs last week</div>'
                if abs(v)<0.5: return f'<div class="db-kpi-delta db-kpi-delta-neu">≈ same as last week</div>'
                sign="+" if v>0 else ""
                cls="db-kpi-delta-up" if (v>0)==higher_is_better else "db-kpi-delta-dn"
                return f'<div class="db-kpi-delta {cls}">{sign}{v:.1f}% vs last week</div>'

            st.markdown(f"""
            <div class="db-kpi-grid">
              <div class="db-kpi">
                <div class="db-kpi-accent" style="background:#007AFF"></div>
                <div class="db-kpi-icon" style="background:rgba(0,122,255,.08)">🏃</div>
                <div class="db-kpi-lbl">Sessions this week</div>
                <div class="db-kpi-val">{ses7}<span class="db-kpi-unit">workouts</span></div>
                {delta_html(ses_d,is_abs=True)}
              </div>
              <div class="db-kpi">
                <div class="db-kpi-accent" style="background:#FF9500"></div>
                <div class="db-kpi-icon" style="background:rgba(255,149,0,.08)">🔥</div>
                <div class="db-kpi-lbl">Avg calories burned</div>
                <div class="db-kpi-val">{avg_cal:,.0f}<span class="db-kpi-unit">kcal</span></div>
                {delta_html(cal_d)}
              </div>
              <div class="db-kpi">
                <div class="db-kpi-accent" style="background:#34C759"></div>
                <div class="db-kpi-icon" style="background:rgba(52,199,89,.08)">😴</div>
                <div class="db-kpi-lbl">Avg sleep</div>
                <div class="db-kpi-val">{avg_sleep:.1f}<span class="db-kpi-unit">hrs</span></div>
                {delta_html(slp_d)}
              </div>
              <div class="db-kpi">
                <div class="db-kpi-accent" style="background:#FF3B30"></div>
                <div class="db-kpi-icon" style="background:rgba(255,59,48,.08)">❤️</div>
                <div class="db-kpi-lbl">{'Current weight' if cur_wt else 'Avg heart rate'}</div>
                <div class="db-kpi-val">{f'{cur_wt:.1f}' if cur_wt else f'{avg_hr:.0f}'}<span class="db-kpi-unit">{'kg' if cur_wt else 'bpm'}</span></div>
                {delta_html(wt_delta or hr_d, higher_is_better=False, is_abs=bool(wt_delta))}
              </div>
            </div>
            """, unsafe_allow_html=True)

        # ── charts row ────────────────────────────────────────────
        if len(wdf):
            st.markdown('<div class="db-section">', unsafe_allow_html=True)
            c1, c2 = st.columns([3, 2], gap="medium")

            with c1:
                st.markdown('<div class="db-section-head"><span class="db-section-title">Calories burned over time</span><span class="db-section-sub">Daily totals</span></div>', unsafe_allow_html=True)
                tr = wdf_sorted.groupby("Date")["Calories_burned"].sum().reset_index()
                f2 = px.area(tr, x="Date", y="Calories_burned", color_discrete_sequence=[BLUE])
                f2.update_traces(line_width=2, fillcolor="rgba(0,122,255,0.08)", line_color=BLUE)
                f2.update_layout(showlegend=False, xaxis_title="", yaxis_title="kcal")
                st.plotly_chart(sc(f2, 260), use_container_width=True)

            with c2:
                st.markdown('<div class="db-section-head"><span class="db-section-title">Activity mix</span><span class="db-section-sub">All time</span></div>', unsafe_allow_html=True)
                ac = wdf["Activity"].value_counts().reset_index(); ac.columns=["Activity","Count"]
                fp = px.pie(ac, names="Activity", values="Count", color_discrete_sequence=PAL, hole=0.58)
                fp.update_traces(textfont_size=10, textposition="outside")
                fp.update_layout(showlegend=True, legend=dict(font=dict(size=10), orientation="v"))
                st.plotly_chart(sc(fp, 260), use_container_width=True)

            st.markdown('</div>', unsafe_allow_html=True)

        # ── recent sessions + health side by side ─────────────────
        st.markdown('<div class="db-section" style="padding-bottom:40px">', unsafe_allow_html=True)
        left, right = st.columns([1, 1], gap="medium")

        with left:
            st.markdown('<div class="db-section-head"><span class="db-section-title">Recent workouts</span></div>', unsafe_allow_html=True)
            if len(wdf):
                act_icons = {"Running":"🏃","Cycling":"🚴","Swimming":"🏊","HIIT":"⚡","Yoga":"🧘",
                             "Weight Training":"🏋️","Walking":"🚶","Pilates":"🤸","Boxing":"🥊","Other":"💪"}
                recent = wdf_sorted.tail(5).iloc[::-1]
                max_cal = recent["Calories_burned"].max() or 1
                rows_html = ""
                for _, row in recent.iterrows():
                    icon = act_icons.get(str(row.get("Activity","")),"💪")
                    act_name = row.get("Activity","—")
                    dt = pd.to_datetime(row["Date"]).strftime("%b %d") if pd.notna(row["Date"]) else "—"
                    kcal = int(row["Calories_burned"]) if pd.notna(row.get("Calories_burned")) else 0
                    dur = int(row["Duration_min"]) if pd.notna(row.get("Duration_min")) else 0
                    pct = int(kcal/max_cal*100)
                    rows_html += f"""
                    <div class="db-activity-row">
                      <div class="db-act-icon">{icon}</div>
                      <div style="flex:1;min-width:0">
                        <div class="db-act-name">{act_name}</div>
                        <div class="db-act-date">{dt} · {dur} min</div>
                      </div>
                      <div class="db-bar-wrap">
                        <div class="db-bar-bg"><div class="db-bar-fill" style="width:{pct}%"></div></div>
                      </div>
                      <div style="min-width:52px;text-align:right">
                        <div class="db-act-cal">{kcal}</div>
                        <div class="db-act-dur">kcal</div>
                      </div>
                    </div>"""
                st.markdown(f'<div class="db-card">{rows_html}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="db-card" style="color:#8E8E93;font-size:14px;text-align:center;padding:40px">No workouts yet</div>', unsafe_allow_html=True)

        with right:
            st.markdown('<div class="db-section-head"><span class="db-section-title">Latest health vitals</span></div>', unsafe_allow_html=True)
            if len(hdf):
                last = hdf.sort_values("Date").iloc[-1]
                try:
                    sv=float(last.get("Systolic_BP",120)); dv=float(last.get("Diastolic_BP",80))
                    gv=float(last.get("Blood_glucose",90)); tv=float(last.get("Total_cholesterol",180))
                    bv=float(last.get("BMI",22)); hrv=float(last.get("Heart_rate",72))
                    o2=float(last.get("Oxygen_saturation",98))
                    bl,bc=bplbl(sv,dv); gl,gc=glbl(gv); cl,cc=clbl(tv); mbl,mbc=blbl(bv)
                    bar_colors={"b-g":"#34C759","b-y":"#FF9500","b-r":"#FF3B30"}
                    def vital_row(label, val, unit, ref, status_cls):
                        col=bar_colors.get(status_cls,"#C7C7CC")
                        lbl,_=bplbl(sv,dv) if "Pressure" in label else (glbl(gv)[0] if "Glucose" in label else (clbl(tv)[0] if "Chol" in label else (blbl(bv)[0] if "BMI" in label else ("Normal","b-g"))))
                        return f"""<div class="db-hc">
                          <div class="db-hc-bar" style="background:{col}"></div>
                          <div class="db-hc-inner">
                            <div class="db-hc-eye">{label}</div>
                            <div class="db-hc-val">{val}<span class="db-hc-unit"> {unit}</span></div>
                            <div class="db-hc-ref">Ref: {ref}</div>
                          </div></div>"""
                    st.markdown(f"""<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
                      {vital_row("Blood Pressure",f"{int(sv)}/{int(dv)}","mmHg","&lt;120/80",bc)}
                      {vital_row("Blood Glucose",int(gv),"mg/dL","70–99",gc)}
                      {vital_row("Total Cholesterol",int(tv),"mg/dL","&lt;200",cc)}
                      {vital_row("BMI",bv,"","18.5–24.9",mbc)}
                      {vital_row("Heart Rate",int(hrv),"bpm","60–100","b-g" if 60<=hrv<=100 else "b-y")}
                      {vital_row("O₂ Saturation",int(o2),"%","95–100","b-g" if o2>=95 else "b-r")}
                    </div>""", unsafe_allow_html=True)
                except Exception as e:
                    st.markdown(f'<div class="db-card" style="color:#8E8E93;font-size:14px">Could not display vitals</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="db-card" style="color:#8E8E93;font-size:14px;text-align:center;padding:40px">No health records yet</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# LOG WORKOUT
# ═══════════════════════════════════════════════════════════════
elif "Workout" in page:
    phdr("Track","Log Workout","Record your session — saved instantly to your device.")

    with st.expander("📂  Load from CSV file instead"):
        ufile=st.file_uploader("Upload a workout CSV",type=["csv"],label_visibility="collapsed")
        if ufile:
            try:
                udf=pd.read_csv(ufile)
                existing=lcsv(WORKOUT_CSV,WC)
                merged=pd.concat([existing,udf],ignore_index=True)
                merged.to_csv(WORKOUT_CSV,index=False)
                st.success(f"✅ Imported {len(udf)} rows from CSV!")
            except Exception as e: st.error(f"Error: {e}")

    st.markdown("<div style='padding:0 40px'>",unsafe_allow_html=True)
    with st.form("wf",clear_on_submit=True):
        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(0,122,255,.1)">👤</div><div class="fc-label">Personal Info</div></div>',unsafe_allow_html=True)
        c1,c2,c3,c4=st.columns(4,gap="medium")
        name=c1.text_input("Full name",placeholder="Alex Johnson")
        age=c2.number_input("Age",10,100,28)
        gender=c3.selectbox("Gender",["Male","Female","Non-binary","Prefer not to say"])
        ld=c4.date_input("Date",value=date.today())
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(52,199,89,.1)">🏋️</div><div class="fc-label">Workout Details</div></div>',unsafe_allow_html=True)
        w1,w2,w3=st.columns(3,gap="medium")
        act=w1.selectbox("Activity",["Running","Cycling","Swimming","HIIT","Yoga","Weight Training","Walking","Pilates","Boxing","Other"])
        inten=w2.selectbox("Intensity",["Low","Medium","High"])
        dur=w3.number_input("Duration (min)",5,360,35)
        w4,w5=st.columns(2,gap="medium")
        hr_avg=w4.number_input("Avg heart rate (bpm)",40,220,138)
        wt=w5.number_input("Body weight (kg)",30.0,250.0,82.0,step=0.1)
        ac=cal_est(act,dur,inten)
        st.info(f"⚡ Estimated burn: **{ac} kcal** — override below if you have a tracker reading.")
        cal=st.number_input("Calories burned (kcal)",0,5000,ac)
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(255,149,0,.1)">🌙</div><div class="fc-label">Recovery & Wellness</div></div>',unsafe_allow_html=True)
        r1,r2,r3=st.columns(3,gap="medium")
        slp=r1.number_input("Sleep last night (hrs)",0.0,16.0,7.5,step=0.5)
        wat=r2.number_input("Water today (glasses)",0,30,8)
        mood=r3.selectbox("Mood",["Great 😊","Energized 💪","Okay 😐","Tired 😴","Stressed 😤"])
        notes=st.text_area("Notes",placeholder="New PB? Felt strong? Anything worth noting…",height=80)
        st.markdown("</div>",unsafe_allow_html=True)

        sub=st.form_submit_button("Save Workout",type="primary",use_container_width=True)

    if sub:
        srow(WORKOUT_CSV,{"Date":str(ld),"Name":name,"Age":age,"Gender":gender,"Activity":act,
             "Intensity":inten,"Duration_min":dur,"Calories_burned":cal,"Heart_rate_avg":hr_avg,
             "Sleep_hours":slp,"Water_glasses":wat,"Weight_kg":wt,"Mood":mood,"Notes":notes},WC)
        st.success(f"✅ Saved — {act} · {dur} min · {cal} kcal"); st.balloons()
    st.markdown("</div>",unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# HEALTH RECORD
# ═══════════════════════════════════════════════════════════════
elif "Health" in page:
    phdr("Biomarkers","Health Record","Log clinical measurements — tracked over time with reference ranges.")

    with st.expander("📂  Load from CSV file instead"):
        ufile2=st.file_uploader("Upload a health CSV",type=["csv"],label_visibility="collapsed",key="hup")
        if ufile2:
            try:
                udf2=pd.read_csv(ufile2)
                merged2=pd.concat([lcsv(HEALTH_CSV,HC),udf2],ignore_index=True)
                merged2.to_csv(HEALTH_CSV,index=False)
                st.success(f"✅ Imported {len(udf2)} rows!")
            except Exception as e: st.error(f"Error: {e}")

    st.markdown("<div style='padding:0 40px'>",unsafe_allow_html=True)
    with st.form("hf",clear_on_submit=True):
        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(0,122,255,.1)">👤</div><div class="fc-label">Personal Info</div></div>',unsafe_allow_html=True)
        h1,h2,h3,h4=st.columns(4,gap="medium")
        hn=h1.text_input("Full name",placeholder="Alex Johnson",key="hn")
        ha=h2.number_input("Age",10,120,28,key="ha")
        hg=h3.selectbox("Gender",["Male","Female","Non-binary","Prefer not to say"],key="hg")
        hd=h4.date_input("Date",value=date.today(),key="hd")
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(255,59,48,.1)">🩸</div><div class="fc-label">Blood Pressure<span class="fc-ref">· Ref &lt;120/80 mmHg</span></div></div>',unsafe_allow_html=True)
        b1,b2=st.columns(2,gap="medium")
        sys=b1.number_input("Systolic — upper (mmHg)",60,250,128)
        dia=b2.number_input("Diastolic — lower (mmHg)",40,160,84)
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(255,149,0,.1)">🩸</div><div class="fc-label">Blood Glucose<span class="fc-ref">· Fasting normal 70–99 mg/dL</span></div></div>',unsafe_allow_html=True)
        g1,g2=st.columns(2,gap="medium")
        glc=g1.number_input("Blood glucose (mg/dL)",40,600,98)
        bgt=g2.selectbox("Reading type",["Fasting","Post-meal (2h)","Random"])
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(94,92,230,.1)">🧪</div><div class="fc-label">Lipid Panel<span class="fc-ref">· Total &lt;200 · LDL &lt;100 · HDL &gt;60 mg/dL</span></div></div>',unsafe_allow_html=True)
        l1,l2,l3,l4=st.columns(4,gap="medium")
        tc=l1.number_input("Total cholesterol",50,600,205)
        hdl=l2.number_input("HDL (good)",10,150,48)
        ldl=l3.number_input("LDL (bad)",10,400,132)
        trg=l4.number_input("Triglycerides",10,1000,125)
        st.markdown("</div>",unsafe_allow_html=True)

        st.markdown('<div class="fc"><div class="fc-head"><div class="fc-icon" style="background:rgba(52,199,89,.1)">📏</div><div class="fc-label">Body Metrics & Vitals</div></div>',unsafe_allow_html=True)
        v1,v2,v3,v4,v5=st.columns(5,gap="medium")
        hwt=v1.number_input("Weight (kg)",20.0,300.0,82.4,step=0.1,key="hwt")
        hht=v2.number_input("Height (cm)",100.0,250.0,180.0,step=0.5,key="hht")
        bmi=round(hwt/((hht/100)**2),1)
        v3.metric("BMI (auto)",bmi)
        tmp=v4.number_input("Temp (°C)",34.0,42.0,36.6,step=0.1)
        spo=v5.number_input("O₂ sat (%)",70,100,98)
        hhr=st.number_input("Resting heart rate (bpm)",30,220,74)
        hnt=st.text_area("Clinical notes",placeholder="Fasting duration, medications, context…",height=72)
        st.markdown("</div>",unsafe_allow_html=True)

        hs=st.form_submit_button("Save Health Record",type="primary",use_container_width=True)

    if hs:
        srow(HEALTH_CSV,{"Date":str(hd),"Name":hn,"Age":ha,"Gender":hg,
             "Systolic_BP":sys,"Diastolic_BP":dia,"Heart_rate":hhr,"Blood_glucose":glc,
             "Total_cholesterol":tc,"HDL":hdl,"LDL":ldl,"Triglycerides":trg,
             "BMI":bmi,"Temperature_C":tmp,"Oxygen_saturation":spo,"Notes":hnt},HC)
        st.success("✅ Health record saved")
        bl2,bc2=bplbl(sys,dia); gl2,gc2=glbl(glc); cl2,cc2=clbl(tc); ml2,mc2=blbl(bmi)
        st.markdown('<div class="hg">'
            +hcard("Blood Pressure",f"{sys}/{dia}","mmHg",bl2,bc2,"&lt;120/80")
            +hcard("Blood Glucose",glc,"mg/dL",gl2,gc2,"70–99 fasting")
            +hcard("Total Cholesterol",tc,"mg/dL",cl2,cc2,"&lt;200")
            +hcard("BMI",bmi,"",ml2,mc2,"18.5–24.9")
            +'</div>',unsafe_allow_html=True)
    st.markdown("</div>",unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# ANALYTICS
# ═══════════════════════════════════════════════════════════════
elif "Analytics" in page:
    phdr("Insights","Analytics","Visual trends drawn from your logged data.")
    wdf=lcsv(WORKOUT_CSV,WC); hdf=lcsv(HEALTH_CSV,HC)

    if len(wdf)==0 and len(hdf)==0:
        st.markdown("<div style='padding:0 40px'>",unsafe_allow_html=True)
        st.info("No data yet — log workouts and health records to unlock analytics.")
        st.markdown("</div>",unsafe_allow_html=True)
    else:
        ta,tb=st.tabs(["💪  Fitness","🩺  Health Biomarkers"])

        with ta:
            if len(wdf)==0: st.info("No workout data yet.")
            else:
                wdf["Date"]=pd.to_datetime(wdf["Date"])
                for c in ["Calories_burned","Duration_min","Heart_rate_avg","Sleep_hours","Water_glasses","Weight_kg"]:
                    wdf[c]=pd.to_numeric(wdf[c],errors="coerce")
                NC=["Calories_burned","Duration_min","Heart_rate_avg","Sleep_hours","Water_glasses","Weight_kg"]

                m1,m2,m3,m4=st.columns(4,gap="medium")
                m1.metric("Total sessions",len(wdf))
                m2.metric("Total kcal burned",f"{wdf['Calories_burned'].sum():,.0f}")
                m3.metric("Active minutes",f"{wdf['Duration_min'].sum():,.0f}")
                m4.metric("Avg heart rate",f"{wdf['Heart_rate_avg'].mean():.0f} bpm")

                st.markdown("<div class='divider'></div>",unsafe_allow_html=True)
                c1,c2=st.columns(2,gap="medium")
                with c1:
                    ac=wdf["Activity"].value_counts().reset_index(); ac.columns=["Activity","Count"]
                    f=px.bar(ac,x="Activity",y="Count",color="Activity",color_discrete_sequence=PAL,title="Sessions by Activity")
                    f.update_traces(marker_line_width=0,width=0.55); f.update_layout(showlegend=False)
                    st.plotly_chart(sc(f,300),use_container_width=True)
                with c2:
                    fp=px.pie(ac,names="Activity",values="Count",color_discrete_sequence=PAL,title="Activity Split",hole=0.52)
                    fp.update_traces(textfont_size=11)
                    st.plotly_chart(sc(fp,300),use_container_width=True)

                if "Activity" in wdf.columns and "Intensity" in wdf.columns:
                    hp=wdf.groupby(["Activity","Intensity"])["Calories_burned"].mean().round(0).reset_index()
                    hpp=hp.pivot(index="Activity",columns="Intensity",values="Calories_burned").fillna(0)
                    fh=go.Figure(go.Heatmap(z=hpp.values,x=hpp.columns.tolist(),y=hpp.index.tolist(),
                        colorscale=[[0,"#EFF5FF"],[0.5,BLUE],[1,"#0040CC"]],
                        text=hpp.values.astype(int),texttemplate="%{text}",
                        textfont=dict(size=11,color="#fff"),showscale=False))
                    fh.update_layout(**PCFG,height=280,title_text="Avg kcal — Activity × Intensity")
                    fh.update_xaxes(tickfont=dict(size=11,color="#8E8E93"))
                    fh.update_yaxes(tickfont=dict(size=11,color="#8E8E93"))
                    st.plotly_chart(fh,use_container_width=True)

                st.markdown("<div class='divider'></div>",unsafe_allow_html=True)
                st.markdown('<div class="sh-sm">Trend Over Time</div>',unsafe_allow_html=True)
                yc=st.selectbox("Metric",NC,label_visibility="collapsed")
                tr=wdf.groupby("Date")[yc].mean().reset_index()
                ft=px.area(tr,x="Date",y=yc,color_discrete_sequence=[BLUE],title=f"{yc.replace('_',' ')} over time")
                ft.update_traces(line_width=2.5,fillcolor="rgba(0,122,255,0.07)"); ft.update_layout(showlegend=False)
                st.plotly_chart(sc(ft,300),use_container_width=True)

                st.markdown("<div class='divider'></div>",unsafe_allow_html=True)
                c3,c4=st.columns(2,gap="medium")
                with c3:
                    fs=px.scatter(wdf,x="Sleep_hours",y="Calories_burned",color="Activity",
                                  color_discrete_sequence=PAL,title="Sleep vs Calories Burned")
                    fs.update_traces(marker_size=8)
                    st.plotly_chart(sc(fs,320),use_container_width=True)
                with c4:
                    corr=wdf[NC].corr()
                    fc=go.Figure(go.Heatmap(z=corr.values.round(2),
                        x=[c.replace("_"," ") for c in corr.columns],
                        y=[c.replace("_"," ") for c in corr.index],
                        colorscale=[[0,RED],[0.5,"#F5F5F7"],[1,BLUE]],
                        zmin=-1,zmax=1,text=corr.values.round(2),
                        texttemplate="%{text}",textfont=dict(size=10),showscale=False))
                    fc.update_layout(**PCFG,height=320,title_text="Correlation Matrix")
                    fc.update_xaxes(tickfont=dict(size=10,color="#8E8E93"),tickangle=-30)
                    fc.update_yaxes(tickfont=dict(size=10,color="#8E8E93"))
                    st.plotly_chart(fc,use_container_width=True)

                if wdf["Weight_kg"].notna().any():
                    st.markdown("<div class='divider'></div>",unsafe_allow_html=True)
                    wtd=wdf[wdf["Weight_kg"].notna()].groupby("Date")["Weight_kg"].mean().reset_index()
                    fw=px.line(wtd,x="Date",y="Weight_kg",color_discrete_sequence=[PURPLE],
                               markers=True,title="Weight Trend")
                    fw.update_traces(line_width=2.5,marker_size=7)
                    st.plotly_chart(sc(fw,280),use_container_width=True)

        with tb:
            if len(hdf)==0: st.info("No health data yet.")
            else:
                hdf["Date"]=pd.to_datetime(hdf["Date"])
                for c in ["Systolic_BP","Diastolic_BP","Heart_rate","Blood_glucose",
                          "Total_cholesterol","HDL","LDL","Triglycerides","BMI","Oxygen_saturation"]:
                    hdf[c]=pd.to_numeric(hdf[c],errors="coerce")

                last=hdf.iloc[-1]
                m1,m2,m3,m4=st.columns(4,gap="medium")
                m1.metric("Records",len(hdf))
                m2.metric("Latest BP",f"{int(last.get('Systolic_BP',0))}/{int(last.get('Diastolic_BP',0))}")
                m3.metric("Latest Glucose",f"{last.get('Blood_glucose','—')} mg/dL")
                m4.metric("Latest BMI",f"{last.get('BMI','—')}")

                st.markdown("<div class='divider'></div>",unsafe_allow_html=True)
                c1,c2=st.columns(2,gap="medium")
                with c1:
                    fb=go.Figure()
                    fb.add_trace(go.Scatter(x=hdf["Date"],y=hdf["Systolic_BP"],name="Systolic",
                        line=dict(color=RED,width=2.5),mode="lines+markers",marker=dict(size=7)))
                    fb.add_trace(go.Scatter(x=hdf["Date"],y=hdf["Diastolic_BP"],name="Diastolic",
                        line=dict(color=AMBER,width=2.5),mode="lines+markers",marker=dict(size=7)))
                    fb.add_hrect(y0=0,y1=120,fillcolor="rgba(52,199,89,0.04)",line_width=0)
                    fb.add_hline(y=120,line_dash="dot",line_color="rgba(52,199,89,0.4)",
                        annotation_text="Target",annotation_font=dict(size=10,color="#8E8E93"))
                    fb.update_layout(title="Blood Pressure")
                    st.plotly_chart(sc(fb,300),use_container_width=True)
                with c2:
                    fg=px.line(hdf,x="Date",y="Blood_glucose",color_discrete_sequence=[PURPLE],markers=True,title="Blood Glucose")
                    fg.add_hrect(y0=70,y1=99,fillcolor="rgba(52,199,89,0.05)",line_width=0)
                    fg.add_hline(y=126,line_dash="dot",line_color="rgba(255,59,48,0.35)",
                        annotation_text="Diabetic threshold",annotation_font=dict(size=10,color="#8E8E93"))
                    fg.update_traces(line_width=2.5,marker_size=7)
                    st.plotly_chart(sc(fg,300),use_container_width=True)

                st.markdown("<div class='divider'></div>",unsafe_allow_html=True)
                fl=go.Figure()
                for col,color in [("Total_cholesterol",RED),("HDL",GREEN),("LDL",AMBER),("Triglycerides",BLUE)]:
                    if hdf[col].notna().any():
                        fl.add_trace(go.Scatter(x=hdf["Date"],y=hdf[col],name=col.replace("_"," "),
                            line=dict(color=color,width=2.5),mode="lines+markers",marker=dict(size=7)))
                fl.update_layout(title="Lipid Panel Trends")
                st.plotly_chart(sc(fl,300),use_container_width=True)

                if hdf["BMI"].notna().any():
                    st.markdown("<div class='divider'></div>",unsafe_allow_html=True)
                    fa=px.area(hdf,x="Date",y="BMI",color_discrete_sequence=[TEAL],title="BMI Trend")
                    fa.update_traces(line_width=2.5,fillcolor="rgba(90,200,250,0.07)")
                    fa.add_hrect(y0=18.5,y1=24.9,fillcolor="rgba(52,199,89,0.05)",line_width=0)
                    fa.add_hline(y=24.9,line_dash="dot",line_color="rgba(52,199,89,0.35)",
                        annotation_text="Normal range",annotation_font=dict(size=10,color="#8E8E93"))
                    st.plotly_chart(sc(fa,280),use_container_width=True)

# ═══════════════════════════════════════════════════════════════
# AI INSIGHTS
# ═══════════════════════════════════════════════════════════════
elif "AI" in page:
    phdr("Intelligence","AI Insights","Claude surfaces what matters from your data.")
    wdf=lcsv(WORKOUT_CSV,WC); hdf=lcsv(HEALTH_CSV,HC)

    st.markdown("<div style='padding:0 40px'>",unsafe_allow_html=True)
    if not ai_on:
        st.markdown('<div class="ai-wrap"><div class="ai-top"><div class="ai-av">✦</div>'
            '<div><div class="ai-nm">Claude</div><div class="ai-lbl">Not ready — ANTHROPIC_API_KEY not found</div></div></div>'
            'Add your key to the <code>.env</code> file and restart the app.</div>',
            unsafe_allow_html=True)
    elif len(wdf)==0 and len(hdf)==0:
        st.info("Log some data first, then come back for AI insights.")
    else:
        mode=st.selectbox("Analysis type",[
            "Full health & fitness summary","Fitness performance analysis",
            "Health biomarker review","Risk flags & anomalies",
            "Personalised recommendations","Progress over time","Custom question"])
        cq=""
        if mode=="Custom question":
            cq=st.text_area("Question",placeholder="e.g. Is my BP trending in the right direction?",height=80,label_visibility="collapsed")
        c1,_=st.columns([1,3])
        with c1:
            run=st.button("Analyse →",type="primary",use_container_width=True)
        if run:
            with st.spinner("Claude is reading your data…"):
                try:
                    parts=[]
                    if len(wdf): parts.append(f"WORKOUT DATA ({len(wdf)} sessions):\n{wdf.tail(20).to_csv(index=False)}")
                    if len(hdf): parts.append(f"HEALTH RECORDS ({len(hdf)} entries):\n{hdf.tail(10).to_csv(index=False)}")
                    prompts={
                        "Full health & fitness summary":"Comprehensive summary covering fitness performance and health biomarkers. Highlight wins and concerns.",
                        "Fitness performance analysis":"Analyse workout patterns, calorie trends, activity variety, and recovery metrics.",
                        "Health biomarker review":"Review blood work and vitals. Flag readings outside normal ranges in plain language.",
                        "Risk flags & anomalies":"Identify concerning patterns or values outside safe ranges. Be specific.",
                        "Personalised recommendations":"Give 6 specific actionable recommendations split between fitness and health.",
                        "Progress over time":"What is improving, stagnating, and what to focus on next?",
                        "Custom question":cq or "Give a general health and fitness summary.",
                    }
                    user_prompt=f"""DATA:\n{chr(10).join(parts)}\n\nTASK: {prompts[mode]}\n\nFormat: bold headers, bullets, specific numbers, relevant emoji. Always recommend consulting a doctor for clinical concerns. Under 500 words."""
                    res = claude_complete(
                        system_prompt="You are an expert personal health and fitness analyst.",
                        user_prompt=user_prompt,
                    )
                    st.markdown(f'<div class="ai-wrap"><div class="ai-top"><div class="ai-av">✦</div>'
                        f'<div><div class="ai-nm">Claude</div><div class="ai-lbl">{mode}</div></div></div>{res}</div>',
                        unsafe_allow_html=True)
                    st.markdown("<div style='height:12px'></div>",unsafe_allow_html=True)
                    st.download_button("↓  Save analysis",res.encode(),"fittrack_analysis.txt","text/plain",use_container_width=False)
                except Exception as e: st.error(f"Claude API error: {e}")
    st.markdown("</div>",unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# CHAT
# ═══════════════════════════════════════════════════════════════
elif "Chat" in page:
    phdr("Assistant","Chat","Ask anything about your health and fitness data.")
    wdf=lcsv(WORKOUT_CSV,WC); hdf=lcsv(HEALTH_CSV,HC)
    st.markdown("<div style='padding:0 40px'>",unsafe_allow_html=True)

    if not ai_on:
        st.markdown('<div class="ai-wrap"><div class="ai-top"><div class="ai-av">✦</div>'
            '<div><div class="ai-nm">Claude</div><div class="ai-lbl">Not ready</div></div></div>'
            'Add your key to the <code>.env</code> file and restart the app.<br><br>'
            '<span style="color:#8E8E93">Try: "Is my blood pressure improving?" · "Which workout burns most calories?" · "How much have I improved this month?"</span></div>',
            unsafe_allow_html=True)
    else:
        if "chat" not in st.session_state: st.session_state.chat=[]

        parts=[]
        if len(wdf): parts.append(f"WORKOUTS ({len(wdf)}):\n{wdf.tail(15).to_csv(index=False)}")
        if len(hdf): parts.append(f"HEALTH:\n{hdf.tail(10).to_csv(index=False)}")
        data_ctx = "\n".join(parts) or "No data logged yet."
        sys_prompt = f"You are a personal health & fitness assistant.\n\nUSER DATA:\n{data_ctx}\n\nAnswer in 3–5 sentences with specific numbers where available. Recommend a doctor for clinical decisions. End with a relevant follow-up question."

        for m in st.session_state.chat:
            with st.chat_message(m["role"]): st.markdown(m["content"])

        ui=st.chat_input("Ask about your health or fitness…")
        if ui:
            st.session_state.chat.append({"role":"user","content":ui})
            with st.chat_message("user"): st.markdown(ui)
            with st.chat_message("assistant"):
                with st.spinner(""):
                    try:
                        history = st.session_state.chat[:-1][-10:]
                        reply = claude_chat(sys_prompt, history, ui)
                        st.markdown(reply)
                        st.session_state.chat.append({"role":"assistant","content":reply})
                    except Exception as e: st.error(str(e))

        if st.session_state.get("chat"):
            c1,_=st.columns([1,4])
            with c1:
                if st.button("Clear",type="secondary",use_container_width=True):
                    st.session_state.chat=[]; st.rerun()
    st.markdown("</div>",unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# RECORDS
# ═══════════════════════════════════════════════════════════════
elif "Records" in page:
    phdr("History","My Records","Browse, search and export all your logged data.")
    wdf=lcsv(WORKOUT_CSV,WC); hdf=lcsv(HEALTH_CSV,HC)

    rt1,rt2=st.tabs(["💪  Workouts","🩺  Health Log"])
    with rt1:
        if len(wdf)==0: st.info("No workouts logged yet.")
        else:
            srch=st.text_input("Search",placeholder="Filter by activity, date, mood…",label_visibility="collapsed")
            d=wdf.copy()
            if srch:
                msk=d.apply(lambda c:c.astype(str).str.contains(srch,case=False,na=False)).any(axis=1)
                d=d[msk]; st.caption(f"{len(d)} results")
            s1,s2=st.columns([3,1])
            sc2=s1.selectbox("Sort by",d.columns.tolist(),key="ws")
            sa=s2.checkbox("Ascending",True,key="wa")
            st.dataframe(d.sort_values(sc2,ascending=sa),use_container_width=True,height=420)
            c1,c2=st.columns(2,gap="medium")
            c1.download_button("↓  Download filtered",d.to_csv(index=False).encode(),"filtered_workouts.csv","text/csv",use_container_width=True)
            c2.download_button("↓  Download all",wdf.to_csv(index=False).encode(),"all_workouts.csv","text/csv",use_container_width=True)

    with rt2:
        if len(hdf)==0: st.info("No health records yet.")
        else:
            srch2=st.text_input("Search",placeholder="Filter by date, name…",label_visibility="collapsed",key="hs")
            d2=hdf.copy()
            if srch2:
                msk2=d2.apply(lambda c:c.astype(str).str.contains(srch2,case=False,na=False)).any(axis=1)
                d2=d2[msk2]; st.caption(f"{len(d2)} results")
            sh,si=st.columns([3,1])
            shc=sh.selectbox("Sort by",d2.columns.tolist(),key="hss")
            shi=si.checkbox("Ascending",True,key="hi")
            st.dataframe(d2.sort_values(shc,ascending=shi),use_container_width=True,height=420)
            c1,c2=st.columns(2,gap="medium")
            c1.download_button("↓  Download filtered",d2.to_csv(index=False).encode(),"filtered_health.csv","text/csv",use_container_width=True)
            c2.download_button("↓  Download all",hdf.to_csv(index=False).encode(),"all_health.csv","text/csv",use_container_width=True)

st.markdown('<div class="app-ft">FitTrack · Personal Health & Fitness · Powered by Claude AI</div>',unsafe_allow_html=True)