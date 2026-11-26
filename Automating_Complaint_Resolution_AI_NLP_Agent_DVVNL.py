import os
import re
import json
import hashlib
import sqlite3
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

st.set_page_config(
    page_title="DVVNL UrjaMitra AI — Consumer Grievance & Complaint Resolution Portal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# ENTERPRISE UTILITY WEB PORTAL STYLING (HTML/CSS OVERLAY FOR REAL WEBSITE LOOK)
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* Global page background & typography */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    .stApp {
        background-color: #F4F6F9;
        color: #1E293B;
    }
    /* Hide default Streamlit hamburger/footer chrome for authentic web portal feel */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background: rgba(244, 246, 249, 0.85);
        backdrop-filter: blur(6px);
    }
    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 3rem !important;
        max-width: 1380px;
    }

    /* Official Utility Top Masthead Banner */
    .dvvnl-masthead {
        background: linear-gradient(135deg, #0B2545 0%, #13315C 60%, #1D4E89 100%);
        color: #FFFFFF;
        padding: 18px 26px;
        border-radius: 12px;
        box-shadow: 0 6px 20px rgba(11, 37, 69, 0.16);
        border-bottom: 4px solid #F59E0B;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
    }
    .dvvnl-brand-left {
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .dvvnl-emblem {
        width: 52px;
        height: 52px;
        border-radius: 12px;
        background: linear-gradient(135deg, #F59E0B, #D97706);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 26px;
        font-weight: 800;
        color: #0B2545;
        box-shadow: 0 3px 10px rgba(245, 158, 11, 0.35);
    }
    .dvvnl-org-title {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #FCD34D;
        margin-bottom: 2px;
    }
    .dvvnl-portal-title {
        font-size: 21px;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.2;
    }
    .dvvnl-portal-sub {
        font-size: 12.5px;
        color: #CBD5E1;
        margin-top: 3px;
    }
    .dvvnl-status-pills {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        gap: 6px;
    }
    .dvvnl-pill-live {
        background: rgba(16, 185, 129, 0.18);
        border: 1px solid #34D399;
        color: #A7F3D0;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }
    .dvvnl-pill-helpline {
        background: rgba(255, 255, 255, 0.12);
        color: #F8FAFC;
        padding: 4px 12px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 600;
    }

    /* Role Context Sub-Navigation Bar */
    .role-subnav {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 6px solid #0F766E;
        border-radius: 10px;
        padding: 12px 18px;
        margin-bottom: 16px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }

    /* Metric KPI Cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #1D4E89;
        border-radius: 10px;
        padding: 14px 16px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 13px !important;
    }
    div[data-testid="stMetricValue"] {
        color: #0F172A !important;
        font-weight: 800 !important;
    }

    /* Modern Navigation Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #E2E8F0;
        padding: 6px;
        border-radius: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 42px;
        border-radius: 8px;
        padding: 0 18px;
        font-weight: 600;
        color: #334155;
        background-color: transparent;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #0B2545 !important;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #0F172A;
        color: #F8FAFC;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #F1F5F9 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #94A3B8 !important;
    }

    /* Primary Action Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1D4E89 0%, #0B2545 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.55rem 1.2rem;
        box-shadow: 0 3px 8px rgba(29, 78, 137, 0.25);
        transition: all 0.15s ease-in-out;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #2563EB 0%, #1E3A8A 100%);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
    }

    /* Dataframes & Inputs */
    div[data-testid="stDataFrame"] {
        background: #FFFFFF;
        border-radius: 10px;
        border: 1px solid #E2E8F0;
        padding: 4px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }

    /* Official Portal Footer */
    .dvvnl-footer {
        margin-top: 36px;
        padding: 16px 22px;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        font-size: 12.5px;
        color: #475569;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
role_view = "Executive Engineer (EE)"

EXCEL_FILE = "DVVNL_Kanpur_Dehat_AI_Complaint_Routing_Training_Dataset.xlsx"
EXPANDED_EXCEL_FILE = "DVVNL_Kanpur_Dehat_AI_Dataset_1260_Rows.xlsx"
DB_FILE = "discom_complaints.db"

FALLBACK_TRAIN = [
    ("Rania main bazar mein subah 5 baje se light nahi hai, 11 kV feeder trip bata raha hai.", "NO SUPPLY"),
    ("Kisharwal highway ke paas HT line mein tej sparking ho rahi hai aur tar neeche latak raha hai.", "SAFETY / HAZARD"),
    ("UPSIDC Jainpur Site-1 factory gate ke bahar 250 kVA DT ka DO fuse ud gaya hai.", "NO SUPPLY"),
    ("Mati Vikas Bhawan road par pole se service cable jal gayi hai, supply band hai.", "LINE / CABLE FAULT"),
    ("Maitha station bazar mein pichhle 3 din se bahut low voltage aa raha hai.", "VOLTAGE FLUCTUATION"),
    ("Shivli bazar par smart meter ka display blank ho gaya hai aur supply kat gayi hai.", "METER RELATED"),
    ("Gajner chauraha ke paas 100 kVA transformer se oil leak ho raha hai aur dhuan nikal raha hai.", "TRANSFORMER FAILURE"),
    ("Sarwankhera block office ke peeche naye 2 kW connection ke liye jhatpat portal par fee jama hai.", "NEW CONNECTION RELATED"),
    ("Bhognipur chauraha ke paas 5 kW dukaan ka bill galat reading par ban gaya hai.", "BILLING / METER"),
    ("Rajpur block ke paas 1 kW domestic connection ka load badhakar 3 kW karana hai.", "SERVICE RELATED"),
]

@st.cache_resource
def load_kd_training_and_masters():
    X_train, y_train = [], []
    source_parts = []

    if Path(EXPANDED_EXCEL_FILE).exists():
        xl_exp = pd.ExcelFile(EXPANDED_EXCEL_FILE)
        df_exp = pd.read_excel(xl_exp, sheet_name="KD_AI_Dataset_1260", skiprows=2)
        exp_sub = df_exp[df_exp["DATASET_SPLIT"] == "TRAIN"].dropna(subset=["REMARKS", "COMPLAINT_TYPE"])
        X_train.extend(exp_sub["REMARKS"].astype(str).tolist())
        y_train.extend(exp_sub["COMPLAINT_TYPE"].astype(str).tolist())
        source_parts.append(f"{len(exp_sub)} rows from {EXPANDED_EXCEL_FILE}")

    if Path(EXCEL_FILE).exists():
        xl = pd.ExcelFile(EXCEL_FILE)
        df_train = pd.read_excel(xl, sheet_name="AI_Training_Dataset", skiprows=2)
        df_alias = pd.read_excel(xl, sheet_name="Entity_Alias_Dictionary", skiprows=2)
        df_resp = pd.read_excel(xl, sheet_name="Responsibility_Master_KD", skiprows=2)
        df_sla = pd.read_excel(xl, sheet_name="Escalation_&_SLA_Matrix", skiprows=2)

        train_sub = df_train[df_train["Dataset_Split"] == "TRAIN"].dropna(
            subset=["Complaint_Text_Input", "Complaint_Type"]
        )
        X_train.extend(train_sub["Complaint_Text_Input"].astype(str).tolist())
        y_train.extend(train_sub["Complaint_Type"].astype(str).tolist())
        source_parts.append(f"{len(train_sub)} rows from {EXCEL_FILE} ({len(df_alias)} localities)")
    else:
        df_alias = pd.DataFrame()
        df_resp = pd.DataFrame()
        df_sla = pd.DataFrame()

    if not X_train:
        X_train = [x for x, _ in FALLBACK_TRAIN]
        y_train = [y for _, y in FALLBACK_TRAIN]
        source_parts.append("Fallback training set")

    clf_pipe = Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2), lowercase=True, sublinear_tf=True,
            analyzer="word", min_df=1
        )),
        ("clf", LogisticRegression(max_iter=2000, random_state=42, C=5.0))
    ])
    clf_pipe.fit(X_train, y_train)
    source_mode = "Loaded: " + " + ".join(source_parts)
    return clf_pipe, df_alias, df_resp, df_sla, source_mode

model, df_alias, df_resp, df_sla, DATA_SOURCE_STATUS = load_kd_training_and_masters()

CRITICAL = re.compile(
    r"\b(fire|sparking|spark|chingari|shock|electrocution|live wire|wire fallen|tar toot|"
    r"burnt|burning|aag|current lag|current aa|pole me current|broken live|oil leak|dhuan|pole jhuk|khambha toot)\b", re.I
)
URGENT_PAT = re.compile(
    r"\b(transformer jal|dt damaged|dt burnt|jal gaya|burnt|insulator|jumper|high voltage|neutral|industrial feeder|augmentation)\b", re.I
)
PRIORITY_PAT = re.compile(
    r"\b(no electricity|no power|power cut|supply band|light nahi|bijli nahi|bijli gul|"
    r"feeder trip|fuse|single phase|display blank|meter jal|service cable|non-sanctioning|sanction nahi|permanent disconnection|pd)\b", re.I
)

DEPT = {
    "NO SUPPLY": "Operations (O&M)",
    "BILLING / METER": "Commercial / Billing",
    "METER RELATED": "Metering / ETD Kanpur Dehat",
    "TRANSFORMER FAILURE": "Maintenance / Workshop",
    "VOLTAGE FLUCTUATION": "Operations (O&M)",
    "NEW CONNECTION RELATED": "Commercial / Jhatpat Desk",
    "SAFETY / HAZARD": "Emergency / Operations",
    "SERVICE RELATED": "Commercial / Subdivision",
    "Other": "Customer Service",
}

SLA_DEFAULT = {
    "EMERGENCY": "1 hour",
    "URGENT": "4 hours",
    "PRIORITY": "6 hours",
    "ROUTINE": "48 hours",
}

def resolve_kanpur_dehat_assignment(text: str, explicit_loc: str, cat: str, priority: str):
    """Deterministically resolves Kanpur Dehat Locality/Subdivision/SS -> JE -> SDO -> EE."""
    haystack = f"{explicit_loc} {text}".lower()
    best_row = None
    best_len = 0

    if not df_alias.empty:
        for _, row in df_alias.iterrows():
            canonical = str(row.get("Canonical_Locality", "") or "").strip()
            variants = str(row.get("Input_Text_Variants_Keywords", "") or "")
            candidates = [canonical] + [v.strip() for v in variants.split(",") if v.strip()]
            for cand in candidates:
                c_low = cand.lower()
                if len(c_low) >= 3 and re.search(r"\b" + re.escape(c_low) + r"\b", haystack):
                    if len(c_low) > best_len:
                        best_len = len(c_low)
                        best_row = row

    in_jurisdiction = False
    if best_row is not None:
        in_jurisdiction = True
        loc_canonical = str(best_row.get("Canonical_Locality", "") or "")
        je_id = str(best_row.get("JE_ID", "") or "")
        je_seat = str(best_row.get("JE_Seat_Role", "") or "")
        sub_id = str(best_row.get("Subdivision_ID", "") or "")
        sub_name = str(best_row.get("Subdivision_Name", "") or "")
        div_id = str(best_row.get("Division_ID", "") or "")
        div_name = str(best_row.get("Division_Name", "") or "")
        ss_name = str(best_row.get("SS_Name", "") or "")
        fdr_id = str(best_row.get("Feeder_ID", "") or "")
        needs_rev = "NO"
    elif any(k in haystack for k in ["kanpur dehat", "rania", "pukhrayan", "jhinjhak", "akbarpur", "mati", "rasoolabad", "derapur", "sikandra", "bhognipur", "shivli", "maitha", "gajner", "jainpur", "sarwankhera", "amraudha", "rajpur", "sandalpur"]):
        in_jurisdiction = True
        div_id = "KD-EDD-RANIA" if "rania" in haystack else ("KD-EDD-PUKHRAYAN" if "pukhrayan" in haystack else ("KD-EDD-JHIJHAK" if "jhinjhak" in haystack else "KANPUR_DEHAT"))
        div_name = div_id.replace("KD-", "").replace("-", " ")
        sub_name = "Subdivision Desk"
        ss_name = "33/11 kV S/S Desk"
        fdr_id = "11 kV Feeder"
        loc_canonical = explicit_loc.strip()
        je_id = "SDO_DESK_REVIEW"
        je_seat = "Subdivision / SDO Triage"
        sub_id = "SDO_DESK_REVIEW"
        needs_rev = "YES"
    else:
        in_jurisdiction = False
        loc_canonical = explicit_loc.strip()
        je_id = "OUT_OF_JURISDICTION"
        je_seat = "Outside EDC Kanpur Dehat"
        sub_id = "OUT_OF_JURISDICTION"
        sub_name = "Outside Jurisdiction"
        div_id = "OUT_OF_JURISDICTION"
        div_name = "Outside EDC Kanpur Dehat"
        ss_name = "N/A"
        fdr_id = "N/A"
        needs_rev = "YES"

    ee_cug = ""
    if not df_resp.empty and in_jurisdiction:
        r_match = df_resp[df_resp["Division_ID"] == div_id]
        if not r_match.empty:
            ee_cug = str(r_match["EE_CUG"].iloc[0])

    if not in_jurisdiction:
        primary_owner = "Outside EDC Kanpur Dehat Jurisdiction"
        field_staff = "Not Applicable (Revert to Consumer)"
        escalation_contact = "1912"
    elif cat in {"BILLING / METER", "SERVICE RELATED", "NEW CONNECTION RELATED"}:
        primary_owner = f"SDO ({sub_name}) | Div: {div_name}"
        field_staff = f"{je_seat} ({je_id}) | {ss_name}"
        escalation_contact = f"{ee_cug} (Div EE)" if ee_cug else "1912"
    else:
        primary_owner = f"{je_seat} ({je_id}) | {sub_name} ({div_name})"
        field_staff = f"Lineman Gang – {ss_name} ({fdr_id})"
        escalation_contact = f"{ee_cug} (Div EE)" if ee_cug else "1912"

    return {
        "In_Jurisdiction": in_jurisdiction,
        "Location": loc_canonical,
        "JE_ID": je_id,
        "Subdivision_ID": sub_id,
        "Division_ID": div_id,
        "Responsible_Officer": primary_owner,
        "Responsible_Officer_Mobile": escalation_contact,
        "Maintenance_Staff": field_staff,
        "Needs_Human_Review": needs_rev,
    }

def subcategory(text, cat):
    t = text.lower()
    rules = {
        "TRANSFORMER FAILURE": [
            ("DT Overheating / Oil Leak", r"oil|leak|dhuan|overheat|spark"),
            ("DT Damaged / Burnt", r"jal gaya|burnt|burn|damaged|failed"),
            ("LT ACB / Box Burnt", r"acb|distribution box|box burnt"),
        ],
        "NO SUPPLY": [
            ("Single Phase / DT Fuse Blown", r"fuse|single phase|ek phase|1 phase|2 phase"),
            ("Feeder Tripping / Breakdown", r"feeder.*trip|breakdown|no electricity|no power|light nahi|bijli nahi|bijli gul|supply band"),
        ],
        "BILLING / METER": [
            ("Wrong Reading / High Bill", r"high|jyada|wrong|galat|incorrect|bill"),
            ("Payment Not Reflected", r"payment.*(not|nahi)|not reflected"),
        ],
        "METER RELATED": [
            ("Meter Burnt / Display Blank", r"display|blank|burnt|jal"),
            ("Smart / Net Meter Issue", r"smart meter|net meter|ct/pt|mri|recharge"),
        ],
        "VOLTAGE FLUCTUATION": [
            ("High Voltage / Neutral Floating", r"high voltage|neutral|bulb phoot|440v"),
            ("Low Voltage", r"low|kam|110v|120v|motor nahi"),
        ],
        "NEW CONNECTION RELATED": [
            ("Delay With Augmentation", r"estimate|augmentation|pole badhana|50 kw|75 kw"),
            ("Delay Without Augmentation", r"jhatpat|pending|delay|nahi mila|service cable nahi jodi"),
        ],
        "SAFETY / HAZARD": [
            ("Live Wire Fallen / Shock Hazard", r"live wire|wire fallen|tar toot|shock|current|electrocution"),
            ("Sparking / Conductor Sagging", r"spark|chingari|neeche latak|sagging"),
            ("Damaged / Leaning Pole", r"pole jhuk|khambha toot|leaning pole|damaged pole"),
        ],
        "SERVICE RELATED": [
            ("Load Enhancement / Reduction", r"load badha|enhancement|reduction"),
            ("Permanent Disconnection / Mutation", r"permanent disconnection|pd|name transfer"),
        ],
    }
    for name, pat in rules.get(cat, []):
        if re.search(pat, t, re.I):
            return name
    return "General"

def suggested_action(cat, priority, needs_review):
    actions = {
        "SAFETY / HAZARD": "Immediate 11 kV/LT isolation and field inspection; alert JE, SDO & Executive Engineer.",
        "TRANSFORMER FAILURE": "Dispatch maintenance crew for DT inspection, oil/winding check, or replacement requisition.",
        "NO SUPPLY": "Verify 33/11 kV S/S relay status, check HT DO fuse, and restore feeder/DT supply.",
        "BILLING / METER": "Route to SDO commercial desk for meter reading verification and bill revision.",
        "METER RELATED": "Route to JE / ETD Kanpur Dehat (9415909029) for meter replacement or MRI check.",
        "VOLTAGE FLUCTUATION": "Check DT neutral earthing and phase load balance; restore normal voltage profile.",
        "NEW CONNECTION RELATED": "Verify Jhatpat portal application stage and release connection / prepare estimate.",
        "SERVICE RELATED": "Verify consumer ledger/load records at Subdivision (SDO) office and process request.",
        "Other": "Customer service review and manual routing.",
    }
    action = actions.get(cat, actions["Other"])
    if priority == "EMERGENCY":
        action = "[EMERGENCY] " + action
    if needs_review == "YES":
        action += " (Human review required: unmapped/missing Kanpur Dehat locality.)"
    return action

def generate_happiness_code(seed_val: str) -> str:
    digest = hashlib.sha256(str(seed_val).encode("utf-8", errors="ignore")).hexdigest()
    num = int(digest[:8], 16) % 9000 + 1000
    return f"{num:04d}"

def ticket_id(text):
    digest = hashlib.sha1(text.encode("utf-8", errors="ignore")).hexdigest()[:6].upper()
    return f"KD-2026-{digest}"

def classify(text, explicit_loc=""):
    text = "" if pd.isna(text) else str(text).strip()
    if not text:
        return {
            "Ticket_ID": ticket_id("blank"), "Category": "Other", "Subcategory": "General",
            "Confidence": 0.0, "Priority": "ROUTINE", "Department": "Customer Service",
            "SLA": "48 hours", "Location": "", "JE_ID": "NEEDS_HUMAN_REVIEW",
            "Subdivision_ID": "NEEDS_HUMAN_REVIEW", "Division_ID": "KANPUR_DEHAT",
            "Responsible_Officer": "SDO Subdivision Triage", "Responsible_Officer_Mobile": "1912",
            "Maintenance_Staff": "", "Needs_Human_Review": "YES",
            "Suggested_Action": "Customer service review and manual routing."
        }

    probs = model.predict_proba([text])[0]
    classes = model.classes_
    idx = probs.argmax()
    cat = classes[idx]
    conf = float(probs[idx])

    if CRITICAL.search(text):
        priority = "EMERGENCY"
        if re.search(r"transformer|oil leak|dhuan", text, re.I) and not re.search(r"wire fallen|shock|current|tar toot", text, re.I):
            cat = "TRANSFORMER FAILURE"
        elif re.search(r"wire|shock|electrocution|fire|aag|pole|current|spark|chingari", text, re.I):
            cat = "SAFETY / HAZARD"
    elif URGENT_PAT.search(text):
        priority = "URGENT"
    elif PRIORITY_PAT.search(text):
        priority = "PRIORITY"
    else:
        priority = "ROUTINE"

    sub = subcategory(text, cat)
    assign = resolve_kanpur_dehat_assignment(text, explicit_loc, cat, priority)

    sla_str = SLA_DEFAULT[priority]
    if not df_sla.empty:
        m_sla = df_sla[df_sla["Complaint_Type"].str.upper() == cat.upper()]
        if not m_sla.empty:
            hrs = int(m_sla["Target_SLA_Hours"].min())
            if priority == "EMERGENCY":
                hrs = min(hrs, 2)
            sla_str = f"{hrs} hours" if hrs > 1 else "1 hour"

    if not assign.get("In_Jurisdiction", True):
        sugg_act = "Revert to consumer: Registered complaint does not belong to EDC Kanpur Dehat jurisdiction."
    else:
        sugg_act = suggested_action(cat, priority, assign["Needs_Human_Review"])

    return {
        "Ticket_ID": ticket_id(text),
        "In_Jurisdiction": assign.get("In_Jurisdiction", True),
        "Category": cat,
        "Subcategory": sub,
        "Confidence": round(conf, 3),
        "Priority": priority,
        "Department": DEPT.get(cat, "Customer Service"),
        "SLA": sla_str,
        "Location": assign["Location"],
        "JE_ID": assign["JE_ID"],
        "Subdivision_ID": assign["Subdivision_ID"],
        "Division_ID": assign["Division_ID"],
        "Responsible_Officer": assign["Responsible_Officer"],
        "Responsible_Officer_Mobile": assign["Responsible_Officer_Mobile"],
        "Maintenance_Staff": assign["Maintenance_Staff"],
        "Needs_Human_Review": assign["Needs_Human_Review"],
        "Suggested_Action": sugg_act,
    }

def sla_hours(sla_text):
    m = re.search(r"(\d+)", str(sla_text))
    return int(m.group(1)) if m else 24

def sla_state(created_at, sla_text, status):
    if status in ("Resolved", "Closed"):
        return "Completed"
    try:
        created = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
        elapsed = (datetime.now() - created).total_seconds() / 3600
        allowed = sla_hours(sla_text)
        remaining = allowed - elapsed
        if remaining < 0:
            return "SLA Breached"
        if remaining <= max(0.5, allowed * 0.25):
            return "Near SLA"
        return "Within SLA"
    except Exception:
        return "Unknown"

def remaining_time(created_at, sla_text, status):
    if status in ("Resolved", "Closed"):
        return "Completed"
    try:
        created = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
        allowed = sla_hours(sla_text)
        remaining = allowed - (datetime.now() - created).total_seconds() / 3600
        if remaining < 0:
            return f"Overdue by {abs(remaining):.1f} h"
        return f"{remaining:.1f} h left"
    except Exception:
        return "Unknown"

def init_db():
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                ticket_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                complaint_text TEXT NOT NULL,
                category TEXT,
                subcategory TEXT,
                confidence REAL,
                priority TEXT,
                department TEXT,
                sla TEXT,
                location TEXT,
                suggested_action TEXT,
                status TEXT DEFAULT 'Open',
                resolution_note TEXT DEFAULT '',
                updated_at TEXT,
                customer_name TEXT DEFAULT '',
                customer_mobile TEXT DEFAULT '',
                customer_location TEXT DEFAULT '',
                connection_no TEXT DEFAULT '',
                connection_type TEXT DEFAULT '',
                responsible_officer TEXT DEFAULT '',
                responsible_officer_mobile TEXT DEFAULT '',
                maintenance_staff TEXT DEFAULT '',
                maintenance_staff_mobile TEXT DEFAULT '',
                closure_photo_name TEXT DEFAULT '',
                closure_photo BLOB,
                closure_gps_lat TEXT DEFAULT '',
                closure_gps_lon TEXT DEFAULT '',
                closure_gps_note TEXT DEFAULT '',
                je_id TEXT DEFAULT '',
                subdivision_id TEXT DEFAULT '',
                division_id TEXT DEFAULT ''
            )
        """)

def migrate_db():
    required = {
        "customer_name": "TEXT DEFAULT ''",
        "customer_mobile": "TEXT DEFAULT ''",
        "customer_location": "TEXT DEFAULT ''",
        "connection_no": "TEXT DEFAULT ''",
        "connection_type": "TEXT DEFAULT ''",
        "responsible_officer": "TEXT DEFAULT ''",
        "responsible_officer_mobile": "TEXT DEFAULT ''",
        "maintenance_staff": "TEXT DEFAULT ''",
        "maintenance_staff_mobile": "TEXT DEFAULT ''",
        "closure_photo_name": "TEXT DEFAULT ''",
        "closure_photo": "BLOB",
        "closure_gps_lat": "TEXT DEFAULT ''",
        "closure_gps_lon": "TEXT DEFAULT ''",
        "closure_gps_note": "TEXT DEFAULT ''",
        "je_id": "TEXT DEFAULT ''",
        "subdivision_id": "TEXT DEFAULT ''",
        "division_id": "TEXT DEFAULT ''",
        "happiness_code": "TEXT DEFAULT ''",
        "issued_happiness_code": "TEXT DEFAULT ''",
        "verified_happiness_code": "TEXT DEFAULT ''",
        "happiness_mobile": "TEXT DEFAULT ''",
        "happiness_verified": "TEXT DEFAULT 'NO'",
    }
    with sqlite3.connect(DB_FILE) as con:
        existing = {r[1] for r in con.execute("PRAGMA table_info(complaints)").fetchall()}
        for col, definition in required.items():
            if col not in existing:
                con.execute(f"ALTER TABLE complaints ADD COLUMN {col} {definition}")

def save_customer_and_assignment(ticket_id_val, values):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            UPDATE complaints SET
            customer_name=?, customer_mobile=?, customer_location=?,
            connection_no=?, connection_type=?,
            responsible_officer=?, responsible_officer_mobile=?,
            maintenance_staff=?, maintenance_staff_mobile=?,
            je_id=?, subdivision_id=?, division_id=?, updated_at=?
            WHERE ticket_id=?
        """, (
            values["customer_name"], values["customer_mobile"], values["customer_location"],
            values["connection_no"], values["connection_type"],
            values["responsible_officer"], values["responsible_officer_mobile"],
            values["maintenance_staff"], values["maintenance_staff_mobile"],
            values.get("je_id", ""), values.get("subdivision_id", ""), values.get("division_id", ""),
            now, ticket_id_val
        ))

def close_ticket_with_photo(ticket_id_val, note, photo_name, photo_bytes, lat, lon, gps_note, happiness_code="", happiness_verified="NO"):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            UPDATE complaints SET
            status='Closed', resolution_note=?, closure_photo_name=?,
            closure_photo=?, closure_gps_lat=?, closure_gps_lon=?,
            closure_gps_note=?, happiness_code=?, verified_happiness_code=?,
            happiness_verified=?, updated_at=?
            WHERE ticket_id=?
        """, (note, photo_name, photo_bytes, lat, lon, gps_note, happiness_code, happiness_code, happiness_verified, now, ticket_id_val))

def save_complaint(text, result, unique_suffix="", mobile_no=""):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    init_status = "Assigned" if result.get("JE_ID") not in ("", "NEEDS_HUMAN_REVIEW") else "Open"
    t_id = result["Ticket_ID"]
    if unique_suffix:
        extra = hashlib.sha1(str(unique_suffix).encode("utf-8", errors="ignore")).hexdigest()[:3].upper()
        t_id = f"{t_id}-{extra}"
        result = dict(result)
        result["Ticket_ID"] = t_id
    issued_hc = generate_happiness_code(t_id)
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            INSERT OR REPLACE INTO complaints
            (ticket_id, created_at, complaint_text, category, subcategory,
             confidence, priority, department, sla, location,
             suggested_action, status, resolution_note, updated_at,
             responsible_officer, responsible_officer_mobile, maintenance_staff,
             je_id, subdivision_id, division_id,
             customer_mobile, happiness_mobile, issued_happiness_code, happiness_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'NO')
        """, (
            t_id, now, text, result["Category"],
            result["Subcategory"], result["Confidence"], result["Priority"],
            result["Department"], result["SLA"], result["Location"],
            result["Suggested_Action"], init_status, now,
            result["Responsible_Officer"], result["Responsible_Officer_Mobile"],
            result["Maintenance_Staff"], result["JE_ID"],
            result["Subdivision_ID"], result["Division_ID"],
            str(mobile_no or ""), str(mobile_no or ""), issued_hc
        ))
    return t_id

def load_complaints():
    with sqlite3.connect(DB_FILE) as con:
        return pd.read_sql_query(
            "SELECT * FROM complaints ORDER BY created_at DESC", con
        )

def update_ticket(ticket_id_val, status, note):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            UPDATE complaints
            SET status=?, resolution_note=?, updated_at=?
            WHERE ticket_id=?
        """, (status, note, now, ticket_id_val))


def init_notification_db():
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS notification_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sent_at TEXT NOT NULL,
                ticket_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                channel TEXT NOT NULL,
                recipient_mobile TEXT NOT NULL,
                message_text TEXT NOT NULL,
                delivery_mode TEXT NOT NULL,
                delivery_status TEXT NOT NULL
            )
        """)

def format_indian_mobile(mobile_raw: str) -> str:
    digits = "".join(ch for ch in str(mobile_raw or "") if ch.isdigit())
    if len(digits) == 10:
        return "91" + digits
    if len(digits) == 12 and digits.startswith("91"):
        return digits
    return digits

def build_ack_message(ticket_id_val: str, event_type: str, category: str, priority: str, sla: str, division_id: str, officer: str, role_view_val: str = "Executive Engineer (EE)", happiness_code_val: str = "") -> str:
    hc = happiness_code_val.strip() or generate_happiness_code(ticket_id_val)
    if event_type == "OUT_OF_JURISDICTION":
        return (
            f"DVVNL EDC Kanpur Dehat: Revert Notice — Your registered complaint (Ref: {ticket_id_val}) "
            f"does not belong to our jurisdiction (EDC Kanpur Dehat: EDD Rania, EDD Pukhrayan, EDD Jhinjhak). "
            f"Please register your grievance with your respective DISCOM / Electricity Distribution Circle or call 1912."
        )
    if event_type == "REGISTRATION":
        return (
            f"DVVNL Kanpur Dehat: Complaint Registered.\n"
            f"Ticket ID: {ticket_id_val}\n"
            f"Issue: {category} ({priority}) | SLA: {sla}\n"
            f"Happiness Code: {hc} (Share with staff ONLY after supply is restored OR problem resolved)"
        )
    else:
        return (
            f"DVVNL Kanpur Dehat: Ticket {ticket_id_val} Resolved & Closed.\n"
            f"Thank you for confirming with Happiness Code {hc}."
        )

def dispatch_notification(ticket_id_val: str, event_type: str, channel: str, mobile_raw: str, msg_text: str) -> dict:
    """Dispatches via live WhatsApp Cloud API / SMS Webhook if configured, else generates real 1-click WhatsApp/SMS links & logs to SQLite."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    intl_mobile = format_indian_mobile(mobile_raw)
    encoded_msg = urllib.parse.quote(msg_text)
    wa_url = f"https://wa.me/{intl_mobile}?text={encoded_msg}" if intl_mobile else f"https://wa.me/?text={encoded_msg}"
    sms_url = f"sms:+{intl_mobile}?body={encoded_msg}" if intl_mobile else f"sms:?body={encoded_msg}"

    mode = "READY_1CLICK_AND_LOGGED"
    status = f"Logged in SQLite ({channel})"

    # Optional real API execution if environment variables are set
    if channel == "WhatsApp" and os.environ.get("WHATSAPP_TOKEN") and os.environ.get("WHATSAPP_PHONE_NUMBER_ID") and intl_mobile:
        try:
            url = f"https://graph.facebook.com/v26.0/{os.environ['WHATSAPP_PHONE_NUMBER_ID'].strip()}/messages"
            payload = json.dumps({
                "messaging_product": "whatsapp",
                "to": intl_mobile,
                "type": "text",
                "text": {"preview_url": False, "body": msg_text}
            }).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers={
                    "Authorization": f"Bearer {os.environ['WHATSAPP_TOKEN'].strip()}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                mode = "LIVE_WHATSAPP_CLOUD_API"
                status = f"HTTP {resp.status} Sent"
        except Exception as ex:
            mode = "API_FALLBACK_1CLICK"
            status = f"Fallback ({ex})"
    elif channel == "SMS" and os.environ.get("SMS_WEBHOOK_URL") and intl_mobile:
        try:
            payload = json.dumps({"to": intl_mobile, "message": msg_text, "ticket_id": ticket_id_val}).encode("utf-8")
            req = urllib.request.Request(
                os.environ["SMS_WEBHOOK_URL"].strip(),
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                mode = "LIVE_SMS_GATEWAY"
                status = f"HTTP {resp.status} Sent"
        except Exception as ex:
            mode = "API_FALLBACK_1CLICK"
            status = f"Fallback ({ex})"

    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            INSERT INTO notification_logs (sent_at, ticket_id, event_type, channel, recipient_mobile, message_text, delivery_mode, delivery_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (now, ticket_id_val, event_type, channel, intl_mobile or "NOT_PROVIDED", msg_text, mode, status))

    return {
        "ticket_id": ticket_id_val,
        "channel": channel,
        "to": intl_mobile or "Not provided",
        "message": msg_text,
        "wa_url": wa_url,
        "sms_url": sms_url,
        "mode": mode,
        "status": status,
    }

def load_notification_logs():
    with sqlite3.connect(DB_FILE) as con:
        return pd.read_sql_query("SELECT * FROM notification_logs ORDER BY log_id DESC LIMIT 50", con)

init_db()
migrate_db()
init_notification_db()


# ==============================================================================
# ROLE-BASED ACCESS CONTROL (PASSCODE AUTHENTICATION) & ROLE-SPECIFIC UI LAYOUTS
# ==============================================================================
ROLE_PASSCODES = {
    "Executive Engineer (EE)": "1111",
    "Sub-Divisional Officer (SDO)": "2222",
    "Junior Engineer (JE)": "3333",
    "Maintenance Staff": "4444",
}

ROLE_BADGES = {
    "Executive Engineer (EE)": ("🏛️ Division Review & Audit Console — Executive Engineer (EE)", "#1E3A8A", "#DBEAFE"),
    "Sub-Divisional Officer (SDO)": ("🏢 Subdivision Closure & Verification Desk — Sub-Divisional Officer (SDO)", "#0F766E", "#CCFBF1"),
    "Junior Engineer (JE)": ("⚡ Section & Feeder Field Operations — Junior Engineer (JE)", "#B45309", "#FEF3C7"),
    "Maintenance Staff": ("🛠️ Lineman Gang Field Work & Happiness Code Collection — Maintenance Staff", "#374151", "#F3F4F6"),
}

if "authenticated_role" not in st.session_state:
    st.session_state["authenticated_role"] = "Sub-Divisional Officer (SDO)"

with st.sidebar:
    st.header("🔐 Role Access & Login")
    st.caption(f"Current Active Role: **{st.session_state['authenticated_role']}**")
    target_role = st.selectbox(
        "Select Role to Switch",
        list(ROLE_PASSCODES.keys()),
        index=list(ROLE_PASSCODES.keys()).index(st.session_state["authenticated_role"]),
        key="target_role_select",
    )
    if target_role != st.session_state["authenticated_role"]:
        entered_pin = st.text_input(
            f"Enter 4-digit Role Passcode for {target_role}",
            type="password",
            max_chars=6,
            key="role_switch_pin",
        )
        if st.button("Verify Code & Switch Role", type="primary", use_container_width=True):
            if entered_pin.strip() == ROLE_PASSCODES[target_role]:
                st.session_state["authenticated_role"] = target_role
                st.success(f"Switched to {target_role}")
                st.rerun()
            else:
                st.error("Invalid Role Passcode! Access denied.")
        with st.expander("Demo Role Passcodes (for Evaluation)"):
            st.markdown(
                "- **Executive Engineer (EE):** `1111`\n"
                "- **Sub-Divisional Officer (SDO):** `2222`\n"
                "- **Junior Engineer (JE):** `3333`\n"
                "- **Maintenance Staff:** `4444`"
            )
    else:
        st.success(f"Authenticated as {st.session_state['authenticated_role']}")

    st.divider()
    st.subheader("Role Workflow & Permissions")
    if st.session_state["authenticated_role"] == "Sub-Divisional Officer (SDO)":
        st.markdown(
            "✅ View System-Generated **Happiness Code**\n"
            "✅ Match Customer Code & **Close Ticket** (Code + GPS + Photo)\n"
            "✅ Re-assign JE / Lineman Gang\n"
            "✅ Review Field GPS Photos"
        )
    elif st.session_state["authenticated_role"] == "Maintenance Staff":
        st.markdown(
            "✅ Complete Field Repair & Collect **Happiness Code** from Customer\n"
            "✅ Upload Field Photo & GPS Coordinates\n"
            "🚫 System Generated Code **Hidden** (Prevents Pre-fill Fraud)\n"
            "🚫 Ticket Closure **Done by SDO**"
        )
    elif st.session_state["authenticated_role"] == "Junior Engineer (JE)":
        st.markdown(
            "✅ Manage Section Feeder Tasks & Collect Customer Code\n"
            "✅ Upload Geotagged GPS Repair Evidence\n"
            "🚫 System Generated Code **Hidden**\n"
            "🚫 Ticket Closure **Done by SDO**"
        )
    else:
        st.markdown(
            "✅ Full Division **Audit & Review** of All Tickets\n"
            "✅ Inspect Happiness Code Match Status, Photos & GPS\n"
            "✅ Bulk Excel/CSV Auto-Assignment & SMS/WhatsApp Logs"
        )

role_view = st.session_state["authenticated_role"]
badge_title, badge_fg, badge_bg = ROLE_BADGES[role_view]

st.markdown(
    f"""
    <div class="dvvnl-masthead">
        <div class="dvvnl-brand-left">
            <div class="dvvnl-emblem">⚡</div>
            <div>
                <div class="dvvnl-org-title">Dakshinanchal Vidyut Vitaran Nigam Ltd. (UPPCL / DVVNL)</div>
                <div class="dvvnl-portal-title">Automating Complaint Resolution through an AI/NLP Complaint Agent</div>
                <div class="dvvnl-portal-sub">Electricity Distribution Circle (EDC) Kanpur Dehat • EDD Rania • EDD Pukhrayan • EDD Jhinjhak (47 Substations)</div>
            </div>
        </div>
        <div class="dvvnl-status-pills">
            <div class="dvvnl-pill-live">● AI/NLP Routing Engine Online</div>
            <div class="dvvnl-pill-helpline">24×7 Consumer Helpline: 1912</div>
        </div>
    </div>
    <div class="role-subnav" style="border-left-color:{badge_fg};">
        <div>
            <span style="font-size:16px; font-weight:700; color:{badge_fg};">{badge_title}</span>
            <div style="font-size:12.5px; color:#475569; margin-top:2px;">{DATA_SOURCE_STATUS}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

def sanitize_df_for_role(df_in: pd.DataFrame, active_role: str) -> pd.DataFrame:
    """
    Hides the system-generated target Happiness Code from Maintenance Staff and JE tables so field staff
    must collect the genuine code from the satisfied customer rather than reading it off a screen.
    SDO (who matches and closes) and EE (who audits/reviews) can inspect verification columns.
    """
    out_df = df_in.copy()
    if active_role in ("Maintenance Staff", "Junior Engineer (JE)"):
        secret_cols = [
            "issued_happiness_code",
            "happiness_mobile",
        ]
        out_df = out_df.drop(columns=[c for c in secret_cols if c in out_df.columns], errors="ignore")
    return out_df

def save_field_work_with_collected_code(
    ticket_id_val: str,
    field_status: str,
    note: str,
    photo_name: str,
    photo_bytes: bytes,
    lat: str,
    lon: str,
    gps_note: str,
    collected_code: str = "",
):
    """Saves field photo, GPS, and customer-collected Happiness Code submitted by Maintenance Staff / JE for SDO matching."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            UPDATE complaints SET
            status=?, resolution_note=?, closure_photo_name=?,
            closure_photo=?, closure_gps_lat=?, closure_gps_lon=?,
            closure_gps_note=?, happiness_code=?, updated_at=?
            WHERE ticket_id=?
        """, (field_status, note, photo_name, photo_bytes, lat, lon, gps_note, collected_code, now, ticket_id_val))

def extract_consumer_details_from_text(text: str) -> dict:
    """Automatically extracts consumer name, 10-digit mobile number, connection/account ID, and connection type from raw complaint text."""
    t = str(text or "")
    extracted = {"name": "", "mobile": "", "connection_no": "", "connection_type": ""}

    # 1. Mobile number (Indian 10-digit starting 6-9, with optional +91/0)
    m_mob = re.search(r"(?:\+?91[\s-]?)?\b([6-9]\d{9})\b", t)
    if m_mob:
        extracted["mobile"] = m_mob.group(1)

    # 2. Connection / Account / Service ID (e.g., 10-12 digit UPPCL account ID or labeled Connection/Acc/CA No)
    m_conn = re.search(
        r"(?:connection\s*(?:no|number|id)?|account\s*(?:no|number|id)?|acc\s*(?:no)?|ca\s*(?:no)?|k\s*no|consumer\s*id)\s*[:\-#]?\s*([A-Z0-9]{6,15})",
        t,
        re.I,
    )
    if m_conn:
        extracted["connection_no"] = m_conn.group(1).upper()
    else:
        for num_m in re.finditer(r"\b(\d{10,12})\b", t):
            cand = num_m.group(1)
            if cand != extracted["mobile"]:
                extracted["connection_no"] = cand
                break

    # 3. Consumer Name (labeled Name/Naam/Consumer/Applicant or "my name is ...")
    m_name = re.search(
        r"(?:consumer\s*name|customer\s*name|applicant\s*name|name|naam|mera\s+naam|my\s+name\s+is)\s*[:\-]?\s*([A-Za-z][A-Za-z\s\.]{1,35}?)(?=[,\n\r]|\b(?:mob|mobile|phone|conn|connection|acc|account|vill|village|r/o|s/o|from|ka|ki|ke|mein|me|se)\b|$)",
        t,
        re.I,
    )
    if m_name:
        extracted["name"] = " ".join(m_name.group(1).strip().split()).title()

    # 4. Connection Type
    if re.search(r"\b(industrial|factory|udhyog|mill|plant)\b", t, re.I):
        extracted["connection_type"] = "Industrial"
    elif re.search(r"\b(commercial|dukaan|shop|market|mall|hotel)\b", t, re.I):
        extracted["connection_type"] = "Commercial"
    elif re.search(r"\b(agricultural|tubewell|pump|sinchai|kisan|ptw)\b", t, re.I):
        extracted["connection_type"] = "Agricultural"
    elif re.search(r"\b(institutional|school|hospital|college|office|bhawan)\b", t, re.I):
        extracted["connection_type"] = "Institutional"
    elif re.search(r"\b(domestic|gharelu|home|house|ghar)\b", t, re.I):
        extracted["connection_type"] = "Domestic"

    return extracted

def render_live_intake_panel(active_role: str):
    complaint = st.text_area(
        "Write / paste the complaint here (Hinglish / Hindi-Roman / English)",
        value="",
        placeholder="Write / paste the complaint here (e.g., Name: Ramesh Kumar, Mobile: 9876543210, Connection No: 7412589630 — Rania main bazar mein subah se light nahi hai...)",
        height=115,
        key=f"complaint_input_{active_role}",
    )
    parsed_info = extract_consumer_details_from_text(complaint)
    if complaint.strip() and any(parsed_info.values()):
        st.caption(
            f"Auto-detected from complaint text -> Name: `{parsed_info['name'] or '—'}` | "
            f"Mobile: `{parsed_info['mobile'] or '—'}` | Connection No: `{parsed_info['connection_no'] or '—'}` | "
            f"Type: `{parsed_info['connection_type'] or '—'}`"
        )

    st.subheader("Customer / connection details (Auto-extracted from text or enter manually)")
    f1, f2, f3 = st.columns(3)
    customer_name = f1.text_input("Customer name", value="", placeholder=parsed_info["name"] or "Auto-extracted from text or enter name", key=f"cname_{active_role}")
    customer_mobile = f2.text_input("Customer mobile no.", value="", placeholder=parsed_info["mobile"] or "Auto-extracted 10-digit mobile", key=f"cmob_{active_role}")
    customer_location = f3.text_input("Customer locality / village (optional override)", value="", placeholder="Auto-detected from complaint text", key=f"cloc_{active_role}")
    f4, f5 = st.columns(2)
    connection_no = f4.text_input("Connection no.", value="", placeholder=parsed_info["connection_no"] or "Auto-extracted from text or enter ID", key=f"cno_{active_role}")
    conn_options = ["Domestic", "Commercial", "Industrial", "Agricultural", "Institutional", "Other"]
    default_conn_idx = conn_options.index(parsed_info["connection_type"]) if parsed_info["connection_type"] in conn_options else 0
    connection_type = f5.selectbox(
        "Connection type",
        conn_options,
        index=default_conn_idx,
        key=f"ctype_{active_role}",
    )

    if st.button("Run AI/NLP Auto-Assignment Agent", type="primary", key=f"run_btn_{active_role}"):
        if not complaint.strip():
            st.warning("Please write or paste the consumer complaint first.")
            return

        final_name = customer_name.strip() or parsed_info["name"]
        final_mobile = customer_mobile.strip() or parsed_info["mobile"]
        final_conn_no = connection_no.strip() or parsed_info["connection_no"]
        final_conn_type = parsed_info["connection_type"] if (parsed_info["connection_type"] and connection_type == "Domestic") else connection_type

        r = classify(complaint, customer_location)

        # Check Jurisdiction (EDC Kanpur Dehat)
        if not r.get("In_Jurisdiction", True):
            ref_id = r["Ticket_ID"]
            revert_msg = build_ack_message(
                ref_id, "OUT_OF_JURISDICTION", r["Category"], r["Priority"],
                r["SLA"], r["Division_ID"], r["Responsible_Officer"], role_view_val=active_role
            )
            wa_rev = dispatch_notification(ref_id, "OUT_OF_JURISDICTION", "WhatsApp", final_mobile, revert_msg)
            sms_rev = dispatch_notification(ref_id, "OUT_OF_JURISDICTION", "SMS", final_mobile, revert_msg)
            st.session_state["last_ack_dispatch"] = {"wa": wa_rev, "sms": sms_rev, "out_of_jurisdiction": True}
            st.error(
                f"Out of Jurisdiction ({ref_id}): Your registered complaint does not belong to our jurisdiction "
                f"(DVVNL EDC Kanpur Dehat: EDD Rania, EDD Pukhrayan, EDD Jhinjhak). "
                f"Please revert to the consumer using the WhatsApp / SMS notice below."
            )
        else:
            save_complaint(complaint, r, mobile_no=final_mobile)
            save_customer_and_assignment(r["Ticket_ID"], {
                "customer_name": final_name, "customer_mobile": final_mobile,
                "customer_location": r["Location"] or customer_location, "connection_no": final_conn_no,
                "connection_type": final_conn_type, "responsible_officer": r["Responsible_Officer"],
                "responsible_officer_mobile": r["Responsible_Officer_Mobile"],
                "maintenance_staff": r["Maintenance_Staff"], "maintenance_staff_mobile": "",
                "je_id": r["JE_ID"], "subdivision_id": r["Subdivision_ID"], "division_id": r["Division_ID"]
            })
            _ack_hc = generate_happiness_code(r["Ticket_ID"])
            ack_msg = build_ack_message(
                r["Ticket_ID"], "REGISTRATION", r["Category"], r["Priority"],
                r["SLA"], r["Division_ID"], r["Responsible_Officer"],
                role_view_val=active_role, happiness_code_val=_ack_hc
            )
            wa_res = dispatch_notification(r["Ticket_ID"], "REGISTRATION", "WhatsApp", final_mobile, ack_msg)
            sms_res = dispatch_notification(r["Ticket_ID"], "REGISTRATION", "SMS", final_mobile, ack_msg)
            st.session_state["last_ack_dispatch"] = {"wa": wa_res, "sms": sms_res, "out_of_jurisdiction": False}

            st.caption(
                f"Acknowledgement / Ticket: {r['Ticket_ID']} • "
                f"System Happiness Code `{_ack_hc}` generated • Consumer: `{final_name or 'N/A'}` | Mobile: `{final_mobile or 'Not provided'}` | Conn: `{final_conn_no or 'N/A'}`"
            )
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Category", r["Category"])
            c2.metric("Urgency", r["Priority"])
            c3.metric("Division", r["Division_ID"])
            c4.metric("SLA", r["SLA"])

            c5, c6 = st.columns(2)
            c5.markdown(f"**Subcategory:** {r['Subcategory']}")
            c5.markdown(f"**Resolved Locality:** {r['Location'] or 'Subdivision Desk Review'}")
            c5.markdown(f"**Assigned JE / Subdivision:** `{r['JE_ID']}` / `{r['Subdivision_ID']}`")
            c6.markdown(f"**Responsible Officer:** {r['Responsible_Officer']}")
            c6.markdown(f"**Escalation / Div CUG:** {r['Responsible_Officer_Mobile']}")
            c6.markdown(f"**NLP Model Confidence:** {r['Confidence']:.1%}")

    if "last_ack_dispatch" in st.session_state:
        disp = st.session_state["last_ack_dispatch"]
        if disp.get("out_of_jurisdiction"):
            st.subheader("Out-of-Jurisdiction Consumer Revert Message (WhatsApp & SMS)")
        else:
            st.subheader("Live SMS & WhatsApp Acknowledgment Dispatch")
        st.code(disp["wa"]["message"], language=None)
        b_col1, b_col2 = st.columns(2)
        b_col1.link_button("📲 Send WhatsApp Message (wa.me)", disp["wa"]["wa_url"], use_container_width=True)
        b_col2.link_button("✉️ Send SMS Message (SMS App)", disp["sms"]["sms_url"], use_container_width=True)
        st.caption(f"Audit Status: WhatsApp -> {disp['wa']['status']} | SMS -> {disp['sms']['status']}")

def render_bulk_panel():
    f = st.file_uploader("Upload Kanpur Dehat complaints (.xlsx or .csv)", type=["xlsx", "csv"])
    if f:
        try:
            df = pd.read_excel(f) if f.name.lower().endswith("xlsx") else pd.read_csv(f)
            st.write("Preview", df.head())
            cols = list(df.columns)
            default_idx = next(
                (i for i, c in enumerate(cols)
                 if "remark" in str(c).lower() or "complaint" in str(c).lower() or "description" in str(c).lower()), 0
            )
            mob_default_idx = next(
                (i + 1 for i, c in enumerate(cols)
                 if "mobile" in str(c).lower() or "phone" in str(c).lower() or "contact" in str(c).lower()), 0
            )
            text_col = st.selectbox("Select complaint-text column", cols, index=default_idx)
            loc_col_options = ["<Auto-combine Subdivision + Substation + Address + Text>"] + cols
            loc_col = st.selectbox("Select locality/subdivision/address column", loc_col_options, index=0)
            mob_col_options = ["<Auto-detect from Mobile column or Complaint Text>"] + cols
            mob_col = st.selectbox("Select consumer mobile number column", mob_col_options, index=mob_default_idx)

            ack_channels = st.multiselect(
                "Bulk Consumer Acknowledgment Options (WhatsApp & Mobile SMS)",
                ["WhatsApp Acknowledgment", "Mobile SMS Acknowledgment"],
                default=["WhatsApp Acknowledgment", "Mobile SMS Acknowledgment"],
                key="bulk_ack_channels",
            )

            if st.button("Process, Auto-Assign & Generate Bulk Acknowledgments", type="primary"):
                out = df.copy()
                def _row_classify(row):
                    txt = "" if pd.isna(row[text_col]) else str(row[text_col])
                    if loc_col != "<Auto-combine Subdivision + Substation + Address + Text>":
                        loc_ctx = "" if pd.isna(row[loc_col]) else str(row[loc_col])
                    else:
                        loc_ctx = " ".join(
                            str(row[c]) for c in ["DIVISION", "SUBDIVISION", "SUBSTATION", "CONSUMER_ADDRESS"]
                            if c in row and pd.notna(row[c])
                        )
                    return classify(txt, loc_ctx)

                results = out.apply(_row_classify, axis=1).apply(pd.Series)
                out = pd.concat([out, results], axis=1)

                saved_ids, extracted_names, extracted_mobs, extracted_conns = [], [], [], []
                ack_messages, wa_links, sms_links, jurisdiction_notes = [], [], [], []

                for row_i, (original_text, result_dict) in enumerate(zip(out[text_col].astype(str), results.to_dict("records"))):
                    parsed = extract_consumer_details_from_text(original_text)
                    c_no = str(out.iloc[row_i].get("COMPLAINT_NO", row_i))

                    # Resolve mobile from explicit column -> standard column -> complaint text
                    mob_val = ""
                    if mob_col != "<Auto-detect from Mobile column or Complaint Text>":
                        raw_m = out.iloc[row_i].get(mob_col, "")
                        mob_val = "" if pd.isna(raw_m) else str(raw_m).strip()
                    elif "CONSUMER_MOBILE" in out.columns and pd.notna(out.iloc[row_i]["CONSUMER_MOBILE"]):
                        mob_val = str(out.iloc[row_i]["CONSUMER_MOBILE"]).strip()
                    if not mob_val:
                        mob_val = parsed["mobile"]

                    name_val = str(out.iloc[row_i].get("CONSUMER_NAME", "")).strip() if ("CONSUMER_NAME" in out.columns and pd.notna(out.iloc[row_i].get("CONSUMER_NAME"))) else parsed["name"]
                    conn_val = str(out.iloc[row_i].get("CONNECTION_NO", "")).strip() if ("CONNECTION_NO" in out.columns and pd.notna(out.iloc[row_i].get("CONNECTION_NO"))) else parsed["connection_no"]

                    in_jur = bool(result_dict.get("In_Jurisdiction", True))
                    if not in_jur:
                        ref_tid = f"{result_dict['Ticket_ID']}-{hashlib.sha1(f'{row_i}_{c_no}'.encode()).hexdigest()[:3].upper()}"
                        msg_txt = build_ack_message(
                            ref_tid, "OUT_OF_JURISDICTION", result_dict["Category"], result_dict["Priority"],
                            result_dict["SLA"], result_dict["Division_ID"], result_dict["Responsible_Officer"]
                        )
                        j_note = "Out of Jurisdiction — Revert to Consumer"
                    else:
                        ref_tid = save_complaint(original_text, result_dict, unique_suffix=f"{row_i}_{c_no}", mobile_no=mob_val)
                        save_customer_and_assignment(ref_tid, {
                            "customer_name": name_val, "customer_mobile": mob_val,
                            "customer_location": result_dict["Location"], "connection_no": conn_val,
                            "connection_type": parsed["connection_type"] or "Domestic",
                            "responsible_officer": result_dict["Responsible_Officer"],
                            "responsible_officer_mobile": result_dict["Responsible_Officer_Mobile"],
                            "maintenance_staff": result_dict["Maintenance_Staff"], "maintenance_staff_mobile": "",
                            "je_id": result_dict["JE_ID"], "subdivision_id": result_dict["Subdivision_ID"],
                            "division_id": result_dict["Division_ID"]
                        })
                        hc_val = generate_happiness_code(ref_tid)
                        msg_txt = build_ack_message(
                            ref_tid, "REGISTRATION", result_dict["Category"], result_dict["Priority"],
                            result_dict["SLA"], result_dict["Division_ID"], result_dict["Responsible_Officer"],
                            happiness_code_val=hc_val
                        )
                        j_note = "In Jurisdiction — Registered"

                    ev_type = "OUT_OF_JURISDICTION" if not in_jur else "REGISTRATION"
                    wa_url_str, sms_url_str = "", ""
                    if "WhatsApp Acknowledgment" in ack_channels:
                        wa_d = dispatch_notification(ref_tid, ev_type, "WhatsApp", mob_val, msg_txt)
                        wa_url_str = wa_d["wa_url"]
                    if "Mobile SMS Acknowledgment" in ack_channels:
                        sms_d = dispatch_notification(ref_tid, ev_type, "SMS", mob_val, msg_txt)
                        sms_url_str = sms_d["sms_url"]

                    saved_ids.append(ref_tid)
                    extracted_names.append(name_val)
                    extracted_mobs.append(mob_val)
                    extracted_conns.append(conn_val)
                    ack_messages.append(msg_txt)
                    wa_links.append(wa_url_str)
                    sms_links.append(sms_url_str)
                    jurisdiction_notes.append(j_note)

                out["Saved_Ticket_ID"] = saved_ids
                out["Jurisdiction_Status"] = jurisdiction_notes
                out["Extracted_Consumer_Name"] = extracted_names
                out["Extracted_Mobile_No"] = extracted_mobs
                out["Extracted_Connection_No"] = extracted_conns
                out["Ack_Message"] = ack_messages
                if "WhatsApp Acknowledgment" in ack_channels:
                    out["WhatsApp_Ack_Link"] = wa_links
                if "Mobile SMS Acknowledgment" in ack_channels:
                    out["SMS_Ack_Link"] = sms_links

                st.session_state["processed"] = out
                st.success(f"Processed {len(out):,} complaints with WhatsApp & SMS acknowledgments generated.")

        except Exception as e:
            st.error(f"Could not read file: {e}")

    if "processed" in st.session_state:
        out = st.session_state["processed"]
        a, b, c, d, e_col = st.columns(5)
        a.metric("Complaints", len(out))
        b.metric("Emergency", (out.Priority == "EMERGENCY").sum())
        c.metric("Urgent", (out.Priority == "URGENT").sum())
        d.metric("Priority", (out.Priority == "PRIORITY").sum())
        e_col.metric("Out of Jurisdiction", (out.get("Jurisdiction_Status", pd.Series()) == "Out of Jurisdiction — Revert to Consumer").sum())

        st.subheader("Bulk WhatsApp & SMS Acknowledgment Quick-Dispatch")
        ack_preview_cols = [c for c in [
            "Saved_Ticket_ID", "Jurisdiction_Status", "Extracted_Consumer_Name",
            "Extracted_Mobile_No", "Division_ID", "WhatsApp_Ack_Link", "SMS_Ack_Link", "Ack_Message"
        ] if c in out.columns]
        st.dataframe(out[ack_preview_cols].head(50), use_container_width=True)

        st.subheader("Auto-assigned division & category breakdown")
        col_g1, col_g2 = st.columns(2)
        col_g1.bar_chart(out["Category"].value_counts())
        col_g2.bar_chart(out["Division_ID"].value_counts())
        st.dataframe(out.head(100), use_container_width=True)

        csv = out.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Download auto-assigned CSV (with WhatsApp & SMS Ack Links)", csv,
            "processed_kanpur_dehat_assigned.csv", "text/csv"
        )

def get_prepared_db():
    db = load_complaints()
    if not db.empty:
        db["SLA_Status"] = db.apply(lambda x: sla_state(x["created_at"], x["sla"], x["status"]), axis=1)
        db["SLA_Remaining"] = db.apply(lambda x: remaining_time(x["created_at"], x["sla"], x["status"]), axis=1)
    return db

# ==============================================================================
# ROLE 1: SUB-DIVISIONAL OFFICER (SDO) — HAPPINESS CODE MATCHING & TICKET CLOSURE
# ==============================================================================
if role_view == "Sub-Divisional Officer (SDO)":
    sdo_tab1, sdo_tab2 = st.tabs([
        "1. Subdivision Happiness Code Match & Ticket Closure",
        "2. Subdivision Consumer Complaint Intake",
    ])

    with sdo_tab1:
        st.subheader("Subdivision Desk — Match Generated Happiness Code & Close Tickets")
        db = get_prepared_db()
        if db.empty:
            st.info("No complaints saved yet.")
        else:
            sub_opts = ["ALL SUBDIVISIONS"] + sorted([x for x in db["subdivision_id"].dropna().unique().tolist() if str(x).strip()])
            sel_sub = st.selectbox("Filter by Subdivision", sub_opts, key="sdo_sub_filter")
            sub_db = db if sel_sub == "ALL SUBDIVISIONS" else db[db["subdivision_id"] == sel_sub]

            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Subdivision Tickets", len(sub_db))
            s2.metric("Pending Action", sub_db["status"].isin(["Open", "Assigned", "In Progress"]).sum())
            s3.metric("Field Done (Code Collected)", (sub_db["status"] == "Field Resolved - Pending SDO Closure").sum())
            s4.metric("Closed by SDO", (sub_db["status"] == "Closed").sum())

            sdo_cols = [c for c in [
                "ticket_id", "created_at", "division_id", "subdivision_id", "je_id",
                "location", "category", "priority", "maintenance_staff",
                "sla", "SLA_Remaining", "SLA_Status", "status",
                "closure_gps_lat", "closure_gps_lon", "closure_photo_name",
                "customer_mobile", "issued_happiness_code", "happiness_code", "happiness_verified"
            ] if c in sub_db.columns]
            st.dataframe(sub_db[sdo_cols].head(150), use_container_width=True)

            st.subheader("SDO Verification: Match Generated Happiness Code & Close Ticket")
            selected = st.selectbox("Select Ticket ID to verify & close", sub_db["ticket_id"].tolist(), key="sdo_ticket_sel")
            current = sub_db.loc[sub_db["ticket_id"] == selected].iloc[0]

            generated_hc = str(current.get("issued_happiness_code") or "").strip() or generate_happiness_code(selected)
            collected_hc_stored = str(current.get("happiness_code") or "").strip()
            ack_mobile = str(current.get("customer_mobile") or current.get("happiness_mobile") or "Registered Complaint Mobile")

            st.info(
                f"Ticket ID: `{selected}` | Consumer Mobile: `{ack_mobile}` | "
                f"**System-Generated Happiness Code:** `{generated_hc}` | "
                f"**Code Collected by Field Staff:** `{collected_hc_stored or 'Not yet submitted'}`"
            )

            c_left, c_right = st.columns(2)
            new_je = c_left.text_input("Assigned JE ID", value=str(current.get("je_id", "") or ""), key="sdo_je_id")
            new_gang = c_right.text_input("Maintenance / Lineman Gang", value=str(current.get("maintenance_staff", "") or ""), key="sdo_gang")

            closure_note = st.text_area("SDO Closure / Verification Note", value=str(current.get("resolution_note", "") or ""), key="sdo_closure_note")
            photo = st.file_uploader("Upload or Replace Geotagged Field Photo (JPG/PNG)", type=["jpg", "jpeg", "png"], key="sdo_closure_photo")
            g1, g2, g3 = st.columns(3)
            lat = g1.text_input("GPS latitude", value=str(current.get("closure_gps_lat", "") or ""), key="sdo_gps_lat")
            lon = g2.text_input("GPS longitude", value=str(current.get("closure_gps_lon", "") or ""), key="sdo_gps_lon")
            entered_customer_hc = g3.text_input(
                "Customer Happiness Code (Collected from Satisfied Customer)",
                value=collected_hc_stored,
                max_chars=6,
                key="sdo_entered_hc",
            )
            gps_note = st.text_input("GPS / site landmark note (optional)", value=str(current.get("closure_gps_note", "") or ""), key="sdo_gps_note")

            existing_photo_bytes = current.get("closure_photo")
            existing_photo_name = str(current.get("closure_photo_name") or "").strip()
            has_any_photo = bool(photo is not None or (existing_photo_bytes is not None and existing_photo_name))

            hc_clean = entered_customer_hc.strip()
            hc_valid = hc_clean.isdigit() and 4 <= len(hc_clean) <= 6
            hc_matches = (hc_clean == generated_hc)
            can_close = bool(has_any_photo and lat.strip() and lon.strip() and closure_note.strip() and hc_valid and hc_matches)

            if hc_clean and hc_valid and not hc_matches:
                st.error(f"Happiness Code mismatch! Customer code `{hc_clean}` does not match system-generated code `{generated_hc}`.")
            elif hc_clean and hc_valid and hc_matches:
                st.success(f"Happiness Code `{hc_clean}` matches system-generated code `{generated_hc}`.")

            b_s1, b_s2 = st.columns(2)
            if b_s1.button("Save JE / Gang Re-Assignment", key="sdo_reassign_btn"):
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with sqlite3.connect(DB_FILE) as con:
                    con.execute("""
                        UPDATE complaints SET je_id=?, maintenance_staff=?, resolution_note=?, updated_at=?
                        WHERE ticket_id=?
                    """, (new_je, new_gang, closure_note, now, selected))
                st.success(f"Updated assignment for {selected} -> JE `{new_je}`, Gang `{new_gang}`.")

            if b_s2.button("SDO Match Code & Close Ticket", type="primary", disabled=not can_close, key="sdo_close_btn"):
                try:
                    lat_f, lon_f = float(lat), float(lon)
                    if not (-90 <= lat_f <= 90 and -180 <= lon_f <= 180):
                        raise ValueError("Coordinates out of range")
                    p_name = photo.name if photo is not None else existing_photo_name
                    p_bytes = photo.getvalue() if photo is not None else existing_photo_bytes
                    close_ticket_with_photo(
                        selected, closure_note, p_name, p_bytes,
                        str(lat_f), str(lon_f), gps_note,
                        happiness_code=hc_clean, happiness_verified="VERIFIED_BY_SDO"
                    )
                    close_msg = build_ack_message(
                        selected, "CLOSURE", str(current.get("category", "")), str(current.get("priority", "")),
                        str(current.get("sla", "")), str(current.get("division_id", "")), str(current.get("responsible_officer", "")),
                        happiness_code_val=hc_clean
                    )
                    c_wa = dispatch_notification(selected, "CLOSURE", "WhatsApp", ack_mobile, close_msg)
                    c_sms = dispatch_notification(selected, "CLOSURE", "SMS", ack_mobile, close_msg)
                    st.session_state["last_closure_dispatch"] = {"wa": c_wa, "sms": c_sms}
                    st.success(f"Ticket {selected} closed by SDO after Happiness Code match (`{hc_clean}`), photo ({p_name}), and GPS ({lat_f}, {lon_f}).")
                except ValueError as ve:
                    st.error(str(ve))

            if existing_photo_bytes is not None:
                st.markdown(
                    f"**Stored Field Evidence:** Lat `{current.get('closure_gps_lat')}`, Lon `{current.get('closure_gps_lon')}` | "
                    f"Photo: `{existing_photo_name}` | Generated Code: `{generated_hc}` | "
                    f"Customer Code: `{current.get('happiness_code') or 'N/A'}` (`{current.get('happiness_verified') or 'NO'}`)"
                )
                st.image(existing_photo_bytes, caption=f"Field evidence for {selected}", width=360)

            if "last_closure_dispatch" in st.session_state:
                c_disp = st.session_state["last_closure_dispatch"]
                st.markdown("**Closure Acknowledgment Ready:**")
                cl1, cl2 = st.columns(2)
                cl1.link_button("📲 Send Closure WhatsApp Notice", c_disp["wa"]["wa_url"], use_container_width=True)
                cl2.link_button("✉️ Send Closure SMS Notice", c_disp["sms"]["sms_url"], use_container_width=True)

    with sdo_tab2:
        render_live_intake_panel("Sub-Divisional Officer (SDO)")

# ==============================================================================
# ROLE 2: MAINTENANCE STAFF — FIELD WORK & COLLECT HAPPINESS CODE FROM CUSTOMER
# ==============================================================================
elif role_view == "Maintenance Staff":
    st.subheader("🛠️ Lineman Gang / Maintenance Staff — Field Work & Customer Happiness Code Collection")
    db = get_prepared_db()
    if db.empty:
        st.info("No field tasks assigned yet.")
    else:
        active_tasks = db[db["status"] != "Closed"]
        m_a, m_b, m_c = st.columns(3)
        m_a.metric("Pending Field Repairs", len(active_tasks))
        m_b.metric("Emergency / Urgent Tasks", active_tasks["priority"].isin(["EMERGENCY", "URGENT"]).sum())
        m_c.metric("Submitted for SDO Closure", (db["status"] == "Field Resolved - Pending SDO Closure").sum())

        clean_staff_db = sanitize_df_for_role(db, role_view)
        staff_cols = [c for c in [
            "ticket_id", "location", "category", "priority",
            "maintenance_staff", "suggested_action", "SLA_Remaining",
            "status", "happiness_code"
        ] if c in clean_staff_db.columns]
        st.dataframe(clean_staff_db[staff_cols].head(100), use_container_width=True)

        st.subheader("Complete Repair, Take Photo/GPS & Enter Happiness Code Given by Customer")
        selected = st.selectbox("Select Assigned Task Ticket ID", db["ticket_id"].tolist(), key="staff_ticket_sel")
        current = db.loc[db["ticket_id"] == selected].iloc[0]

        st.info(f"**Task Instruction:** {current.get('suggested_action', '')}")
        st.caption("Ask the satisfied consumer for their 4-digit Happiness Code after completing site work so the SDO can verify and close the ticket.")

        staff_note = st.text_input("Field Work Completed (e.g., DO fuse replaced / jumper tightened)", value=str(current.get("resolution_note", "") or ""), key="staff_note")
        staff_photo = st.file_uploader("Capture / Upload Site Photo (JPG/PNG)", type=["jpg", "jpeg", "png"], key="staff_photo")
        sg1, sg2, sg3 = st.columns(3)
        staff_lat = sg1.text_input("Site GPS Latitude", value=str(current.get("closure_gps_lat", "") or ""), key="staff_lat")
        staff_lon = sg2.text_input("Site GPS Longitude", value=str(current.get("closure_gps_lon", "") or ""), key="staff_lon")
        collected_hc = sg3.text_input(
            "Happiness Code Given by Customer",
            value=str(current.get("happiness_code", "") or ""),
            max_chars=6,
            key="staff_collected_hc",
        )

        hc_ok = collected_hc.strip().isdigit() and 4 <= len(collected_hc.strip()) <= 6
        can_staff_submit = bool(staff_photo and staff_lat.strip() and staff_lon.strip() and staff_note.strip() and hc_ok)

        if collected_hc.strip() and not hc_ok:
            st.warning("Enter the 4–6 digit Happiness Code collected from the customer.")

        if st.button("Submit Field Work, Photo, GPS & Customer Code to SDO", type="primary", disabled=not can_staff_submit, key="staff_submit_btn"):
            try:
                lat_f, lon_f = float(staff_lat), float(staff_lon)
                if not (-90 <= lat_f <= 90 and -180 <= lon_f <= 180):
                    raise ValueError("Coordinates out of range")
                save_field_work_with_collected_code(
                    selected, "Field Resolved - Pending SDO Closure", staff_note,
                    staff_photo.name, staff_photo.getvalue(), str(lat_f), str(lon_f),
                    "Collected Happiness Code from satisfied customer", collected_code=collected_hc.strip()
                )
                st.success(f"Submitted field work, photo, GPS, and customer Happiness Code `{collected_hc.strip()}` for {selected} to SDO.")
            except ValueError as ve:
                st.error(str(ve))

        if current.get("closure_photo") is not None:
            st.image(current["closure_photo"], caption=f"Site photo for {selected}", width=320)

# ==============================================================================
# ROLE 3: JUNIOR ENGINEER (JE) — SECTION FIELD OPERATIONS & CUSTOMER CODE ENTRY
# ==============================================================================
elif role_view == "Junior Engineer (JE)":
    st.subheader("Junior Engineer (JE) — Section Field Operations Queue")
    db = get_prepared_db()
    if db.empty:
        st.info("No complaints assigned yet.")
    else:
        je_opts = ["ALL SECTIONS (JE)"] + sorted([x for x in db["je_id"].dropna().unique().tolist() if str(x).strip()])
        sel_je = st.selectbox("Filter by Section / JE ID", je_opts, key="je_filter")
        je_db = db if sel_je == "ALL SECTIONS (JE)" else db[db["je_id"] == sel_je]

        j1, j2, j3 = st.columns(3)
        j1.metric("Section Tickets", len(je_db))
        j2.metric("Active Field Work", je_db["status"].isin(["Open", "Assigned", "In Progress"]).sum())
        j3.metric("Submitted to SDO / Closed", je_db["status"].isin(["Field Resolved - Pending SDO Closure", "Closed"]).sum())

        clean_je_db = sanitize_df_for_role(je_db, role_view)
        je_cols = [c for c in [
            "ticket_id", "created_at", "subdivision_id", "je_id",
            "location", "category", "priority", "maintenance_staff",
            "sla", "SLA_Remaining", "SLA_Status", "status",
            "closure_gps_lat", "closure_gps_lon", "closure_photo_name", "happiness_code"
        ] if c in clean_je_db.columns]
        st.dataframe(clean_je_db[je_cols].head(150), use_container_width=True)

        st.subheader("Submit Field Rectification, GPS Evidence & Customer Happiness Code (For SDO Closure)")
        selected = st.selectbox("Select Section Ticket ID", je_db["ticket_id"].tolist(), key="je_ticket_sel")
        current = je_db.loc[je_db["ticket_id"] == selected].iloc[0]

        st.warning("As Junior Engineer (JE), you log field work, geotagged GPS photo evidence, and the Happiness Code given by the satisfied customer. The SDO matches the code and closes the ticket; the EE reviews all work.")
        je_stage = st.selectbox("Field Status", ["In Progress", "Field Resolved - Pending SDO Closure"], key="je_stage")
        je_note = st.text_area("JE Technical Rectification Note", value=str(current.get("resolution_note", "") or ""), key="je_note")
        je_photo = st.file_uploader("Upload Field Geotagged Photo (JPG/PNG)", type=["jpg", "jpeg", "png"], key="je_photo")
        jg1, jg2, jg3, jg4 = st.columns(4)
        je_lat = jg1.text_input("GPS latitude", value=str(current.get("closure_gps_lat", "") or ""), key="je_lat")
        je_lon = jg2.text_input("GPS longitude", value=str(current.get("closure_gps_lon", "") or ""), key="je_lon")
        je_hc = jg3.text_input("Customer Happiness Code", value=str(current.get("happiness_code", "") or ""), max_chars=6, key="je_hc")
        je_gps_note = jg4.text_input("Pole / DTR Landmark", value=str(current.get("closure_gps_note", "") or ""), key="je_gps_note")

        hc_je_ok = (not je_hc.strip()) or (je_hc.strip().isdigit() and 4 <= len(je_hc.strip()) <= 6)
        can_submit_je = bool(je_photo and je_lat.strip() and je_lon.strip() and je_note.strip() and hc_je_ok)
        if st.button("Upload Field Evidence & Forward to SDO", type="primary", disabled=not can_submit_je, key="je_submit_btn"):
            try:
                lat_f, lon_f = float(je_lat), float(je_lon)
                if not (-90 <= lat_f <= 90 and -180 <= lon_f <= 180):
                    raise ValueError("Coordinates out of range")
                save_field_work_with_collected_code(
                    selected, je_stage, je_note, je_photo.name, je_photo.getvalue(),
                    str(lat_f), str(lon_f), je_gps_note, collected_code=je_hc.strip()
                )
                st.success(f"Field evidence updated for {selected} (`{je_stage}`). Ready for SDO Happiness Code match & closure.")
            except ValueError as ve:
                st.error(str(ve))

        if current.get("closure_photo") is not None:
            st.image(current["closure_photo"], caption=f"Uploaded field evidence for {selected}", width=340)

# ==============================================================================
# ROLE 4: EXECUTIVE ENGINEER (EE) — FULL DIVISION AUDIT & WORK REVIEW CONSOLE
# ==============================================================================
else:
    ee_tab1, ee_tab2, ee_tab3 = st.tabs([
        "1. Division Work Audit, Code Match & GPS Review",
        "2. Live Complaint & Auto-Assignment",
        "3. Bulk Excel/CSV Processing & Notification Logs",
    ])

    with ee_tab1:
        st.subheader("Executive Engineer (EE) — Complete Division Work Audit & Review")
        db = get_prepared_db()
        if db.empty:
            st.info("No complaints saved yet.")
        else:
            div_opts = ["ALL DIVISIONS"] + sorted([x for x in db["division_id"].dropna().unique().tolist() if str(x).strip()])
            sel_div = st.selectbox("Filter by Division", div_opts, key="ee_div_filter")
            view_db = db if sel_div == "ALL DIVISIONS" else db[db["division_id"] == sel_div]

            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Total Division Tickets", len(view_db))
            m2.metric("Open / Assigned", view_db["status"].isin(["Open", "Assigned", "In Progress"]).sum())
            m3.metric("Pending SDO Closure", (view_db["status"] == "Field Resolved - Pending SDO Closure").sum())
            m4.metric("Closed by SDO", (view_db["status"] == "Closed").sum())
            m5.metric("SLA Breached", (view_db["SLA_Status"] == "SLA Breached").sum())

            ee_cols = [c for c in [
                "ticket_id", "created_at", "division_id", "subdivision_id", "je_id",
                "location", "category", "priority", "maintenance_staff",
                "sla", "SLA_Remaining", "SLA_Status", "status",
                "closure_gps_lat", "closure_gps_lon", "closure_photo_name",
                "customer_mobile", "issued_happiness_code", "happiness_code", "happiness_verified"
            ] if c in view_db.columns]
            st.dataframe(view_db[ee_cols].head(150), use_container_width=True)

            st.subheader("Inspect Ticket Work Evidence, Happiness Code Match & EE Audit Sign-Off")
            selected = st.selectbox("Select Ticket ID to audit", view_db["ticket_id"].tolist(), key="ee_audit_sel")
            current = view_db.loc[view_db["ticket_id"] == selected].iloc[0]

            gen_hc = str(current.get("issued_happiness_code") or "").strip() or generate_happiness_code(selected)
            cust_hc = str(current.get("happiness_code") or "").strip()
            match_label = "MATCHED" if (cust_hc and cust_hc == gen_hc) else ("MISMATCH" if cust_hc else "PENDING")

            st.info(
                f"Ticket `{selected}` | Status: `{current.get('status')}` | "
                f"Generated Code: `{gen_hc}` | Customer-Collected Code: `{cust_hc or 'N/A'}` | "
                f"Match Status: `{match_label}` (`{current.get('happiness_verified') or 'NO'}`)"
            )
            st.markdown(f"**Field / Closure Note:** {current.get('resolution_note') or 'None'}")

            audit_remark = st.text_input("EE Audit / Quality Review Remark", value="", key="ee_audit_remark")
            if st.button("Log EE Work Audit Review", type="primary", key="ee_audit_btn"):
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                prev_note = str(current.get("resolution_note") or "")
                combined_note = f"{prev_note} | [EE Audit ({now})]: {audit_remark}".strip(" |")
                with sqlite3.connect(DB_FILE) as con:
                    con.execute("UPDATE complaints SET resolution_note=?, updated_at=? WHERE ticket_id=?", (combined_note, now, selected))
                st.success(f"Executive Engineer audit review recorded for ticket {selected}.")

            if current.get("closure_photo") is not None:
                st.markdown(
                    f"**Stored Field Evidence:** Lat `{current.get('closure_gps_lat')}`, Lon `{current.get('closure_gps_lon')}` | "
                    f"Photo: `{current.get('closure_photo_name')}`"
                )
                st.image(current["closure_photo"], caption=f"Field & closure photo for {selected}", width=360)

    with ee_tab2:
        render_live_intake_panel("Executive Engineer (EE)")

    with ee_tab3:
        render_bulk_panel()
        st.subheader("SMS & WhatsApp Acknowledgment Dispatch Audit Log")
        n_logs = load_notification_logs()
        if n_logs.empty:
            st.info("No SMS/WhatsApp acknowledgments dispatched yet.")
        else:
            st.dataframe(n_logs, use_container_width=True)


st.markdown(
    """
    <div class="dvvnl-footer">
        <div><strong>DVVNL AI/NLP Complaint Resolution Portal</strong> • EDC Kanpur Dehat (UPPCL)</div>
        <div>TF-IDF + Logistic Regression NLP • Geotagged GPS & Happiness Code Verified Closure</div>
    </div>
    """,
    unsafe_allow_html=True,
)
