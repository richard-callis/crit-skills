"""
AFRC Critical Skills Weighted Scoring Dashboard v4
===================================================
Features: configurable thresholds, officer/enlisted toggle,
location/PEC view switching, ML trend forecasting.

Requirements: pip install dash pandas plotly scikit-learn numpy scipy
Run: python afrc_critical_skills_dash.py
"""

import dash
from dash import dcc, html, dash_table, Input, Output, State, callback, ALL, ctx
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import json, os

# ──────────────────────────────────────────────
# SAMPLE DATA — raw metric values + PEC mapping
# ──────────────────────────────────────────────
records = [
    {"afsc":"1B4X1","title":"Cyber Warfare Ops","category":"Enlisted","location":"Lackland AFB","state":"TX","rank_group":"E-5/E-6","rank":"E-6","majcom":"AFRC/10AF",
     "pec_codes":["27597F:Cyber Operations","11320F:Space Cyber Ops"],"pec_primary":"27597F",
     "order_count_3yr":62,"avg_order_days":145,"garrison_util":0.38,"fydp_cagr":0.06,"sole_source":5,
     "assigned_auth":0.72,"avail_assigned":0.65,"loss_rate":0.15,"spof":5,"enabler":5,"market":5,"pipeline_months":20,"accession_fill":0.45},
    {"afsc":"1N0X1","title":"All Source Intel","category":"Enlisted","location":"Langley AFB","state":"VA","rank_group":"E-5/E-6","rank":"E-5","majcom":"AFRC/4AF",
     "pec_codes":["35166F:ISR Operations","27597F:Cyber Operations"],"pec_primary":"35166F",
     "order_count_3yr":55,"avg_order_days":120,"garrison_util":0.32,"fydp_cagr":0.03,"sole_source":3,
     "assigned_auth":0.82,"avail_assigned":0.78,"loss_rate":0.10,"spof":4,"enabler":4,"market":3,"pipeline_months":14,"accession_fill":0.70},
    {"afsc":"1C5X1","title":"Command & Control Ops","category":"Enlisted","location":"Robins AFB","state":"GA","rank_group":"E-5/E-6","rank":"E-6","majcom":"AFRC/10AF",
     "pec_codes":["27113F:Combat Comm","28029F:C2 Systems"],"pec_primary":"27113F",
     "order_count_3yr":35,"avg_order_days":90,"garrison_util":0.25,"fydp_cagr":0.01,"sole_source":4,
     "assigned_auth":0.80,"avail_assigned":0.75,"loss_rate":0.09,"spof":5,"enabler":4,"market":2,"pipeline_months":10,"accession_fill":0.80},
    {"afsc":"4N0X1","title":"Aerospace Med Tech","category":"Enlisted","location":"Wright-Patterson AFB","state":"OH","rank_group":"E-4/E-5","rank":"E-5","majcom":"AFRC/22AF",
     "pec_codes":["84700F:Aeromedical Ops"],"pec_primary":"84700F",
     "order_count_3yr":40,"avg_order_days":95,"garrison_util":0.22,"fydp_cagr":0.00,"sole_source":5,
     "assigned_auth":0.68,"avail_assigned":0.72,"loss_rate":0.12,"spof":4,"enabler":4,"market":4,"pipeline_months":16,"accession_fill":0.55},
    {"afsc":"2A3X3","title":"Tactical Acft Maintenance","category":"Enlisted","location":"Hill AFB","state":"UT","rank_group":"E-4/E-5","rank":"E-4","majcom":"AFRC/10AF",
     "pec_codes":["27130F:Fighter Ops","27163F:Tactical Airlift"],"pec_primary":"27130F",
     "order_count_3yr":48,"avg_order_days":110,"garrison_util":0.28,"fydp_cagr":0.02,"sole_source":3,
     "assigned_auth":0.75,"avail_assigned":0.80,"loss_rate":0.11,"spof":5,"enabler":4,"market":2,"pipeline_months":12,"accession_fill":0.60},
    {"afsc":"1A8X1","title":"Airborne Crypto Linguist","category":"Enlisted","location":"Offutt AFB","state":"NE","rank_group":"E-5/E-6","rank":"E-6","majcom":"AFRC/10AF",
     "pec_codes":["35166F:ISR Operations","35168F:SIGINT Ops"],"pec_primary":"35168F",
     "order_count_3yr":18,"avg_order_days":180,"garrison_util":0.12,"fydp_cagr":0.04,"sole_source":5,
     "assigned_auth":0.58,"avail_assigned":0.60,"loss_rate":0.16,"spof":4,"enabler":5,"market":5,"pipeline_months":24,"accession_fill":0.40},
    {"afsc":"4C0X1","title":"Mental Health Svc","category":"Enlisted","location":"JB Andrews","state":"MD","rank_group":"E-6/E-7","rank":"E-7","majcom":"AFRC/22AF",
     "pec_codes":["84700F:Aeromedical Ops"],"pec_primary":"84700F",
     "order_count_3yr":25,"avg_order_days":85,"garrison_util":0.18,"fydp_cagr":0.02,"sole_source":4,
     "assigned_auth":0.65,"avail_assigned":0.62,"loss_rate":0.17,"spof":5,"enabler":5,"market":4,"pipeline_months":22,"accession_fill":0.42},
    {"afsc":"1A1X1","title":"Flight Engineer","category":"Enlisted","location":"JB McGuire-Dix","state":"NJ","rank_group":"E-6/E-7","rank":"E-7","majcom":"AFRC/22AF",
     "pec_codes":["41130F:Strat Airlift","27163F:Tactical Airlift"],"pec_primary":"41130F",
     "order_count_3yr":28,"avg_order_days":160,"garrison_util":0.18,"fydp_cagr":-0.03,"sole_source":5,
     "assigned_auth":0.60,"avail_assigned":0.55,"loss_rate":0.19,"spof":5,"enabler":5,"market":3,"pipeline_months":20,"accession_fill":0.35},
    {"afsc":"1U0X1","title":"RPA Sensor Operator","category":"Enlisted","location":"March ARB","state":"CA","rank_group":"E-4/E-5","rank":"E-4","majcom":"AFRC/4AF",
     "pec_codes":["35166F:ISR Operations","27597F:Cyber Operations"],"pec_primary":"35166F",
     "order_count_3yr":65,"avg_order_days":170,"garrison_util":0.42,"fydp_cagr":0.07,"sole_source":4,
     "assigned_auth":0.66,"avail_assigned":0.60,"loss_rate":0.14,"spof":5,"enabler":5,"market":3,"pipeline_months":15,"accession_fill":0.50},
    {"afsc":"1N4X1","title":"Fusion Analyst","category":"Enlisted","location":"Langley AFB","state":"VA","rank_group":"E-5/E-6","rank":"E-6","majcom":"AFRC/4AF",
     "pec_codes":["35166F:ISR Operations"],"pec_primary":"35166F",
     "order_count_3yr":58,"avg_order_days":130,"garrison_util":0.35,"fydp_cagr":0.05,"sole_source":4,
     "assigned_auth":0.70,"avail_assigned":0.68,"loss_rate":0.13,"spof":5,"enabler":5,"market":4,"pipeline_months":16,"accession_fill":0.48},
    {"afsc":"3F0X1","title":"Personnel","category":"Enlisted","location":"Robins AFB","state":"GA","rank_group":"E-4/E-5","rank":"E-4","majcom":"AFRC/HQ",
     "pec_codes":["28036F:Force Support"],"pec_primary":"28036F",
     "order_count_3yr":6,"avg_order_days":30,"garrison_util":0.05,"fydp_cagr":-0.01,"sole_source":2,
     "assigned_auth":0.96,"avail_assigned":0.92,"loss_rate":0.04,"spof":2,"enabler":2,"market":1,"pipeline_months":4,"accession_fill":0.98},
    {"afsc":"2S0X1","title":"Materiel Management","category":"Enlisted","location":"March ARB","state":"CA","rank_group":"E-4/E-5","rank":"E-5","majcom":"AFRC/4AF",
     "pec_codes":["28036F:Force Support"],"pec_primary":"28036F",
     "order_count_3yr":12,"avg_order_days":35,"garrison_util":0.08,"fydp_cagr":-0.02,"sole_source":2,
     "assigned_auth":0.94,"avail_assigned":0.90,"loss_rate":0.05,"spof":3,"enabler":3,"market":1,"pipeline_months":5,"accession_fill":0.92},
    # ── Officers ──
    {"afsc":"17DX","title":"Cyber Warfare Officer","category":"Officer","location":"Lackland AFB","state":"TX","rank_group":"O-3/O-4","rank":"O-3","majcom":"AFRC/10AF",
     "pec_codes":["27597F:Cyber Operations","11320F:Space Cyber Ops"],"pec_primary":"27597F",
     "order_count_3yr":42,"avg_order_days":130,"garrison_util":0.35,"fydp_cagr":0.06,"sole_source":4,
     "assigned_auth":0.68,"avail_assigned":0.70,"loss_rate":0.18,"spof":5,"enabler":5,"market":5,"pipeline_months":18,"accession_fill":0.40},
    {"afsc":"14NX","title":"Intel Officer","category":"Officer","location":"Langley AFB","state":"VA","rank_group":"O-3/O-4","rank":"O-4","majcom":"AFRC/4AF",
     "pec_codes":["35166F:ISR Operations"],"pec_primary":"35166F",
     "order_count_3yr":50,"avg_order_days":110,"garrison_util":0.30,"fydp_cagr":0.04,"sole_source":3,
     "assigned_auth":0.78,"avail_assigned":0.75,"loss_rate":0.12,"spof":4,"enabler":4,"market":4,"pipeline_months":12,"accession_fill":0.62},
    {"afsc":"11FX","title":"Fighter Pilot","category":"Officer","location":"Hill AFB","state":"UT","rank_group":"O-3/O-4","rank":"O-3","majcom":"AFRC/10AF",
     "pec_codes":["27130F:Fighter Ops"],"pec_primary":"27130F",
     "order_count_3yr":35,"avg_order_days":180,"garrison_util":0.20,"fydp_cagr":0.01,"sole_source":3,
     "assigned_auth":0.70,"avail_assigned":0.80,"loss_rate":0.20,"spof":5,"enabler":4,"market":5,"pipeline_months":36,"accession_fill":0.38},
    {"afsc":"11MX","title":"Mobility Pilot","category":"Officer","location":"JB McGuire-Dix","state":"NJ","rank_group":"O-3/O-4","rank":"O-3","majcom":"AFRC/22AF",
     "pec_codes":["41130F:Strat Airlift","27163F:Tactical Airlift"],"pec_primary":"41130F",
     "order_count_3yr":38,"avg_order_days":150,"garrison_util":0.22,"fydp_cagr":-0.01,"sole_source":3,
     "assigned_auth":0.75,"avail_assigned":0.78,"loss_rate":0.14,"spof":5,"enabler":4,"market":4,"pipeline_months":30,"accession_fill":0.55},
    {"afsc":"46NX","title":"Flight Nurse","category":"Officer","location":"Wright-Patterson AFB","state":"OH","rank_group":"O-3/O-4","rank":"O-3","majcom":"AFRC/22AF",
     "pec_codes":["84700F:Aeromedical Ops"],"pec_primary":"84700F",
     "order_count_3yr":30,"avg_order_days":100,"garrison_util":0.18,"fydp_cagr":0.01,"sole_source":5,
     "assigned_auth":0.62,"avail_assigned":0.65,"loss_rate":0.16,"spof":5,"enabler":4,"market":5,"pipeline_months":24,"accession_fill":0.42},
]

df = pd.DataFrame(records)
# Flatten PEC list for filtering
df["pec_list"] = df["pec_codes"].apply(lambda x: [p.split(":")[0] for p in x])
df["pec_labels"] = df["pec_codes"].apply(lambda x: x)
all_pecs = sorted(set(p for row in df["pec_codes"] for p in row))

# ──────────────────────────────────────────────
# GENERATE SYNTHETIC HISTORICAL DATA (for ML)
# 8 quarterly snapshots trailing backward
# ──────────────────────────────────────────────
np.random.seed(42)
history_records = []
for _, row in df.iterrows():
    for q in range(8, 0, -1):
        noise = lambda base, drift, std: max(0.01, base + drift*q + np.random.normal(0, std))
        history_records.append({
            "afsc": row["afsc"], "quarter": f"Q-{q}",
            "assigned_auth": noise(row["assigned_auth"], 0.012, 0.015),
            "avail_assigned": noise(row["avail_assigned"], 0.008, 0.012),
            "loss_rate": max(0.01, row["loss_rate"] - 0.005*q + np.random.normal(0, 0.008)),
            "order_count_3yr": max(1, int(row["order_count_3yr"] - 3*q + np.random.normal(0, 2))),
            "accession_fill": noise(row["accession_fill"], 0.01, 0.02),
        })
df_hist = pd.DataFrame(history_records)
df_hist["q_num"] = df_hist["quarter"].str.extract(r"(\d+)").astype(int)

# ──────────────────────────────────────────────
# ML: SIMPLE TREND FORECASTING
# ──────────────────────────────────────────────
def forecast_afsc(afsc_code, metric, periods_ahead=4, confidence=0.95):
    """Linear regression with confidence intervals and R²."""
    sub = df_hist[df_hist["afsc"] == afsc_code].sort_values("q_num", ascending=False)
    if len(sub) < 3:
        return {"slope":None,"pred":None,"r2":None,"ci_low":None,"ci_high":None,"rmse":None}
    x = np.arange(len(sub)).reshape(-1, 1)
    y = sub[metric].values
    from sklearn.linear_model import LinearRegression
    model = LinearRegression().fit(x, y)
    y_hat = model.predict(x)
    n = len(y)
    residuals = y - y_hat
    rmse = np.sqrt(np.mean(residuals**2))
    r2 = model.score(x, y)
    # Standard error of prediction
    se = np.sqrt(np.sum(residuals**2) / (n - 2)) if n > 2 else rmse
    # t-value for confidence interval
    from scipy import stats as sp_stats
    t_val = sp_stats.t.ppf((1 + confidence) / 2, df=max(n - 2, 1))
    future_x = np.arange(len(sub), len(sub) + periods_ahead).reshape(-1, 1)
    preds = model.predict(future_x)
    x_mean = np.mean(x)
    x_ss = np.sum((x - x_mean)**2)
    # Prediction interval for each future point
    margins = []
    for fx in future_x.flatten():
        margin = t_val * se * np.sqrt(1 + 1/n + (fx - x_mean)**2 / x_ss)
        margins.append(margin)
    ci_low = preds - np.array(margins)
    ci_high = preds + np.array(margins)
    return {"slope":model.coef_[0], "pred":preds, "r2":r2,
            "ci_low":ci_low, "ci_high":ci_high, "rmse":rmse}

def build_forecast_table():
    """Build prediction summary with confidence intervals and accuracy."""
    results = []
    for _, row in df.iterrows():
        afsc = row["afsc"]
        m = forecast_afsc(afsc, "assigned_auth")
        l = forecast_afsc(afsc, "loss_rate")
        a = forecast_afsc(afsc, "accession_fill")
        risk_score = 0
        if m["slope"] is not None and m["slope"] < -0.005: risk_score += 2
        elif m["slope"] is not None and m["slope"] < 0: risk_score += 1
        if l["slope"] is not None and l["slope"] > 0.005: risk_score += 2
        elif l["slope"] is not None and l["slope"] > 0: risk_score += 1
        if a["slope"] is not None and a["slope"] < -0.005: risk_score += 2
        elif a["slope"] is not None and a["slope"] < 0: risk_score += 1
        # Average R² across metrics as confidence measure
        r2_vals = [v for v in [m["r2"], l["r2"], a["r2"]] if v is not None]
        avg_r2 = round(np.mean(r2_vals), 3) if r2_vals else 0
        results.append({
            "AFSC": afsc, "Title": row["title"], "Category": row["category"], "Grade": row["rank"],
            #"Manning Now": round(row["assigned_auth"], 3),
            "Manning +12mo": round(m["pred"][-1], 3) if m["pred"] is not None else None,
            #"Manning CI Low": round(m["ci_low"][-1], 3) if m["ci_low"] is not None else None,
            #"Manning CI High": round(m["ci_high"][-1], 3) if m["ci_high"] is not None else None,
            "Manning R²": round(m["r2"], 3) if m["r2"] is not None else None,
            #"Loss Now": round(row["loss_rate"], 3),
            "Loss +12mo": round(l["pred"][-1], 3) if l["pred"] is not None else None,
            #"Loss CI Low": round(l["ci_low"][-1], 3) if l["ci_low"] is not None else None,
            #"Loss CI High": round(l["ci_high"][-1], 3) if l["ci_high"] is not None else None,
            "Loss R²": round(l["r2"], 3) if l["r2"] is not None else None,
            #"Acc Fill Now": round(row["accession_fill"], 3),
            "Acc +12mo": round(a["pred"][-1], 3) if a["pred"] is not None else None,
            "Acc R²": round(a["r2"], 3) if a["r2"] is not None else None,
            "Avg R²": avg_r2,
            "RMSE": round(np.mean([v for v in [m["rmse"],l["rmse"],a["rmse"]] if v]), 4) if m["rmse"] else 0,
            "Risk Score": risk_score,
            "Risk Level": "HIGH RISK" if risk_score >= 4 else "WATCH" if risk_score >= 2 else "STABLE",
        })
    return pd.DataFrame(results).sort_values("Risk Score", ascending=False)


# ──────────────────────────────────────────────
# DEFAULT THRESHOLDS
# ──────────────────────────────────────────────
DEFAULT_THRESHOLDS = {
    "m1_1_count":    {"label":"1.1 Tasking Order Count (3yr)","unit":"orders","breaks":[5,15,30,50],"inverted":False},
    "m1_1_days":     {"label":"1.1 Avg Order Length","unit":"days","breaks":[30,60,120,180],"inverted":False},
    "m1_2_garrison": {"label":"1.2 Garrison Util Rate","unit":"ratio","breaks":[0.10,0.20,0.30,0.40],"inverted":False},
    "m1_4_pec":      {"label":"1.4 PEC/FYDP CAGR","unit":"rate","breaks":[-0.02,0.00,0.02,0.05],"inverted":False},
    "m2_1_manning":  {"label":"2.1 Assigned/Authorized","unit":"ratio","breaks":[0.95,0.85,0.75,0.60],"inverted":True},
    "m2_2_avail":    {"label":"2.2 Available/Assigned","unit":"ratio","breaks":[0.90,0.80,0.70,0.55],"inverted":True},
    "m2_3_loss":     {"label":"2.3 Annual Loss Rate","unit":"rate","breaks":[0.05,0.08,0.12,0.18],"inverted":False},
    "m4_2_pipeline": {"label":"4.2 Pipeline Length","unit":"months","breaks":[3,6,12,18],"inverted":False},
    "m4_3_accession":{"label":"4.3 Accession Fill Rate","unit":"ratio","breaks":[0.95,0.80,0.65,0.50],"inverted":True},
}

# ──────────────────────────────────────────────
# SCORING ENGINE
# ──────────────────────────────────────────────
def score_metric(value, breaks, inverted):
    if value is None: return 3
    if inverted:
        if value <= breaks[3]: return 5
        if value <= breaks[2]: return 4
        if value <= breaks[1]: return 3
        if value <= breaks[0]: return 2
        return 1
    else:
        if value >= breaks[3]: return 5
        if value >= breaks[2]: return 4
        if value >= breaks[1]: return 3
        if value >= breaks[0]: return 2
        return 1

def compute_scores(dataframe, thresholds, w1, w2, w3, w4):
    d = dataframe.copy()
    t = thresholds
    d["s1_1"] = d.apply(lambda r: max(score_metric(r["order_count_3yr"],t["m1_1_count"]["breaks"],False),
        score_metric(r["avg_order_days"],t["m1_1_days"]["breaks"],False)), axis=1)
    d["s1_2"] = d["garrison_util"].apply(lambda v: score_metric(v,t["m1_2_garrison"]["breaks"],False))
    d["s1_3"] = d["sole_source"]
    d["s1_4"] = d["fydp_cagr"].apply(lambda v: score_metric(v,t["m1_4_pec"]["breaks"],False))
    d["lane1"] = d[["s1_1","s1_2","s1_3","s1_4"]].mean(axis=1)
    d["s2_1"] = d["assigned_auth"].apply(lambda v: score_metric(v,t["m2_1_manning"]["breaks"],True))
    d["s2_2"] = d["avail_assigned"].apply(lambda v: score_metric(v,t["m2_2_avail"]["breaks"],True))
    d["s2_3"] = d["loss_rate"].apply(lambda v: score_metric(v,t["m2_3_loss"]["breaks"],False))
    d["lane2"] = d[["s2_1","s2_2","s2_3"]].mean(axis=1)
    d["s3_1"] = d["spof"]; d["s3_2"] = d["enabler"]
    d["lane3"] = d[["s3_1","s3_2"]].mean(axis=1)
    d["s4_1"] = d["market"]
    d["s4_2"] = d["pipeline_months"].apply(lambda v: score_metric(v,t["m4_2_pipeline"]["breaks"],False))
    d["s4_3"] = d["accession_fill"].apply(lambda v: score_metric(v,t["m4_3_accession"]["breaks"],True))
    d["lane4"] = d[["s4_1","s4_2","s4_3"]].mean(axis=1)
    d["composite"] = d["lane1"]*w1 + d["lane2"]*w2 + d["lane3"]*w3 + d["lane4"]*w4
    d["tier"] = d["composite"].apply(lambda x: "TIER 1 – CRITICAL" if x>=4 else "TIER 2 – HIGH" if x>=3.25 else "TIER 3 – MODERATE" if x>=2.5 else "TIER 4 – LOW")
    d["rank_num"] = d["composite"].rank(ascending=False, method="min").astype(int)
    return d.sort_values("composite", ascending=False).reset_index(drop=True)

# ──────────────────────────────────────────────
# COLOURS
# ──────────────────────────────────────────────
NAVY,DKBLUE,PANEL = "#0B1929","#0F2640","#14304F"
ACCENT,ACCENT2,LABEL = "#4A90D9","#7AB3EF","#A8C4E0"
WARN,OK = "#D4580A","#4A90D9"
T1,T2,T3,T4 = "#D4580A","#E8961C","#7AB3EF","#2166AC"
SLATE,WHITE,GRID = "#94A3B8","#E2E8F0","#1C3554"
TIER_COLORS = {"TIER 1 – CRITICAL":T1,"TIER 2 – HIGH":T2,"TIER 3 – MODERATE":T3,"TIER 4 – LOW":T4}

# ──────────────────────────────────────────────
# APP
# ──────────────────────────────────────────────
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)
with open(os.path.join(ASSETS_DIR, "override.css"), "w") as f:
    f.write(f":root {{ --Dash-Fill-Interactive-Strong: {ACCENT} !important; }}\n")

app = dash.Dash(__name__, title="AFRC Critical Skills v4", suppress_callback_exceptions=True)

# ──────────────────────────────────────────────
# THRESHOLD CONFIG TAB BUILDER
# ──────────────────────────────────────────────
def build_threshold_row(key, cfg):
    breaks = cfg["breaks"]; inv = cfg["inverted"]
    labels = ["Score ≥ 2 (≤)","Score ≥ 3 (≤)","Score ≥ 4 (≤)","Score ≥ 5 (≤)"] if inv else ["Score ≥ 2","Score ≥ 3","Score ≥ 4","Score ≥ 5"]
    cells = [
        html.Td(cfg["label"], style={"fontWeight":"600","color":WHITE,"padding":"10px 14px","borderBottom":f"1px solid {GRID}","fontSize":"13px","width":"260px"}),
        html.Td("▼ Inv" if inv else "▲ Norm", style={"color":T2 if inv else ACCENT2,"fontSize":"11px","textAlign":"center","padding":"10px 8px","borderBottom":f"1px solid {GRID}","width":"70px"}),
    ]
    step = 0.01 if cfg["unit"] in ("ratio","rate") else 1
    for i in range(4):
        cells.append(html.Td([
            html.Div(labels[i], style={"fontSize":"9px","color":SLATE,"marginBottom":"4px"}),
            dcc.Input(id={"type":"threshold","key":key,"idx":i}, type="number", value=breaks[i], step=step,
                style={"width":"80px","backgroundColor":PANEL,"color":WHITE,"border":f"1px solid {GRID}","borderRadius":"4px","padding":"6px 8px","fontSize":"13px","textAlign":"center"}),
        ], style={"padding":"8px 6px","borderBottom":f"1px solid {GRID}","textAlign":"center"}))
    return html.Tr(cells)

def build_threshold_tab():
    th = html.Tr([html.Th(c, style={"padding":"12px 8px","textAlign":"left" if i==0 else "center"})
                  for i,c in enumerate(["Metric","Dir","Break 1","Break 2","Break 3","Break 4"])],
                 style={"backgroundColor":DKBLUE,"color":LABEL,"fontSize":"11px","fontWeight":"700"})
    rows = [build_threshold_row(k,v) for k,v in DEFAULT_THRESHOLDS.items()]
    lane_labels = [("LANE 1: DEMAND SIGNAL",0,4),("LANE 2: SUPPLY HEALTH",4,7),("LANE 4: MARKET DIFFICULTY",7,9)]
    content = []
    for lbl, s, e in lane_labels:
        content.append(html.Div(lbl, style={"fontSize":"11px","fontWeight":"700","color":LABEL,"letterSpacing":"2px","margin":"16px 0 8px"}))
        content.append(html.Table([th]+rows[s:e], style={"width":"100%","borderCollapse":"collapse","marginBottom":"16px"}))
    content.append(html.Div("Lane 3 (Mission Impact) uses SME scores — no threshold config.", style={"fontSize":"11px","color":SLATE,"fontStyle":"italic","marginTop":"10px"}))
    content.append(html.Button("Reset to Defaults", id="reset-thresholds", n_clicks=0,
        style={"marginTop":"16px","padding":"10px 20px","backgroundColor":PANEL,"color":WHITE,"border":f"1px solid {GRID}","borderRadius":"4px","cursor":"pointer","fontSize":"12px"}))
    return html.Div(content, style={"padding":"24px 28px","maxWidth":"900px"})

# ──────────────────────────────────────────────
# PREDICTIONS TAB BUILDER
# ──────────────────────────────────────────────
def build_predictions_tab():
    fdf = build_forecast_table()
    return html.Div([
        html.Div([
            html.Div("ML TREND FORECASTING", style={"fontSize":"14px","fontWeight":"700","color":WHITE,"letterSpacing":"1px","marginBottom":"8px"}),
            html.Div("Linear regression on 8 trailing quarters projects manning, loss rate, and accession fill 12 months forward. "
                      "Each prediction includes 95% confidence intervals (CI Low/High) and R² accuracy scores. "
                      "R² near 1.0 = strong trend fit; near 0 = noisy data, treat prediction with caution. "
                      "Risk Score (0–6) combines negative trends across all three metrics.",
                      style={"fontSize":"12px","color":SLATE,"lineHeight":"1.5","marginBottom":"20px"}),
        ]),
        html.Div([dcc.Graph(id="forecast-chart", config={"displayModeBar":False})]),
        html.Div([
            html.Div("FORECAST RISK TABLE", style={"fontSize":"12px","fontWeight":"700","color":LABEL,"letterSpacing":"2px","margin":"20px 0 12px"}),
            dash_table.DataTable(
                data=fdf.to_dict("records"),
                columns=[{"name":c,"id":c} for c in fdf.columns],
                sort_action="native", filter_action="native", page_size=20,
                style_header={"backgroundColor":DKBLUE,"color":LABEL,"fontWeight":"700","fontSize":"11px","border":f"1px solid {GRID}","textAlign":"center"},
                style_data={"backgroundColor":PANEL,"color":WHITE,"fontSize":"12px","border":f"1px solid {GRID}"},
                style_data_conditional=[
                    {"if":{"filter_query":'{Risk Level} = "HIGH RISK"'},"backgroundColor":"rgba(212,88,10,0.15)","color":"#F0A070","fontWeight":"600"},
                    {"if":{"filter_query":'{Risk Level} = "WATCH"'},"backgroundColor":"rgba(232,150,28,0.12)","color":"#EEB050"},
                ],
                style_cell={"textAlign":"center","padding":"8px","minWidth":"80px"},
                style_cell_conditional=[{"if":{"column_id":"Title"},"textAlign":"left","minWidth":"160px"}],
                style_filter={"backgroundColor":NAVY,"color":WHITE,"fontSize":"11px"},
            ),
        ]),
    ], style={"padding":"24px 28px"})

# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
def make_slider(id_, label, default, tooltip):
    return html.Div([
        html.Div([
            html.Label(label, style={"fontSize":"12px","fontWeight":"700","color":WHITE,"letterSpacing":"0.5px"}),
            html.Span(f"{default}%", id=f"{id_}-val", style={"fontSize":"13px","fontWeight":"800","color":ACCENT2,"float":"right"}),
        ], style={"display":"flex","justifyContent":"space-between","marginBottom":"4px"}),
        html.Div(tooltip, style={"fontSize":"10px","color":SLATE,"marginBottom":"6px","lineHeight":"1.3"}),
        dcc.Slider(id=id_, min=0, max=60, step=5, value=default,
                   marks={i:{"label":f"{i}","style":{"color":SLATE,"fontSize":"9px"}} for i in range(0,65,10)},
                   tooltip={"placement":"bottom"}),
    ], style={"marginBottom":"18px"})

sidebar = html.Div([
    html.Div([
        html.Div("AFRC", style={"fontSize":"11px","fontWeight":"800","color":ACCENT,"letterSpacing":"3px"}),
        html.Div("CRITICAL SKILLS", style={"fontSize":"16px","fontWeight":"800","color":WHITE,"letterSpacing":"1px","marginTop":"2px"}),
        html.Div("Scoring Engine v4", style={"fontSize":"12px","color":SLATE,"marginTop":"2px"}),
    ], style={"padding":"20px 20px 15px","borderBottom":f"1px solid {GRID}"}),
    html.Div([
        html.Div("LANE WEIGHTS", style={"fontSize":"11px","fontWeight":"700","color":LABEL,"letterSpacing":"2px","marginBottom":"12px","marginTop":"12px"}),
        html.Div(id="weight-warning", style={"marginBottom":"8px"}),
        make_slider("w-demand","1 · DEMAND SIGNAL",30,"AROWS-R taskings, garrison util, sole-source, PEC growth"),
        make_slider("w-supply","2 · SUPPLY HEALTH",30,"Manning, availability (no DLC), loss rate"),
        make_slider("w-mission","3 · MISSION IMPACT",25,"Single point of failure, enabler/force multiplier"),
        make_slider("w-market","4 · MARKET DIFFICULTY",15,"Civilian competition, pipeline, accession fill"),
    ], style={"padding":"5px 20px 8px"}),
    html.Div([
        html.Div("VIEW OPTIONS", style={"fontSize":"11px","fontWeight":"700","color":LABEL,"letterSpacing":"2px","marginBottom":"10px"}),
        html.Label("Category", style={"fontSize":"11px","color":SLATE,"marginBottom":"4px","display":"block"}),
        dcc.RadioItems(id="filt-category", options=[
            {"label":" All","value":"All"},{"label":" Enlisted","value":"Enlisted"},{"label":" Officer","value":"Officer"},
        ], value="All", inline=True, style={"marginBottom":"12px","fontSize":"12px","color":WHITE},
           inputStyle={"marginRight":"4px"}, labelStyle={"marginRight":"14px"}),
        html.Label("Group By", style={"fontSize":"11px","color":SLATE,"marginBottom":"4px","display":"block"}),
        dcc.RadioItems(id="view-groupby", options=[
            {"label":" Location","value":"location"},{"label":" PEC Code","value":"pec"},
        ], value="location", inline=True, style={"marginBottom":"12px","fontSize":"12px","color":WHITE},
           inputStyle={"marginRight":"4px"}, labelStyle={"marginRight":"14px"}),
        html.Label("Top N Ranking", style={"fontSize":"11px","color":SLATE,"marginBottom":"4px","display":"block"}),
        dcc.Input(id="top-n", type="number", value=15, min=3, max=100, step=1,
            style={"width":"70px","backgroundColor":PANEL,"color":WHITE,"border":f"1px solid {GRID}",
                   "borderRadius":"4px","padding":"6px 8px","fontSize":"13px","textAlign":"center","marginBottom":"12px"}),
    ], style={"padding":"0 20px 10px","borderTop":f"1px solid {GRID}","paddingTop":"12px"}),
    html.Div([
        html.Div("FILTERS", style={"fontSize":"11px","fontWeight":"700","color":LABEL,"letterSpacing":"2px","marginBottom":"10px"}),
        html.Label("Location / PEC", id="dynamic-filter-label", style={"fontSize":"11px","color":SLATE,"marginBottom":"4px","display":"block"}),
        dcc.Dropdown(id="filt-dynamic", multi=True, placeholder="All locations",
            options=[{"label":l,"value":l} for l in sorted(df["location"].unique())],
            style={"marginBottom":"10px","fontSize":"12px"}),
        html.Label("Rank", style={"fontSize":"11px","color":SLATE,"marginBottom":"4px","display":"block"}),
        dcc.Dropdown(id="filt-rank", multi=True, placeholder="All ranks",
            options=[{"label":r,"value":r} for r in sorted(df["rank"].unique())],
            style={"marginBottom":"10px","fontSize":"12px"}),
        html.Label("MAJCOM / NAF", style={"fontSize":"11px","color":SLATE,"marginBottom":"4px","display":"block"}),
        dcc.Dropdown(id="filt-majcom", multi=True, placeholder="All MAJCOMs", style={"marginBottom":"10px","fontSize":"12px"}),
        html.Label("Tier", style={"fontSize":"11px","color":SLATE,"marginBottom":"4px","display":"block"}),
        dcc.Dropdown(id="filt-tier", multi=True, placeholder="All tiers",
            options=[{"label":t,"value":t} for t in TIER_COLORS.keys()], style={"marginBottom":"10px","fontSize":"12px"}),
    ], style={"padding":"0 20px 20px","borderTop":f"1px solid {GRID}","paddingTop":"12px"}),
], style={"width":"310px","minWidth":"310px","height":"100vh","overflowY":"auto","backgroundColor":DKBLUE,
          "borderRight":f"1px solid {GRID}","position":"fixed","left":0,"top":0,"zIndex":10})

# ──────────────────────────────────────────────
# DASHBOARD TAB
# ──────────────────────────────────────────────
dashboard_tab = html.Div([
    html.Div(id="kpi-row", style={"display":"flex","gap":"16px","marginBottom":"20px","flexWrap":"wrap"}),
    html.Div([
        html.Div([dcc.Graph(id="bar-chart", config={"displayModeBar":False})], style={"flex":"1.3","minWidth":"400px"}),
        html.Div([dcc.Graph(id="radar-chart", config={"displayModeBar":False})], style={"flex":"1","minWidth":"350px"}),
    ], style={"display":"flex","gap":"16px","marginBottom":"20px","flexWrap":"wrap"}),
    html.Div([
        html.Div([dcc.Graph(id="scatter-chart", config={"displayModeBar":False})], style={"flex":"1","minWidth":"400px"}),
        html.Div([dcc.Graph(id="tier-pie", config={"displayModeBar":False})], style={"flex":"0.7","minWidth":"300px"}),
    ], style={"display":"flex","gap":"16px","marginBottom":"20px","flexWrap":"wrap"}),
    html.Div([html.Div("RANKED AFSC TABLE", style={"fontSize":"12px","fontWeight":"700","color":LABEL,"letterSpacing":"2px","marginBottom":"12px"}),
              html.Div(id="ranked-table")]),
])

# ──────────────────────────────────────────────
# MAIN LAYOUT — all tabs in DOM, toggle visibility
# ──────────────────────────────────────────────
tab_style = {"backgroundColor":NAVY,"color":SLATE,"border":f"1px solid {GRID}","padding":"10px 20px"}
sel_style = {"backgroundColor":PANEL,"color":WHITE,"borderBottom":f"2px solid {ACCENT}","padding":"10px 20px","fontWeight":"700"}

app.layout = html.Div([
    dcc.Store(id="threshold-store", data=json.dumps({k:v["breaks"] for k,v in DEFAULT_THRESHOLDS.items()})),
    sidebar,
    html.Div([
        dcc.Tabs(id="main-tabs", value="tab-dashboard", children=[
            dcc.Tab(label="Dashboard", value="tab-dashboard", style=tab_style, selected_style=sel_style),
            dcc.Tab(label="Thresholds", value="tab-thresholds", style=tab_style, selected_style=sel_style),
            dcc.Tab(label="Predictions", value="tab-predictions", style=tab_style, selected_style=sel_style),
        ], style={"marginBottom":"20px"}),
        html.Div(dashboard_tab, id="panel-dashboard"),
        html.Div(build_threshold_tab(), id="panel-thresholds", style={"display":"none"}),
        html.Div(build_predictions_tab(), id="panel-predictions", style={"display":"none"}),
    ], style={"marginLeft":"310px","padding":"24px 28px","backgroundColor":NAVY,"minHeight":"100vh"}),
], style={"fontFamily":"'Segoe UI', system-ui, sans-serif","backgroundColor":NAVY})

# ──────────────────────────────────────────────
# CALLBACKS
# ──────────────────────────────────────────────

# Tab visibility
@callback(
    Output("panel-dashboard","style"), Output("panel-thresholds","style"), Output("panel-predictions","style"),
    Input("main-tabs","value"))
def toggle_tabs(tab):
    show, hide = {"display":"block"}, {"display":"none"}
    return (show if tab=="tab-dashboard" else hide,
            show if tab=="tab-thresholds" else hide,
            show if tab=="tab-predictions" else hide)

# Dynamic filter: swap options when groupby changes
@callback(
    Output("filt-dynamic","options"), Output("filt-dynamic","placeholder"),
    Output("filt-dynamic","value"), Output("dynamic-filter-label","children"),
    Input("view-groupby","value"))
def update_dynamic_filter(groupby):
    if groupby == "pec":
        opts = [{"label":p,"value":p.split(":")[0]} for p in all_pecs]
        return opts, "All PECs", None, "PEC Code"
    opts = [{"label":l,"value":l} for l in sorted(df["location"].unique())]
    return opts, "All locations", None, "Location"

# Populate MAJCOM dropdown
@callback(Output("filt-majcom","options"), Input("w-demand","value"))
def pop_majcom(_):
    return [{"label":m,"value":m} for m in sorted(df["majcom"].unique())]

# Threshold store
@callback(Output("threshold-store","data"),
    Input({"type":"threshold","key":ALL,"idx":ALL},"value"),
    Input("reset-thresholds","n_clicks"), prevent_initial_call=True)
def update_thresholds(values, reset):
    if ctx.triggered_id == "reset-thresholds":
        return json.dumps({k:v["breaks"] for k,v in DEFAULT_THRESHOLDS.items()})
    result = {k:list(v["breaks"]) for k,v in DEFAULT_THRESHOLDS.items()}
    for inp in ctx.inputs_list[0]:
        k, i, v = inp["id"]["key"], inp["id"]["idx"], inp["value"]
        if v is not None: result[k][i] = v
    return json.dumps(result)

# Forecast chart
@callback(Output("forecast-chart","figure"),
    Input("main-tabs","value"), Input("filt-category","value"))
def update_forecast(tab, cat):
    fdf = build_forecast_table()
    if cat != "All": fdf = fdf[fdf["Category"]==cat]
    fdf = fdf.head(15)
    cl = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
              font=dict(family="Segoe UI, system-ui, sans-serif", color=SLATE, size=11),
              margin=dict(l=50,r=20,t=50,b=50))
    colors = {"HIGH RISK":T1, "WATCH":T2, "STABLE":T4}
    fig = go.Figure(go.Bar(
        x=fdf["Risk Score"], y=fdf["AFSC"]+" — "+fdf["Title"], orientation="h",
        marker_color=[colors.get(r,SLATE) for r in fdf["Risk Level"]],
        text=fdf["Risk Level"], textposition="outside", textfont=dict(color=WHITE,size=10),
    ))
    fig.update_layout(**cl, title=dict(text="12-MONTH DEGRADATION RISK (Top 15)", font=dict(size=13, color=LABEL)),
        yaxis=dict(autorange="reversed", gridcolor=GRID), xaxis=dict(range=[0,7], gridcolor=GRID, dtick=1, title="Risk Score"),
        height=max(350, len(fdf)*28+80))
    return fig

# Main dashboard
@callback(
    Output("w-demand-val","children"), Output("w-supply-val","children"),
    Output("w-mission-val","children"), Output("w-market-val","children"),
    Output("weight-warning","children"), Output("kpi-row","children"),
    Output("bar-chart","figure"), Output("radar-chart","figure"),
    Output("scatter-chart","figure"), Output("tier-pie","figure"),
    Output("ranked-table","children"),
    Input("w-demand","value"), Input("w-supply","value"),
    Input("w-mission","value"), Input("w-market","value"),
    Input("filt-category","value"), Input("view-groupby","value"),
    Input("top-n","value"),
    Input("filt-dynamic","value"), Input("filt-rank","value"),
    Input("filt-majcom","value"),
    Input("filt-tier","value"), Input("threshold-store","data"))
def update_dashboard(w1,w2,w3,w4, cat, groupby, top_n, filt_dyn, filt_rank, filt_maj, filt_tier, threshold_json):
    top_n = top_n or 15
    total = w1+w2+w3+w4
    v1,v2,v3,v4 = f"{w1}%",f"{w2}%",f"{w3}%",f"{w4}%"
    warning = html.Div(f"⚠ Weights total {total}%", style={"color":WARN,"fontSize":"11px","fontWeight":"700","padding":"6px 10px",
        "backgroundColor":"rgba(212,88,10,0.15)","borderRadius":"4px","border":f"1px solid {WARN}"}) if total!=100 else \
        html.Div("✓ Weights valid", style={"color":OK,"fontSize":"11px","padding":"6px 10px",
        "backgroundColor":"rgba(74,144,217,0.12)","borderRadius":"4px","border":f"1px solid {OK}"})

    stored = json.loads(threshold_json) if threshold_json else {}
    thresholds = {}
    for k,v in DEFAULT_THRESHOLDS.items():
        thresholds[k] = dict(v)
        if k in stored: thresholds[k]["breaks"] = stored[k]

    scored = compute_scores(df, thresholds, w1/100, w2/100, w3/100, w4/100)

    f = scored.copy()
    if cat != "All": f = f[f["category"]==cat]
    if filt_dyn:
        if groupby == "pec":
            f = f[f["pec_list"].apply(lambda pecs: any(p in filt_dyn for p in pecs))]
        else:
            f = f[f["location"].isin(filt_dyn)]
    if filt_maj: f = f[f["majcom"].isin(filt_maj)]
    if filt_rank: f = f[f["rank"].isin(filt_rank)]
    if filt_tier: f = f[f["tier"].isin(filt_tier)]
    f = f.sort_values("composite", ascending=False).reset_index(drop=True)

    n = len(f)
    n_t1 = len(f[f["tier"]=="TIER 1 – CRITICAL"])
    n_t2 = len(f[f["tier"]=="TIER 2 – HIGH"])
    avg_c = f["composite"].mean() if n>0 else 0
    top = f.iloc[0]["afsc"] if n>0 else "—"

    def kpi(lbl, val, acc=WHITE):
        return html.Div([
            html.Div(lbl, style={"fontSize":"10px","color":SLATE,"letterSpacing":"1px","fontWeight":"600","marginBottom":"6px"}),
            html.Div(str(val), style={"fontSize":"26px","fontWeight":"800","color":acc,"lineHeight":"1"}),
        ], style={"flex":"1","minWidth":"130px","padding":"16px 18px","backgroundColor":PANEL,"borderRadius":"8px","border":f"1px solid {GRID}"})

    kpis = [kpi("SHOWING",n), kpi("TIER 1",n_t1,T1), kpi("TIER 2",n_t2,T2), kpi("AVG SCORE",f"{avg_c:.2f}",ACCENT2), kpi("#1 AFSC",top,LABEL)]

    cl = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
              font=dict(family="Segoe UI, system-ui, sans-serif", color=SLATE, size=11), margin=dict(l=50,r=20,t=50,b=50))

    # BAR
    if n>0:
        bd = f.head(top_n)
        grp_col = "pec_primary" if groupby=="pec" else "location"
        hover_extra = bd[grp_col] if grp_col in bd.columns else ""
        bar_fig = go.Figure(go.Bar(x=bd["composite"], y=bd["afsc"]+" — "+bd["title"], orientation="h",
            marker_color=[TIER_COLORS.get(t,SLATE) for t in bd["tier"]],
            text=bd["composite"].round(2), textposition="outside", textfont=dict(color=WHITE,size=10),
            customdata=bd[grp_col] if grp_col in bd.columns else None,
            hovertemplate="<b>%{y}</b><br>Score: %{x:.2f}<br>"+grp_col.title()+": %{customdata}<extra></extra>"))
        bar_fig.update_layout(**cl, title=dict(text=f"COMPOSITE SCORE RANKING (Top {top_n})", font=dict(size=13,color=LABEL)),
            yaxis=dict(autorange="reversed",gridcolor=GRID), xaxis=dict(range=[0,5.5],gridcolor=GRID,dtick=1),
            height=max(400,min(n,top_n)*28+80))
    else:
        bar_fig = go.Figure().update_layout(**cl,title="No data")

    # RADAR
    if n>0:
        radar_fig = go.Figure()
        cats_r = ["Demand","Supply","Mission","Market"]; rc = [ACCENT,T2,T1,T4,T3]
        for i,(_,row) in enumerate(f.head(5).iterrows()):
            c = rc[i%5]; rgb = ",".join(str(int(c.lstrip("#")[j:j+2],16)) for j in (0,2,4))
            radar_fig.add_trace(go.Scatterpolar(r=[row["lane1"],row["lane2"],row["lane3"],row["lane4"],row["lane1"]],
                theta=cats_r+[cats_r[0]], name=row["afsc"], line=dict(color=c,width=2), fill="toself", fillcolor=f"rgba({rgb},0.08)"))
        radar_fig.update_layout(**cl, title=dict(text="TOP 5 LANE COMPARISON",font=dict(size=13,color=LABEL)),
            polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[0,5],gridcolor=GRID,linecolor=GRID,tickfont=dict(size=9,color=SLATE)),
                angularaxis=dict(gridcolor=GRID,linecolor=GRID)),
            legend=dict(font=dict(size=10,color=WHITE),bgcolor="rgba(0,0,0,0)"), height=400)
    else:
        radar_fig = go.Figure().update_layout(**cl,title="No data")

    # SCATTER
    if n>0:
        scatter_fig = px.scatter(f, x="lane1", y="lane2", size="composite", color="tier",
            color_discrete_map=TIER_COLORS, hover_name="afsc",
            hover_data={"title":True,"composite":":.2f","tier":True}, size_max=22)
        scatter_fig.update_layout(**cl, title=dict(text="DEMAND vs SUPPLY",font=dict(size=13,color=LABEL)),
            xaxis=dict(title="Demand →",range=[0.5,5.5],gridcolor=GRID,dtick=1),
            yaxis=dict(title="Supply →",range=[0.5,5.5],gridcolor=GRID,dtick=1),
            legend=dict(font=dict(size=10,color=WHITE),bgcolor="rgba(0,0,0,0)",title=""), height=400)
        scatter_fig.add_hline(y=3,line_dash="dot",line_color=GRID)
        scatter_fig.add_vline(x=3,line_dash="dot",line_color=GRID)
    else:
        scatter_fig = go.Figure().update_layout(**cl,title="No data")

    # PIE
    if n>0:
        tc = f["tier"].value_counts().reset_index(); tc.columns = ["tier","count"]
        pie_fig = go.Figure(go.Pie(labels=tc["tier"],values=tc["count"],
            marker=dict(colors=[TIER_COLORS.get(t,SLATE) for t in tc["tier"]]),
            textinfo="label+value",textfont=dict(size=10,color=WHITE),hole=0.45))
        pie_fig.update_layout(**cl, title=dict(text="TIER DISTRIBUTION",font=dict(size=13,color=LABEL)), showlegend=False, height=400)
    else:
        pie_fig = go.Figure().update_layout(**cl,title="No data")

    # TABLE
    grp_col = "pec_primary" if groupby=="pec" else "location"
    grp_label = "PEC" if groupby=="pec" else "Location"
    cols_to_show = ["rank_num","afsc","title","category","rank",grp_col,"majcom","lane1","lane2","lane3","lane4","composite","tier"]
    tdf = f[cols_to_show].copy()
    tdf.columns = ["Rank","AFSC","Title","Cat","Grade",grp_label,"MAJCOM","Demand","Supply","Mission","Market","Composite","Tier"]
    for c in ["Demand","Supply","Mission","Market","Composite"]: tdf[c] = tdf[c].round(2)

    table = dash_table.DataTable(
        data=tdf.to_dict("records"), columns=[{"name":c,"id":c} for c in tdf.columns],
        sort_action="native", filter_action="native", page_size=25,
        style_header={"backgroundColor":DKBLUE,"color":LABEL,"fontWeight":"700","fontSize":"11px","border":f"1px solid {GRID}","textAlign":"center"},
        style_data={"backgroundColor":PANEL,"color":WHITE,"fontSize":"12px","border":f"1px solid {GRID}","whiteSpace":"normal"},
        style_data_conditional=[
            {"if":{"filter_query":'{Tier} = "TIER 1 – CRITICAL"'},"backgroundColor":"rgba(212,88,10,0.15)","color":"#F0A070","fontWeight":"600"},
            {"if":{"filter_query":'{Tier} = "TIER 2 – HIGH"'},"backgroundColor":"rgba(232,150,28,0.15)","color":"#EEB050"},
            {"if":{"filter_query":'{Tier} = "TIER 3 – MODERATE"'},"backgroundColor":"rgba(122,179,239,0.12)","color":"#A8CBF0"},
            {"if":{"filter_query":'{Tier} = "TIER 4 – LOW"'},"backgroundColor":"rgba(33,102,172,0.12)","color":"#6BA8D9"},
        ],
        style_cell={"textAlign":"center","padding":"8px 10px","minWidth":"80px"},
        style_cell_conditional=[{"if":{"column_id":"Title"},"textAlign":"left","minWidth":"180px"}],
        style_filter={"backgroundColor":NAVY,"color":WHITE,"fontSize":"11px"},
    )
    return v1,v2,v3,v4,warning,kpis,bar_fig,radar_fig,scatter_fig,pie_fig,table


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)
