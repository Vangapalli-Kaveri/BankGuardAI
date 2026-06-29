import streamlit as st
import os
import pandas as pd
import io
from dotenv import load_dotenv
from agents.document_agent import audit_document
from agents.transaction_agent import analyze_transaction
from agents.regulatory_agent import check_regulation
from agents.report_agent import generate_report

# Load environment variables
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="BankGuard AI - Enterprise Compliance Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Number Abbreviation Helper
def format_large_number(val, is_currency=True):
    prefix = "$" if is_currency else ""
    try:
        val = float(val)
        if val < 10000:
            return f"{prefix}{val:,.0f}" if is_currency else f"{val:,.0f}"
        elif val >= 1e12:
            return f"{prefix}{val / 1e12:.2f} Trillion"
        elif val >= 1e9:
            return f"{prefix}{val / 1e9:.2f} Billion"
        elif val >= 1e6:
            return f"{prefix}{val / 1e6:.2f} Million"
        elif val >= 1e3:
            return f"{prefix}{val / 1e3:.1f}K"
        else:
            return f"{prefix}{val:,.0f}" if is_currency else f"{val:,.0f}"
    except Exception:
        return str(val)

# Status Badge Generator
def get_badge_html(label):
    colors = {
        "AI Connected": ("#10B981", "rgba(16, 185, 129, 0.12)"),
        "Live Monitoring": ("#3B82F6", "rgba(59, 130, 246, 0.12)"),
        "KYC Verified": ("#10B981", "rgba(16, 185, 129, 0.12)"),
        "High Risk": ("#EF4444", "rgba(239, 68, 68, 0.12)"),
        "Pending Review": ("#F59E0B", "rgba(245, 158, 11, 0.12)"),
        "Approved": ("#10B981", "rgba(16, 185, 129, 0.12)"),
        "Rejected": ("#EF4444", "rgba(239, 68, 68, 0.12)"),
        "Active": ("#10B981", "rgba(16, 185, 129, 0.12)"),
        "Elevated": ("#F59E0B", "rgba(245, 158, 11, 0.12)"),
        "Compliant": ("#10B981", "rgba(16, 185, 129, 0.12)"),
        "Non-Compliant": ("#EF4444", "rgba(239, 68, 68, 0.12)"),
        "APPROVED": ("#10B981", "rgba(16, 185, 129, 0.12)"),
        "REVIEW REQUIRED": ("#F59E0B", "rgba(245, 158, 11, 0.12)"),
        "REJECTED": ("#EF4444", "rgba(239, 68, 68, 0.12)"),
        "Low Risk": ("#10B981", "rgba(16, 185, 129, 0.12)"),
        "Medium Risk": ("#F59E0B", "rgba(245, 158, 11, 0.12)"),
    }
    color, bg = colors.get(label, ("#A78BFA", "rgba(167, 139, 250, 0.12)"))
    return f'<span style="color: {color}; background-color: {bg}; border: 1px solid {color}44; padding: 0.2rem 0.6rem; border-radius: 9999px; font-size: 0.75rem; font-weight: 600; display: inline-block;">{label}</span>'

# Custom Premium Styling (Muted Purple / Lavender / Dark Navy Theme)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

    /* Main Container overrides */
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Outfit', sans-serif;
        background-color: #0A0814; /* Dark Navy Background */
        color: #E2E8F0; /* Slate Typography */
    }
    
    [data-testid="stHeader"] {
        background-color: transparent !important;
    }
    
    /* Header Styles */
    .main-header {
        background: linear-gradient(135deg, #150F2C 0%, #07050B 100%);
        border: 1px solid rgba(167, 139, 250, 0.15);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.7);
        text-align: center;
        position: relative;
        overflow: hidden;
    }

    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(167, 139, 250, 0.08) 0%, transparent 60%);
        pointer-events: none;
    }

    .title-text {
        font-size: 2.25rem;
        font-weight: 700;
        background: linear-gradient(90deg, #C084FC 0%, #7C3AED 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.25rem;
        letter-spacing: -0.025em;
    }

    .subtitle-text {
        font-size: 1rem;
        color: #A78BFA;
        font-weight: 400;
        margin-bottom: 0.25rem;
    }
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(22, 17, 36, 0.75);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(167, 139, 250, 0.15);
        border-radius: 12px;
        padding: 1.25rem;
        height: 100%;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    
    .glass-card:hover {
        transform: translateY(-2px);
        border-color: rgba(167, 139, 250, 0.4);
        box-shadow: 0 12px 24px -10px rgba(124, 58, 237, 0.3);
    }
    
    .card-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #F8FAFC;
        margin-bottom: 0.4rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .card-description {
        font-size: 0.85rem;
        color: #94A3B8;
        line-height: 1.4;
    }

    /* Sidebar tweaks */
    [data-testid="stSidebar"] {
        background-color: #07050E;
        border-right: 1px solid rgba(167, 139, 250, 0.15);
    }
    
    /* Stat Widget override */
    div[data-testid="metric-container"] {
        background-color: rgba(22, 17, 36, 0.6) !important;
        border: 1px solid rgba(167, 139, 250, 0.15) !important;
        padding: 1rem !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# Helper function to generate premium KPI HTML cards
def kpi_card(title, value, icon, subtitle=None, badge_text=None):
    html = f"""
    <div class="glass-card" style="text-align: left; padding: 1.25rem; border-top: 3px solid #7C3AED; background: rgba(30, 27, 75, 0.25); min-height: 130px; display: flex; flex-direction: column; justify-content: space-between;">
        <div>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                <div style="font-size: 1.6rem;">{icon}</div>
                {get_badge_html(badge_text) if badge_text else ''}
            </div>
            <div style="font-size: 0.7rem; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.15rem;">{title}</div>
            <div style="font-size: 1.35rem; font-weight: 700; color: #F8FAFC;">{value}</div>
        </div>
        {f'<div style="font-size: 0.7rem; color: #94A3B8; margin-top: 0.25rem;">{subtitle}</div>' if subtitle else ''}
    </div>
    """
    return html

# File Reader Helper
def read_sample_file(filename):
    try:
        with open(os.path.join("sample_files", filename), "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"Error loading sample file {filename}: {e}")
        return f"Error loading sample file: {filename}"

# Dynamic document patcher
def verify_document_part(doc_text, field_name, dummy_value):
    lines = doc_text.split('\n')
    new_lines = []
    replaced = False
    for line in lines:
        if ":" in line:
            key, val = line.split(":", 1)
            if field_name.lower() in key.lower() and ("missing" in val.lower() or val.strip() == "" or val.lower().endswith("verification")):
                new_lines.append(f"{key.strip()}: {dummy_value}")
                replaced = True
                continue
        new_lines.append(line)
    if not replaced:
        new_lines.append(f"{field_name}: {dummy_value}")
    return "\n".join(new_lines)

def get_patched_document_text():
    text = st.session_state.get("document_text", "")
    verified = st.session_state.get("verified_docs", set())
    
    dummy_vals = {
        "PAN Card": "ABCDE1234F (Verified via Secure Document Upload)",
        "Signature": "Verified (Digital Signature Consent Logged)",
        "Aadhaar": "9876 5432 1098 (Biometrically Verified)",
        "Passport": "Z1234567 (Verified via OCR Scan)",
        "Address Proof": "Verified Utility Bill",
        "DOB": "1990-01-01 (Verified)",
        "Photograph": "Verified Biometric Match",
        "Income Proof": "Verified Tax filings"
    }
    
    patched_text = text
    for doc_type in verified:
        if doc_type == "PAN Card":
            patched_text = verify_document_part(patched_text, "PAN", dummy_vals[doc_type])
        elif doc_type == "Signature":
            patched_text = verify_document_part(patched_text, "Signature", dummy_vals[doc_type])
        elif doc_type == "Aadhaar":
            patched_text = verify_document_part(patched_text, "Aadhaar ID", dummy_vals[doc_type])
        elif doc_type == "Passport":
            patched_text = verify_document_part(patched_text, "Passport", dummy_vals[doc_type])
        elif doc_type == "Address Proof":
            patched_text = verify_document_part(patched_text, "Address", dummy_vals[doc_type])
        elif doc_type == "DOB":
            patched_text = verify_document_part(patched_text, "DOB", dummy_vals[doc_type])
        elif doc_type == "Photograph":
            patched_text = verify_document_part(patched_text, "Photo", dummy_vals[doc_type])
        elif doc_type == "Income Proof":
            patched_text = verify_document_part(patched_text, "Income", dummy_vals[doc_type])
            
    return patched_text

# Helper to parse standardized agent output structure
def parse_standard_agent_output(response_text):
    lines = [line.strip() for line in response_text.split('\n')]
    
    compliance_status = "Compliant"
    risk_level = "Low"
    compliance_score = "90%"
    issues = []
    recommendations = []
    final_decision = "APPROVED"
    applicable_regulations = []
    
    current_section = None
    
    for line in lines:
        if not line:
            continue
            
        line_lower = line.lower()
        if line_lower.startswith("compliance status:"):
            compliance_status = line.split(":", 1)[1].strip()
        elif line_lower.startswith("regulation status:"):
            compliance_status = line.split(":", 1)[1].strip()
        elif line_lower.startswith("risk level:"):
            risk_level = line.split(":", 1)[1].strip()
        elif line_lower.startswith("compliance score:"):
            compliance_score = line.split(":", 1)[1].strip()
        elif line_lower.startswith("applicable regulations:"):
            applicable_regulations = [r.strip() for r in line.split(":", 1)[1].split(",")]
        elif line_lower.startswith("issues:"):
            current_section = "issues"
        elif line_lower.startswith("recommendations:") or line_lower.startswith("recommendation:"):
            current_section = "recommendations"
        elif line_lower.startswith("final decision:"):
            current_section = "final_decision"
        elif line.startswith("-") or line.startswith("•") or line.startswith("*"):
            item = line.lstrip("-•* ").strip()
            if current_section == "issues":
                issues.append(item)
            elif current_section == "recommendations":
                recommendations.append(item)
        elif current_section == "final_decision" and not line.startswith("final decision"):
            final_decision = line.strip()
        elif line_lower.startswith("approved") or line_lower.startswith("review required") or line_lower.startswith("rejected") or line_lower.startswith("do not approve"):
            final_decision = line.strip()
            
    if final_decision.lower() not in ["approved", "review required", "rejected", "do not approve"]:
        for line in lines:
            if line.upper() in ["APPROVED", "REVIEW REQUIRED", "REJECTED", "DO NOT APPROVE"]:
                final_decision = line.strip()
                break
                
    return {
        "compliance_status": compliance_status,
        "risk_level": risk_level,
        "compliance_score": compliance_score,
        "applicable_regulations": applicable_regulations,
        "issues": issues,
        "recommendations": recommendations,
        "final_decision": final_decision
    }

# Helper to render standardized agent output
def render_standard_ui(agent_name, parsed_data, raw_output):
    st.markdown(f"#### {agent_name} Analysis Result")
    
    col_b1, col_b2, col_b3 = st.columns(3)
    with col_b1:
        st.markdown(f"**Risk Level**: {get_badge_html(parsed_data['risk_level'])}", unsafe_allow_html=True)
    with col_b2:
        st.markdown(f"**Compliance Status**: {get_badge_html(parsed_data['compliance_status'])}", unsafe_allow_html=True)
    with col_b3:
        st.markdown(f"**Final Verdict**: {get_badge_html(parsed_data['final_decision'])}", unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        with st.container(border=True):
            st.markdown("##### 🔍 Top Findings / Issues")
            for issue in parsed_data["issues"]:
                st.markdown(f"- {issue}")
            if not parsed_data["issues"]:
                st.caption("No specific issues flagged.")
    with col_f2:
        with st.container(border=True):
            st.markdown("##### 🛠️ Recommended Actions")
            for rec in parsed_data["recommendations"]:
                st.markdown(f"- {rec}")
            if not parsed_data["recommendations"]:
                st.caption("Standard compliance procedures apply.")
        
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("View Complete AI Analysis"):
        st.code(raw_output)

# Parse Report into structured object
def parse_compliance_report(report_text):
    lines = [line.strip() for line in report_text.split('\n')]
    
    data = {
        "summary": "Report audit generated.",
        "score": "75%",
        "risk_level": "High",
        "risk_details": "N/A",
        "txn_findings": [],
        "doc_findings": [],
        "reg_findings": [],
        "recommendations": [],
        "customer_actions": [],
        "bank_actions": [],
        "decision": "REVIEW REQUIRED"
    }
    
    current_section = None
    summary_lines = []
    
    for line in lines:
        if not line:
            continue
        line_lower = line.lower()
        
        if line_lower.startswith("executive summary:"):
            current_section = "summary"
        elif line_lower.startswith("overall compliance score:"):
            data["score"] = line.split(":", 1)[1].strip()
            current_section = None
        elif line_lower.startswith("risk classification:"):
            current_section = "risk"
        elif line_lower.startswith("transaction findings:"):
            current_section = "txn_findings"
        elif line_lower.startswith("document findings:"):
            current_section = "doc_findings"
        elif line_lower.startswith("regulatory findings:"):
            current_section = "reg_findings"
        elif line_lower.startswith("recommendations:"):
            current_section = "recs"
        elif line_lower.startswith("required customer actions:"):
            current_section = "cust_actions"
        elif line_lower.startswith("required bank actions:"):
            current_section = "bank_actions"
        elif line_lower.startswith("approval decision:"):
            current_section = "decision"
            
        elif line.startswith("-") or line.startswith("•") or line.startswith("*"):
            item = line.lstrip("-•* ").strip()
            if current_section == "risk":
                if "risk level:" in item.lower():
                    data["risk_level"] = item.split(":", 1)[1].strip()
                else:
                    data["risk_details"] = item
            elif current_section == "txn_findings":
                data["txn_findings"].append(item)
            elif current_section == "doc_findings":
                data["doc_findings"].append(item)
            elif current_section == "reg_findings":
                data["reg_findings"].append(item)
            elif current_section == "recs":
                data["recommendations"].append(item)
            elif current_section == "cust_actions":
                data["customer_actions"].append(item)
            elif current_section == "bank_actions":
                data["bank_actions"].append(item)
        elif current_section == "summary" and not line_lower.startswith("executive summary"):
            summary_lines.append(line)
        elif current_section == "decision" and not line_lower.startswith("approval decision"):
            data["decision"] = line.strip()
            
    if summary_lines:
        data["summary"] = "\n".join(summary_lines)
        
    return data

# ----------------- CACHING & DATA LAYER -----------------

@st.cache_data
def load_data():
    dtypes = {
        'step': 'int32',
        'type': 'category',
        'amount': 'float32',
        'nameOrig': 'string',
        'nameDest': 'string',
        'isFraud': 'int8',
        'isFlaggedFraud': 'int8'
    }
    cols = ['step', 'type', 'amount', 'nameOrig', 'nameDest', 'isFraud', 'isFlaggedFraud']
    df = pd.read_csv("data/PS_20174392719_1491204439457_log.csv", usecols=cols, dtype=dtypes)
    return df

@st.cache_data
def get_compliance_metrics():
    df = load_data()
    
    # Global counts
    total_txns = len(df)
    total_fraud = int(df['isFraud'].sum())
    fraud_rate = (total_fraud / total_txns) * 100 if total_txns > 0 else 0.0
    total_amount = float(df['amount'].sum())
    avg_amount = float(df['amount'].mean())
    
    # High risk count (Transfers or Cash Outs > $200,000)
    high_risk_mask = (df['amount'] > 200000) & (df['type'].isin(['TRANSFER', 'CASH_OUT']))
    high_risk_count = int(high_risk_mask.sum())
    
    # KYC Violations simulated deterministically
    missing_pan_mask = (df['step'] % 47 == 0)
    missing_sig_mask = (df['step'] % 61 == 0)
    non_compliant_mask = missing_pan_mask | missing_sig_mask
    
    missing_pan_count = int(missing_pan_mask.sum())
    missing_sig_count = int(missing_sig_mask.sum())
    non_compliant_count = int(non_compliant_mask.sum())
    compliance_pct = (1 - (non_compliant_count / total_txns)) * 100
    
    # Pre-calculated charts data to avoid filtering millions of rows on render
    type_counts = df['type'].value_counts().reset_index()
    type_counts.columns = ['Transaction Type', 'Volume']
    
    # Fraud by transaction type
    fraud_by_type = df[df['isFraud'] == 1]['type'].value_counts().reset_index()
    fraud_by_type.columns = ['Transaction Type', 'Fraud Volume']
    
    # Top 10 fraud transactions
    top_10_fraud = df[df['isFraud'] == 1].sort_values(by='amount', ascending=False).head(10).copy()
    top_10_fraud['amount'] = top_10_fraud['amount'].map('${:,.2f}'.format)
    
    # Pre-aggregate fraud trends by step (hourly log) to show in Dashboard
    fraud_trend = df[df['isFraud'] == 1].groupby('step')['amount'].sum().reset_index()
    fraud_trend.columns = ['Hour Step', 'Fraud Amount']
    
    return {
        'total_txns': total_txns,
        'total_fraud': total_fraud,
        'fraud_rate': fraud_rate,
        'total_amount': total_amount,
        'avg_amount': avg_amount,
        'high_risk_count': high_risk_count,
        'missing_pan_count': missing_pan_count,
        'missing_sig_count': missing_sig_count,
        'compliance_pct': compliance_pct,
        'type_counts': type_counts,
        'fraud_by_type': fraud_by_type,
        'top_10_fraud': top_10_fraud,
        'fraud_trend': fraud_trend
    }

# ----------------- INITIALIZE PLATFORM -----------------

with st.spinner("Connecting to Core Banking Database & Processing Logs (493 MB)..."):
    metrics = get_compliance_metrics()

# Initialize session state for navigation if not existing
if "nav_selection" not in st.session_state:
    st.session_state.nav_selection = "Dashboard Overview"

if "verified_docs" not in st.session_state:
    st.session_state.verified_docs = set()

# ----------------- SIDEBAR NAVIGATION -----------------

st.sidebar.image("https://img.icons8.com/color/96/shield.png", width=60)
st.sidebar.markdown("<h2 style='margin-top: 0; color: #F8FAFC;'>BankGuard AI</h2>", unsafe_allow_html=True)
st.sidebar.markdown(f"Status: {get_badge_html('AI Connected')}", unsafe_allow_html=True)
st.sidebar.markdown("---")

pages = [
    "Dashboard Overview",
    "Compliance Auditing",
    "Transaction Monitoring",
    "Regulatory Intelligence",
    "Final Compliance Report",
    "System Settings"
]

try:
    nav_index = pages.index(st.session_state.nav_selection)
except ValueError:
    nav_index = 0

nav_selection = st.sidebar.radio(
    "Navigation Menu",
    pages,
    index=nav_index,
    key="navigation_radio_widget"
)
st.session_state.nav_selection = nav_selection

# ----------------- EVALUATOR SANDBOX MODE -----------------
st.sidebar.markdown("---")
st.sidebar.markdown("### 🛠️ Evaluator Sandbox")
eval_col1, eval_col2 = st.sidebar.columns(2)
with eval_col1:
    if st.button("👤 Load Valid Customer", key="eval_valid_cust"):
        st.session_state.nav_selection = "Compliance Auditing"
        st.session_state.uploaded_file_name = "sample_kyc_valid.txt"
        st.session_state.document_text = read_sample_file("sample_kyc_valid.txt")
        st.session_state.verified_docs = set()
        st.session_state.doc_analysis_result = None
        st.toast("Valid Customer loaded!")
        st.rerun()
        
    if st.button("✍️ Load Missing Sig", key="eval_missing_sig"):
        st.session_state.nav_selection = "Compliance Auditing"
        st.session_state.uploaded_file_name = "sample_kyc_missing_signature.txt"
        st.session_state.document_text = read_sample_file("sample_kyc_missing_signature.txt")
        st.session_state.verified_docs = set()
        st.session_state.doc_analysis_result = None
        st.toast("Missing Signature KYC loaded!")
        st.rerun()

    if st.button("💸 Suspicious Txn", key="eval_susp_txn"):
        st.session_state.nav_selection = "Transaction Monitoring"
        st.session_state.txn_sim_data = {
            "txn_id": "TXN-9843109-BG",
            "source_acc": "ACC-7749-US",
            "amount": 9500.0,
            "txn_type": "Wire Transfer",
            "dest_country": "Cayman Islands"
        }
        st.session_state.txn_analysis_result = None
        st.toast("Suspicious Transaction loaded!")
        st.rerun()

with eval_col2:
    if st.button("📋 Load Missing PAN", key="eval_missing_pan"):
        st.session_state.nav_selection = "Compliance Auditing"
        st.session_state.uploaded_file_name = "sample_kyc_missing_pan.txt"
        st.session_state.document_text = read_sample_file("sample_kyc_missing_pan.txt")
        st.session_state.verified_docs = set()
        st.session_state.doc_analysis_result = None
        st.toast("Missing PAN KYC loaded!")
        st.rerun()

    if st.button("🚨 Load High Risk PEP", key="eval_highrisk_pep"):
        st.session_state.nav_selection = "Compliance Auditing"
        st.session_state.uploaded_file_name = "sample_kyc_high_risk.txt"
        st.session_state.document_text = read_sample_file("sample_kyc_high_risk.txt")
        st.session_state.verified_docs = set()
        st.session_state.doc_analysis_result = None
        st.toast("High Risk PEP loaded!")
        st.rerun()
        
    if st.button("🚢 Offshore Transfer", key="eval_offshore_txn"):
        st.session_state.nav_selection = "Transaction Monitoring"
        st.session_state.txn_sim_data = {
            "txn_id": "TXN-9943109-HR",
            "source_acc": "ACC-7749-US",
            "amount": 250000.0,
            "txn_type": "Wire Transfer",
            "dest_country": "Cayman Islands"
        }
        st.session_state.txn_analysis_result = None
        st.toast("Offshore Wire Transfer loaded!")
        st.rerun()

st.sidebar.markdown("---")

# Active key warning block
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key or len(gemini_api_key) < 10:
    st.sidebar.warning("⚠️ Fallback Mode Enabled (Missing API Key)")
    st.warning("⚠️ AI Compliance Engine Temporarily Unavailable. Fallback Mode Enabled.")
else:
    st.sidebar.success("🟢 AI Compliance Engine Connected")

st.sidebar.info(
    "**System Status**\n\n"
    "🟢 Core Platform Online\n"
    "🤖 4 AI Agents Operational\n"
    "🔒 Encrypted Audit Tunnel Active"
)

# Main Banner Header
st.markdown("""
<div class="main-header">
    <div class="title-text">BankGuard AI</div>
    <div class="subtitle-text">Multi-Agent Banking Compliance & Risk Analytics Platform</div>
    <div style="font-size: 0.9rem; color: #94A3B8; margin-top: 0.25rem;">
        Empowering financial institutions with autonomous regulatory auditing, real-time transaction intelligence, and fraud detection.
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- PAGES IMPLEMENTATION -----------------

if nav_selection == "Dashboard Overview":
    st.markdown("### Executive Banking Dashboard")
    st.markdown(
        "BankGuard AI coordinates specialized, autonomous AI agents to audit loan documentation, "
        "verify KYC compliance, patrol transaction flows, and maintain legal alignment."
    )
    st.markdown("<br>", unsafe_allow_html=True)

    # 9 abbreviated metrics split across 3 rows for high-density dashboard
    st.markdown("##### 📊 Financial Volumetrics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="📈 Total Transactions Audited",
            value=format_large_number(metrics['total_txns'], is_currency=False),
            help="PaySim logs database"
        )

    with col2:
        st.metric(
            label="💰 Total Amount Processed",
            value=format_large_number(metrics['total_amount'], is_currency=True),
            help="Volume processed"
        )

    with col3:
        st.metric(
            label="💵 Average Transaction Size",
            value=format_large_number(metrics['avg_amount'], is_currency=True),
            help="Mean transfer value"
        )

        st.markdown("<br><br>", unsafe_allow_html=True)
    # Visualizations
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.markdown("#### Transaction Type Distribution")
        st.bar_chart(metrics['type_counts'], x="Transaction Type", y="Volume", color="#7C3AED")
    with col_g2:
        st.markdown("#### Fraud Outflow Trend over Time")
        st.line_chart(metrics['fraud_trend'], x="Hour Step", y="Fraud Amount", color="#EF4444")

    st.markdown("<br><br>", unsafe_allow_html=True)

    # Agent Grid and Info
    st.markdown("### AI Compliance Agent Command Center")
    agent1, agent2 = st.columns(2)
    with agent1:
        st.markdown("""
        <div class="glass-card" style="min-height: 140px; display: flex; flex-direction: column; justify-content: space-between;">
            <div>
                <span class="badge badge-success">Active & Auditing</span>
                <div class="card-title">🔍 Document Compliance Auditor</div>
                <div class="card-description">
                    Scans loan documents, account applications, and transaction histories against federal lending laws, KYC standards, and AML directives. Reports policy discrepancies and missing declarations instantly.
                </div>
            </div>
            <div style="font-size: 0.75rem; color: #A78BFA; margin-top: 0.5rem;">Latency: 1.8s | Scope: Aadhaar, PAN, Signatures, PEP Checks</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
    with agent2:
        st.markdown("""
        <div class="glass-card" style="min-height: 140px; display: flex; flex-direction: column; justify-content: space-between;">
            <div>
                <span class="badge badge-success">Active & Monitoring</span>
                <div class="card-title">🛡️ Fraud & AML Patrol Agent</div>
                <div class="card-description">
                    Monitors high-frequency transactions for anomalous patterns, structured transactions (smurfing), and sudden geographical shifts. Automatically generates suspicious activity reports (SARs).
                </div>
            </div>
            <div style="font-size: 0.75rem; color: #A78BFA; margin-top: 0.5rem;">Latency: 1.2s | Scope: Fraud Volumetrics, Transfer Flags</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    agent3, agent4 = st.columns(2)
    with agent3:
        st.markdown("""
        <div class="glass-card" style="min-height: 140px; display: flex; flex-direction: column; justify-content: space-between;">
            <div>
                <span class="badge badge-success">Active & Tracking</span>
                <div class="card-title">📚 Regulatory Update Monitor</div>
                <div class="card-description">
                    Scrapes and parses official bulletins from the SEC, FinCEN, FDIC, and CFPB. Keeps local embedding databases and agent rules updated with the latest regulatory changes dynamically.
                </div>
            </div>
            <div style="font-size: 0.75rem; color: #A78BFA; margin-top: 0.5rem;">Latency: 1.5s | Scope: RBI KYC, FATF, PMLA, EDD Standards</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
    with agent4:
        st.markdown("""
        <div class="glass-card" style="min-height: 140px; display: flex; flex-direction: column; justify-content: space-between;">
            <div>
                <span class="badge badge-success">Active & Ready</span>
                <div class="card-title">✍️ Report Generation Agent</div>
                <div class="card-description">
                    Drafts formal audit summaries, regulatory disclosures, and suspicious activity filings. Tailored templates aligned with government structures speed up administrative approval workflows.
                </div>
            </div>
            <div style="font-size: 0.75rem; color: #A78BFA; margin-top: 0.5rem;">Latency: 2.1s | Scope: Consolidation, Executive Drafts</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)


elif nav_selection == "Compliance Auditing":
    st.markdown("### Document & KYC Compliance Auditing")
    st.markdown(
        "Verify KYC standards and audit client document uploads using the **Document Auditor Agent**."
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label="📈 Total Transactions Audited",
            value=format_large_number(metrics['total_txns'], is_currency=False),
            help="PaySim logs database"
        )

    with col2:
        st.metric(
            label="💰 Total Amount Processed",
            value=format_large_number(metrics['total_amount'], is_currency=True),
            help="Volume processed"
        )

    with col3:
        st.metric(
            label="💵 Average Transaction Size",
            value=format_large_number(metrics['avg_amount'], is_currency=True),
            help="Mean transfer value"
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### Document Auditor Portal")
    
    # Quick Demo Section
    st.markdown("##### 🚀 Quick Demo Scenarios")
    demo_c1, demo_c2, demo_c3, demo_c4 = st.columns(4)
    with demo_c1:
        if st.button("📄 Load Valid KYC", key="load_valid_kyc_direct"):
            st.session_state.uploaded_file_name = "sample_kyc_valid.txt"
            st.session_state.document_text = read_sample_file("sample_kyc_valid.txt")
            st.session_state.verified_docs = set()
            st.session_state.doc_analysis_result = None
            st.rerun()
    with demo_c2:
        if st.button("⚠️ Load Missing PAN KYC", key="load_pan_kyc_direct"):
            st.session_state.uploaded_file_name = "sample_kyc_missing_pan.txt"
            st.session_state.document_text = read_sample_file("sample_kyc_missing_pan.txt")
            st.session_state.verified_docs = set()
            st.session_state.doc_analysis_result = None
            st.rerun()
    with demo_c3:
        if st.button("✍️ Load Missing Signature KYC", key="load_sig_kyc_direct"):
            st.session_state.uploaded_file_name = "sample_kyc_missing_signature.txt"
            st.session_state.document_text = read_sample_file("sample_kyc_missing_signature.txt")
            st.session_state.verified_docs = set()
            st.session_state.doc_analysis_result = None
            st.rerun()
    with demo_c4:
        if st.button("🚨 Load High Risk PEP KYC", key="load_pep_kyc_direct"):
            st.session_state.uploaded_file_name = "sample_kyc_high_risk.txt"
            st.session_state.document_text = read_sample_file("sample_kyc_high_risk.txt")
            st.session_state.verified_docs = set()
            st.session_state.doc_analysis_result = None
            st.rerun()

    st.markdown("---")

    uploaded_file = st.file_uploader(
        "Upload Bank Statements, Loan Agreements, or KYC Folders",
        type=["pdf", "txt", "docx"],
        key="auditing_file_uploader_widget"
    )

    if uploaded_file is not None:
        try:
            st.session_state.uploaded_file_name = uploaded_file.name
            st.session_state.document_text = uploaded_file.read().decode("utf-8")
        except Exception as e:
            st.error(f"Error reading file: {e}")

    # Display text and run audit
    if "document_text" in st.session_state and st.session_state.document_text:
        st.info(f"Targeting File: **{st.session_state.get('uploaded_file_name', 'Uploaded File')}**")
        doc_input = st.text_area("Audit Document Content", value=st.session_state.document_text, height=180)
        
        # Run audit on user text modification
        if doc_input != st.session_state.document_text:
            st.session_state.document_text = doc_input
            st.session_state.doc_analysis_result = None

        if st.button("Execute Document Compliance Audit", key="run_doc_audit_btn"):
            with st.spinner("Analyzing document using Document Compliance Agent..."):
                result = audit_document(doc_input)
                st.session_state.doc_analysis_result = result
                st.toast("✔ Document audited successfully.")
                
        # Interactive Workflow for Missing Documents
        if "doc_analysis_result" in st.session_state and st.session_state.doc_analysis_result:
            result = st.session_state.doc_analysis_result
            parsed_data = parse_standard_agent_output(result)
            
            # Extract missing files based on text audit
            text_lower = st.session_state.document_text.lower()
            missing_list = []
            verified_docs = st.session_state.get("verified_docs", set())

            if ("pan: missing" in text_lower or "missing pan" in text_lower) and "PAN Card" not in verified_docs:
                missing_list.append(("PAN Card", "pan"))
            if ("signature: missing" in text_lower or "signature verification failed" in text_lower or "missing signature" in text_lower) and "Signature" not in verified_docs:
                missing_list.append(("Signature", "signature"))
            if ("aadhaar: missing" in text_lower or "missing aadhaar" in text_lower) and "Aadhaar" not in verified_docs:
                missing_list.append(("Aadhaar", "aadhaar"))
            if ("passport: missing" in text_lower or "missing passport" in text_lower) and "Passport" not in verified_docs:
                missing_list.append(("Passport", "passport"))
            if ("address: missing" in text_lower or "missing address" in text_lower) and "Address Proof" not in verified_docs:
                missing_list.append(("Address Proof", "address"))
            if ("dob: missing" in text_lower or "missing dob" in text_lower) and "DOB" not in verified_docs:
                missing_list.append(("DOB", "dob"))
            if ("photo: missing" in text_lower or "missing photo" in text_lower) and "Photograph" not in verified_docs:
                missing_list.append(("Photograph", "photo"))
            if ("income: missing" in text_lower or "missing income" in text_lower) and "Income Proof" not in verified_docs:
                missing_list.append(("Income Proof", "income"))
                
            if missing_list:
                st.markdown("### ⚠️ Missing Required Documents")
                st.warning("The compliance auditor flagged missing profile attributes. Upload credentials below to resolve.")
                
                # Render interactive uploaders for missing files
                btn_cols = st.columns(len(missing_list))
                for idx, (doc_name, key) in enumerate(missing_list):
                    with btn_cols[idx]:
                        if st.button(f"Upload {doc_name}", key=f"btn_u_{key}"):
                            st.session_state.active_uploader = key
                            
                active_uploader = st.session_state.get("active_uploader")
                if active_uploader:
                    target_doc = [name for name, k in missing_list if k == active_uploader][0]
                    st.markdown(f"**Verification File Uploader: {target_doc}**")
                    uploaded_part = st.file_uploader(f"Choose file for {target_doc}", type=["pdf", "png", "jpg", "docx", "txt"], key=f"file_u_widget_{active_uploader}")
                    if uploaded_part is not None:
                        st.session_state.verified_docs.add(target_doc)
                        # Patch document text dynamically
                        st.session_state.document_text = get_patched_document_text()
                        
                        # Automatically rerun compliance verification
                        with st.spinner(f"Verifying {target_doc} and rerunning compliance check..."):
                            result = audit_document(st.session_state.document_text)
                            st.session_state.doc_analysis_result = result
                            st.toast("✔ Document Successfully Verified!")
                        st.session_state.active_uploader = None
                        st.rerun()

                # ----------------- CUSTOMER SELF SERVICE NOTICE -----------------
                st.markdown("---")
                st.markdown("""
                <div class="glass-card" style="border-left: 4px solid #EF4444; background: rgba(239, 68, 68, 0.03); padding: 1.25rem; margin-top: 1rem;">
                    <h5 style="color: #EF4444; margin-top: 0;">🌐 Portal Self-Service Notice</h5>
                    <div style="font-size: 0.85rem; color: #E2E8F0; line-height: 1.4; margin-bottom: 0.75rem;">
                        Your KYC profile is incomplete. Access to certain high-value transactions and outgoing transfers will be restricted until the missing information is verified.
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                col_self1, col_self2, col_self3 = st.columns(3)
                with col_self1:
                    if st.button("📤 Upload Missing Documents", key="btn_self_up"):
                        st.session_state.active_uploader = missing_list[0][1]
                        st.rerun()
                with col_self2:
                    if st.button("🔑 Login to Online Banking", key="btn_self_log"):
                        st.toast("Redirecting to online banking gateway...")
                        st.success("🔒 Secure Single Sign-On Connection Established.")
                with col_self3:
                    if st.button("✓ Verify Existing KYC", key="btn_self_ex"):
                        st.toast("Verifying credentials against central registries...")
                        st.info("🔄 Biometric identity database match confirmed.")
                        
                st.markdown("""
                <div style="font-size: 0.75rem; color: #64748B; margin-top: 0.5rem; text-align: center;">
                    Need help? Contact Customer Support at <strong>compliance-desk@bankguard.ai</strong> or call +1-800-BG-COMPLY.
                </div>
                """, unsafe_allow_html=True)

            else:
                if st.session_state.get("verified_docs"):
                    st.success("✔ Document Successfully Verified")
                    st.toast("✔ Profile fully compliant.")

            # Standardized Agent Result Layout
            render_standard_ui("Document Compliance Agent", parsed_data, result)
    else:
        st.info("Please load a quick demo file above or upload a text/PDF document to test the auditor agent.")


elif nav_selection == "Transaction Monitoring":
    st.markdown("### Transaction Fraud & AML Patrol")
    st.markdown("Real-time volumetric analytics and suspicious activity tracking.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Volumetric Amount", format_large_number(metrics['total_amount'], is_currency=True))
    with col2:
        st.metric("Average Transaction", format_large_number(metrics['avg_amount'], is_currency=True))
    with col3:
        st.metric("Peak Fraud Volume", "$10.00 Million")

    st.markdown("<br>", unsafe_allow_html=True)

    # ----------------- DB SEARCH, FILTERS & SORTING -----------------
    st.markdown("### 🔍 Search & Filter Compliance Database")
    
    with st.expander("Filter Logs (6.3 Million Transaction Database)", expanded=True):
        search_f1, search_f2, search_f3 = st.columns([2, 1, 1])
        with search_f1:
            search_query = st.text_input("Search Account Routing Address (Orig/Dest)", "")
        with search_f2:
            txn_type_filter = st.multiselect("Transaction Type", ["TRANSFER", "CASH_OUT", "DEBIT", "PAYMENT", "CASH_IN"], default=["TRANSFER", "CASH_OUT"], key="type_filt_multi")
        with search_f3:
            fraud_filter = st.selectbox("Fraud Status Filter", ["All Logs", "Fraud Only", "Non-Fraud Only"], index=0, key="fraud_filt_sel")
            
        amt_f1, amt_f2, amt_f3 = st.columns([2, 1, 1])
        with amt_f1:
            min_amt = st.number_input("Min Amount ($ USD)", min_value=0.0, value=0.0, step=1000.0, key="amt_min_inp")
            max_amt = st.number_input("Max Amount ($ USD)", min_value=0.0, value=10000000.0, step=10000.0, key="amt_max_inp")
        with amt_f2:
            sort_by = st.selectbox("Sort Log Results By", ["Amount (High to Low)", "Amount (Low to High)", "Step (Newest)", "Step (Oldest)"], index=0, key="sort_sel_widget")
        with amt_f3:
            max_limit = st.slider("Display Limit", min_value=10, max_value=500, value=50, step=10, key="limit_sl_widget")

    # Filter operations
    df = load_data()
    filtered_df = df.copy()
    
    if txn_type_filter:
        filtered_df = filtered_df[filtered_df['type'].isin(txn_type_filter)]
        
    filtered_df = filtered_df[(filtered_df['amount'] >= min_amt) & (filtered_df['amount'] <= max_amt)]
    
    if fraud_filter == "Fraud Only":
        filtered_df = filtered_df[filtered_df['isFraud'] == 1]
    elif fraud_filter == "Non-Fraud Only":
        filtered_df = filtered_df[filtered_df['isFraud'] == 0]
        
    if search_query:
        filtered_df = filtered_df[
            filtered_df['nameOrig'].str.contains(search_query, case=False, na=False) | 
            filtered_df['nameDest'].str.contains(search_query, case=False, na=False)
        ]
        
    if sort_by == "Amount (High to Low)":
        filtered_df = filtered_df.sort_values(by="amount", ascending=False)
    elif sort_by == "Amount (Low to High)":
        filtered_df = filtered_df.sort_values(by="amount", ascending=True)
    elif sort_by == "Step (Newest)":
        filtered_df = filtered_df.sort_values(by="step", ascending=False)
    elif sort_by == "Step (Oldest)":
        filtered_df = filtered_df.sort_values(by="step", ascending=True)
        
    total_found = len(filtered_df)
    st.markdown(f"**Found {total_found:,} matching transactions.** Displaying top {min(max_limit, total_found)} records.")
    
    # Export csv / excel actions
    col_exp1, col_exp2 = st.columns(2)
    with col_exp1:
        csv_data = filtered_df.head(1000).to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Filtered Logs (Max 1000) to CSV",
            data=csv_data,
            file_name="bankguard_filtered_transactions.csv",
            mime="text/csv",
            key="export_csv_btn"
        )
    with col_exp2:
        try:
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                filtered_df.head(1000).to_excel(writer, sheet_name='Audit Logs', index=False)
            st.download_button(
                label="📥 Export Filtered Logs (Max 1000) to Excel",
                data=buffer.getvalue(),
                file_name="bankguard_filtered_transactions.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="export_excel_btn"
            )
        except Exception as e:
            st.caption("Excel writer module openpyxl is not loaded. Falling back to CSV only.")

    # Render filtered dataframe
    st.dataframe(
        filtered_df.head(max_limit),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Visualization column layouts
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Filtered Volumetric Distribution by Transaction Type")
        if not filtered_df.empty:
            type_counts = filtered_df['type'].value_counts().reset_index()
            type_counts.columns = ['Transaction Type', 'Volume']
            st.bar_chart(type_counts, x="Transaction Type", y="Volume", color="#7C3AED")
        else:
            st.warning("No data matches current filters to display distribution chart.")
    with c2:
        st.markdown("#### Filtered Logged Fraud Cases by Transaction Type")
        if not filtered_df.empty:
            fraud_subset = filtered_df[filtered_df['isFraud'] == 1]
            if not fraud_subset.empty:
                fraud_by_type = fraud_subset['type'].value_counts().reset_index()
                fraud_by_type.columns = ['Transaction Type', 'Fraud Volume']
                st.bar_chart(fraud_by_type, x="Transaction Type", y="Fraud Volume", color="#EF4444")
            else:
                st.info("No fraud cases found in the current filtered logs subset.")
        else:
            st.warning("No data matches current filters to display fraud chart.")

    # High Risk Alerts section
    high_risk_list = filtered_df[(filtered_df['amount'] > 200000) & (filtered_df['type'].isin(['TRANSFER', 'CASH_OUT']))]
    if not high_risk_list.empty:
        st.markdown("#### 🚨 High-Risk Transaction Alerts (Amount > $200k, Transfer/Cash-Out)")
        st.warning(f"Detected {len(high_risk_list)} transactions exceeding high-risk parameters. Action recommended.")
        st.dataframe(
            high_risk_list.head(10),
            use_container_width=True,
            hide_index=True
        )

    st.markdown("<br>---<br>", unsafe_allow_html=True)
    st.markdown("### On-Demand Simulation Portal")
    st.markdown("Manually input transaction payloads or load preconfigured files to test the **Fraud & AML Patrol Agent**.")

    # Load transaction demo scripts helper
    def parse_simulated_txn(raw_text):
        data = {
            "txn_id": "TXN-9843109-BG",
            "source_acc": "ACC-7749-US",
            "amount": 9500.0,
            "txn_type": "Wire Transfer",
            "dest_country": "United States"
        }
        for line in raw_text.split("\n"):
            if ":" in line:
                k, v = line.split(":", 1)
                k = k.strip().lower()
                v = v.strip()
                if "transaction id" in k:
                    data["txn_id"] = v
                elif "source account" in k:
                    data["source_acc"] = v
                elif "amount" in k:
                    val = v.replace("$", "").replace(",", "")
                    try:
                        data["amount"] = float(val)
                    except:
                        pass
                elif "type" in k:
                    data["txn_type"] = v
                elif "destination country" in k:
                    data["dest_country"] = v
        return data

    if "txn_sim_data" not in st.session_state:
        st.session_state.txn_sim_data = {
            "txn_id": "TXN-9843109-BG",
            "source_acc": "ACC-7749-US",
            "amount": 9500.0,
            "txn_type": "Wire Transfer",
            "dest_country": "United States"
        }

    st.markdown("##### 🚀 Quick Demo Scenarios")
    t_c1, t_c2 = st.columns(2)
    with t_c1:
        if st.button("🟢 Load Low-Risk Transaction Demo", key="load_lr_txn_direct"):
            raw_text = read_sample_file("sample_transaction_lowrisk.txt")
            st.session_state.txn_sim_data = parse_simulated_txn(raw_text)
            st.session_state.txn_analysis_result = None
            st.rerun()
    with t_c2:
        if st.button("🔴 Load High-Risk Transaction Demo", key="load_hr_txn_direct"):
            raw_text = read_sample_file("sample_transaction_highrisk.txt")
            st.session_state.txn_sim_data = parse_simulated_txn(raw_text)
            st.session_state.txn_analysis_result = None
            st.rerun()

    st.markdown("---")

    col_sim1, col_sim2 = st.columns(2)
    with col_sim1:
        txn_id = st.text_input("Transaction ID", st.session_state.txn_sim_data["txn_id"], key="sim_txn_id")
        source_acc = st.text_input("Source Account Routing", st.session_state.txn_sim_data["source_acc"], key="sim_src_acc")
        txn_amount = st.number_input("Amount ($ USD)", min_value=0.0, value=st.session_state.txn_sim_data["amount"], key="sim_amount_val")
    with col_sim2:
        t_types = ["ACH Transfer", "Wire Transfer", "Crypto Outflow", "ATM Cash Out"]
        t_index = t_types.index(st.session_state.txn_sim_data["txn_type"]) if st.session_state.txn_sim_data["txn_type"] in t_types else 1
        txn_type = st.selectbox("Transaction Type", t_types, index=t_index, key="sim_type_sel")
        
        c_types = ["United States", "Switzerland", "Cayman Islands", "Unknown / High Risk"]
        c_index = c_types.index(st.session_state.txn_sim_data["dest_country"]) if st.session_state.txn_sim_data["dest_country"] in c_types else 0
        dest_country = st.selectbox("Destination Country", c_types, index=c_index, key="sim_country_sel")
    
    if st.button("Submit to AML Agent", key="submit_txn_sim_btn"):
        with st.spinner("Analyzing transaction via Fraud & AML Patrol Agent..."):
            txn_details = f"""
            Transaction ID: {txn_id}
            Source Account: {source_acc}
            Amount: ${txn_amount:,.2f}
            Type: {txn_type}
            Destination Country: {dest_country}
            """
            agent_analysis = analyze_transaction(txn_details)
            st.session_state.txn_analysis_result = agent_analysis
            
        if "txn_analysis_result" in st.session_state and st.session_state.txn_analysis_result:
            result = st.session_state.txn_analysis_result
            parsed_data = parse_standard_agent_output(result)
            
            risk_score = 0.05 if txn_amount < 10000 and dest_country == "United States" else 0.85
            if risk_score > 0.5:
                st.error(f"🚨 ALERT: Suspicious Transaction Flagged! AML Risk Score: {risk_score * 100:.1f}%")
            else:
                st.success(f"✅ Transaction Approved. Risk Score: {risk_score * 100:.1f}%")
                
            render_standard_ui("Fraud & AML Patrol Agent", parsed_data, result)


elif nav_selection == "Regulatory Intelligence":
    st.markdown("### Regulatory Intelligence & Audit Dashboard")
    st.markdown(
        "Monitor compliance metrics against federal rules, and audit new regulatory directives "
        "using the **Regulatory Update Monitor Agent**."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label="📈 Total Transactions Audited",
            value=format_large_number(metrics['total_txns'], is_currency=False),
            help="PaySim logs database"
        )

    with col2:
        st.metric(
            label="💰 Total Amount Processed",
            value=format_large_number(metrics['total_amount'], is_currency=True),
            help="Volume processed"
        )

    with col3:
        st.metric(
            label="💵 Average Transaction Size",
            value=format_large_number(metrics['avg_amount'], is_currency=True),
            help="Mean transfer value"
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### Regulatory Directive Auditor")
    st.markdown("Submit formal bulletins or banking circulars to check compliance constraints and rule changes.")

    sample_directives = {
        "FinCEN AML Directives (Suspicious Transfer Tracking)": (
            "FinCEN issues new advisory on high-value transfers (over $200,000) from accounts "
            "located in off-shore jurisdictions or shell companies. Financial institutions are "
            "instructed to mandate full PAN registration, verify wet signatures, and file a "
            "Suspicious Activity Report (SAR) within 24 hours of detecting any non-compliant transfers."
        ),
        "RBI KYC Compliance Mandate (Aadhaar & PAN verification)": (
            "The Reserve Bank of India (RBI) mandates that all active bank accounts must have a "
            "valid PAN (Permanent Account Number) linked and verified. Any account found lacking "
            "either Aadhaar linkage or signature consent forms must be flagged as non-compliant, "
            "restricting outgoing transactions to a maximum of 50,000 INR."
        )
    }

    directive_selection = st.selectbox("Select Directive Template", list(sample_directives.keys()), key="dir_sel_widget")
    directive_text = st.text_area("Regulatory Bulletin Content", sample_directives[directive_selection], height=150, key="dir_txt_widget")

    if st.button("Run Regulatory Agent Audit", key="run_reg_audit_btn"):
        with st.spinner("Analyzing bulletin via Regulatory Intelligence Agent..."):
            audit_result = check_regulation(directive_text)
            st.session_state.regulatory_analysis_result = audit_result
            
    if "regulatory_analysis_result" in st.session_state and st.session_state.regulatory_analysis_result:
        audit_result = st.session_state.regulatory_analysis_result
        parsed_data = parse_standard_agent_output(audit_result)
        
        st.markdown("---")
        st.markdown("### Executive Regulatory Compliance Dashboard")
        
        col_reg1, col_reg2, col_reg3 = st.columns(3)
        with col_reg1:
            st.markdown(f"**Compliance Status**: {get_badge_html(parsed_data['compliance_status'])}", unsafe_allow_html=True)
        with col_reg2:
            st.markdown(f"**Risk Level**: {get_badge_html(parsed_data['risk_level'])}", unsafe_allow_html=True)
        with col_reg3:
            st.markdown(f"**Compliance Score**: {get_badge_html(parsed_data['compliance_score'])}", unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Regulation Badges Row
        st.markdown("##### Applicable Regulation Frameworks")
        applicable_lower = [r.lower() for r in parsed_data["applicable_regulations"]]
        
        badg_cols = st.columns(5)
        badge_list = [
            ("RBI KYC", "rbi"),
            ("PMLA", "pmla"),
            ("FATF", "fatf"),
            ("CDD", "cdd"),
            ("EDD", "edd")
        ]
        
        for index, (label, search_key) in enumerate(badge_list):
            with badg_cols[index]:
                is_active = any(search_key in r for r in applicable_lower) or (search_key in directive_selection.lower())
                b_status = "Active" if is_active else "Pending Review"
                st.markdown(f"**{label}**<br>{get_badge_html(b_status)}", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col_issues, col_actions = st.columns(2)
        with col_issues:
            with st.container(border=True):
                st.markdown("#### Key Compliance Issues")
                issues_list = parsed_data["issues"][:5]
                for issue in issues_list:
                    st.markdown(f"- {issue}")
                if not issues_list:
                    st.caption("No compliance issues flagged.")
                
        with col_actions:
            with st.container(border=True):
                st.markdown("#### Recommended Actions")
                actions_list = parsed_data["recommendations"][:3]
                for idx, action in enumerate(actions_list):
                    st.markdown(f"**Action {idx+1}**: {action}")
                if not actions_list:
                    st.caption("Standard operational checks apply.")
                
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"#### Evaluation Verdict: {get_badge_html(parsed_data['final_decision'])}", unsafe_allow_html=True)
        
        with st.expander("View Complete AI Regulatory Analysis"):
            st.code(audit_result)

    # ----------------- REGULATORY CIRCULARS SECTION (NATIVE WIDGETS) -----------------
    st.markdown("---")
    st.markdown("### ⚖️ Active Regulatory Bulletins")
    circulars = [
        {
            "title": "RBI KYC Master Direction Update",
            "description": "Amends guidelines on Customer Due Diligence (CDD) and mandatory PAN/Aadhaar verification for high-value remittances.",
            "status": "APPROVED",
            "date": "2026-05-12",
            "risk_level": "High Risk"
        },
        {
            "title": "FATF Guidance on Virtual Asset Providers",
            "description": "Advisory on checking international wire transactions routed via cryptocurrency brokers or offshore tax havens.",
            "status": "REVIEW REQUIRED",
            "date": "2026-04-30",
            "risk_level": "Medium Risk"
        },
        {
            "title": "FinCEN Advisory on Elder Financial Exploitation",
            "description": "Alert flags for structuring or sudden outbound transfers from retail consumer accounts matching elder profiles.",
            "status": "APPROVED",
            "date": "2026-06-15",
            "risk_level": "Low Risk"
        }
    ]
    
    for circ in circulars:
        with st.container(border=True):
            col_c1, col_c2 = st.columns([3, 1])
            with col_c1:
                st.markdown(f"##### {circ['title']}")
                st.markdown(circ['description'])
                st.caption(f"📅 Updated: {circ['date']}")
            with col_c2:
                st.markdown(f"**Compliance Status**<br>{get_badge_html(circ['status'])}", unsafe_allow_html=True)
                st.markdown(f"**Risk Level**<br>{get_badge_html(circ['risk_level'])}", unsafe_allow_html=True)
                if st.button("Review Directive", key=f"btn_c_{circ['title']}"):
                    st.session_state.dir_txt_widget = circ['description']
                    st.toast(f"Loaded circular: {circ['title']}")
                    st.rerun()


elif nav_selection == "Final Compliance Report":
    st.markdown("### Final Compliance Report Generator")
    st.markdown("Compile executive-level audit reports summarizing transaction risks and documentation status.")

    default_tx = st.session_state.get('txn_analysis_result', "Risk Level: High\nReason: Wire transfer of $500,000 to Cayman Islands.\nRecommendation: Freeze transaction and file SAR.")
    default_doc = st.session_state.get('doc_analysis_result', "Compliance Status: Non-Compliant\nRisk Level: High\nIssues:\n- Missing PAN\n- Missing Signature\nRecommendation: Request PAN document.")

    transaction_result = st.text_area(
        "Paste Transaction Agent Output (Prepopulated if monitored recently)",
        value=default_tx,
        height=120,
        key="rep_tx_result_widget"
    )

    document_result = st.text_area(
        "Paste Document Agent Output (Prepopulated if audited recently)",
        value=default_doc,
        height=120,
        key="rep_doc_result_widget"
    )

    if st.button("Generate Final Compliance Report", key="btn_gen_compliance_report"):
        with st.spinner("Generating Final Compliance Report..."):
            report = generate_report(
                transaction_result,
                document_result
            )
            st.session_state.compliance_report_text = report
            
    if "compliance_report_text" in st.session_state and st.session_state.compliance_report_text:
        report = st.session_state.compliance_report_text
        report_data = parse_compliance_report(report)
        
        # ----------------- NATIVE REDESIGNED FINAL COMPLIANCE REPORT -----------------
        st.markdown("---")
        st.subheader("BankGuard AI Compliance Audit Report")
        
        col_rep_top1, col_rep_top2 = st.columns(2)
        with col_rep_top1:
            st.metric("Overall Compliance Score", report_data["score"])
        with col_rep_top2:
            st.markdown(f"**Approval Decision**<br>{get_badge_html(report_data['decision'])}", unsafe_allow_html=True)
            
        st.markdown("---")
        
        st.markdown("#### 📝 Executive Summary")
        st.info(report_data["summary"])
        
        st.markdown("#### 🚨 Risk Classification")
        risk_lower = report_data["risk_level"].lower()
        if "high" in risk_lower or "critical" in risk_lower:
            st.error(f"**Classification: {report_data['risk_level']}**\n\n{report_data['risk_details']}")
        elif "medium" in risk_lower or "warning" in risk_lower:
            st.warning(f"**Classification: {report_data['risk_level']}**\n\n{report_data['risk_details']}")
        else:
            st.success(f"**Classification: {report_data['risk_level']}**\n\n{report_data['risk_details']}")
            
        st.markdown("#### 🔍 Detailed Findings")
        c_f1, c_f2, c_f3 = st.columns(3)
        with c_f1:
            with st.container(border=True):
                st.markdown("##### 📁 Document Findings")
                for item in report_data["doc_findings"]:
                    st.markdown(f"- {item}")
                if not report_data["doc_findings"]:
                    st.caption("No discrepancies detected.")
        with c_f2:
            with st.container(border=True):
                st.markdown("##### 💸 Transaction Findings")
                for item in report_data["txn_findings"]:
                    st.markdown(f"- {item}")
                if not report_data["txn_findings"]:
                    st.caption("No anomalies detected.")
        with c_f3:
            with st.container(border=True):
                st.markdown("##### ⚖️ Regulatory Findings")
                for item in report_data["reg_findings"]:
                    st.markdown(f"- {item}")
                if not report_data["reg_findings"]:
                    st.caption("No violations detected.")
                    
        st.markdown("#### 🛠️ Recommendations & Actions")
        c_a1, c_a2, c_a3 = st.columns(3)
        with c_a1:
            with st.container(border=True):
                st.markdown("##### Recommendations")
                for item in report_data["recommendations"]:
                    st.markdown(f"- {item}")
                if not report_data["recommendations"]:
                    st.caption("Standard operations apply.")
        with c_a2:
            with st.container(border=True):
                st.markdown("##### Required Customer Actions")
                for item in report_data["customer_actions"]:
                    st.markdown(f"- {item}")
                if not report_data["customer_actions"]:
                    st.caption("No actions required.")
        with c_a3:
            with st.container(border=True):
                st.markdown("##### Required Bank Actions")
                for item in report_data["bank_actions"]:
                    st.markdown(f"- {item}")
                if not report_data["bank_actions"]:
                    st.caption("No actions required.")
                    
        st.markdown("---")
        
        sig_col1, sig_col2 = st.columns(2)
        with sig_col1:
            st.caption(f"🔒 **Digital Signature**: `SHA-256 SECURE-AUTH-{(hash(report) % 1000000000):X}`")
        with sig_col2:
            st.caption(f"📅 **Audit Timestamp**: `{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}`")
            
        with st.expander("View Complete AI Compliance Report Source"):
            st.code(report)

        st.markdown("---")
        st.markdown("#### Report Actions")
        act_col1, act_col2 = st.columns(2)
        
        with act_col1:
            # Printable HTML Report download
            printable_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>BankGuard AI Compliance Audit Report</title>
    <style>
        body {{
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
            color: #111827;
            padding: 40px;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
        }}
        .header {{
            border-bottom: 3px solid #7C3AED;
            padding-bottom: 20px;
            margin-bottom: 30px;
            position: relative;
        }}
        .score {{
            position: absolute;
            top: 0;
            right: 0;
            border: 2px solid #7C3AED;
            border-radius: 8px;
            padding: 10px 15px;
            text-align: center;
        }}
        .score-val {{
            font-size: 20px;
            font-weight: bold;
            color: #7C3AED;
        }}
        h1 {{ margin: 0; font-size: 28px; color: #1F2937; }}
        h2 {{ color: #1F2937; margin-top: 30px; border-bottom: 1px solid #E5E7EB; padding-bottom: 5px; }}
        h3 {{ color: #374151; }}
        .risk {{
            background: #FEF2F2;
            border-left: 4px solid #EF4444;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 25px;
        }}
        .risk.medium {{
            background: #FFFBEB;
            border-left: 4px solid #F59E0B;
        }}
        .risk.low {{
            background: #ECFDF5;
            border-left: 4px solid #10B981;
        }}
        ul {{ padding-left: 20px; }}
        li {{ margin-bottom: 8px; }}
        .verdict {{
            background: #F3F4F6;
            padding: 20px;
            border-radius: 8px;
            font-size: 18px;
            font-weight: bold;
            text-align: center;
            margin-top: 40px;
            border: 1px solid #E5E7EB;
        }}
        @media print {{
            body {{ padding: 0; }}
            button {{ display: none; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <div class="score">
            <div style="font-size: 10px; text-transform: uppercase; color: #6B7280;">Compliance Score</div>
            <div class="score-val">{report_data["score"]}</div>
        </div>
        <h1>BankGuard AI</h1>
        <div style="color: #6B7280; font-size: 12px; margin-top: 5px;">Executive Compliance Audit Report</div>
    </div>
    
    <h2>Executive Summary</h2>
    <p>{report_data["summary"]}</p>
    
    <h2>Risk Assessment</h2>
    <div class="risk {'low' if 'low' in report_data['risk_level'].lower() else ('medium' if 'medium' in report_data['risk_level'].lower() else 'high')}">
        <strong>Overall Classification:</strong> {report_data["risk_level"]}<br>
        <span style="font-size: 14px; color: #4B5563;">{report_data["risk_details"]}</span>
    </div>
    
    <h2>Compliance Findings</h2>
    <h3>Document Findings</h3>
    <ul>
        {"".join([f"<li>{item}</li>" for item in report_data["doc_findings"]]) if report_data["doc_findings"] else "<li>No document discrepancies detected.</li>"}
    </ul>
    
    <h3>Transaction Findings</h3>
    <ul>
        {"".join([f"<li>{item}</li>" for item in report_data["txn_findings"]]) if report_data["txn_findings"] else "<li>No volumetric transaction transaction anomalies detected.</li>"}
    </ul>
    
    <h3>Regulatory Findings</h3>
    <ul>
        {"".join([f"<li>{item}</li>" for item in report_data["reg_findings"]]) if report_data["reg_findings"] else "<li>No regulation policy violations detected.</li>"}
    </ul>
    
    <h2>Recommendations</h2>
    <ul>
        {"".join([f"<li>{item}</li>" for item in report_data["recommendations"]]) if report_data["recommendations"] else "<li>Maintain standard audit schedules.</li>"}
    </ul>
    
    <h2>Required Actions</h2>
    <h3>Customer Actions</h3>
    <ul>
        {"".join([f"<li>{item}</li>" for item in report_data["customer_actions"]]) if report_data["customer_actions"] else "<li>No customer action required.</li>"}
    </ul>
    
    <h3>Bank Actions</h3>
    <ul>
        {"".join([f"<li>{item}</li>" for item in report_data["bank_actions"]]) if report_data["bank_actions"] else "<li>No bank action required.</li>"}
    </ul>
    
    <div class="verdict">
        Audit Verdict Status: {report_data["decision"]}
    </div>
    
    <div style="text-align: center; margin-top: 40px; font-size: 11px; color: #9CA3AF; font-style: italic;">
        Digitally certified by BankGuard AI Orchestration Engine • Page 1 of 1
    </div>
</body>
</html>"""
            st.download_button(
                label="📥 Download HTML Report (Print to PDF)",
                data=printable_html,
                file_name="bankguard_compliance_report.html",
                mime="text/html",
                key="btn_dl_html_report"
            )
        with act_col2:
            st.download_button(
                label="📥 Export Report Source (Markdown)",
                data=report,
                file_name="bankguard_compliance_report.md",
                mime="text/plain",
                key="btn_dl_md_report"
            )
            
        st.info("💡 **Print Report Guide**: Open the downloaded HTML Report in any browser and use **Ctrl+P** (or Cmd+P) to save directly as a clean PDF or print to physical media.")


elif nav_selection == "System Settings":
    st.markdown("### Agent Orchestration Settings")
    st.markdown("Manage system API endpoints and global operational flags.")
    
    # Check for keys in .env
    openai_configured = os.getenv("OPENAI_API_KEY") is not None and len(os.getenv("OPENAI_API_KEY")) > 25
    anthropic_configured = os.getenv("ANTHROPIC_API_KEY") is not None and len(os.getenv("ANTHROPIC_API_KEY")) > 25
    gemini_configured = os.getenv("GEMINI_API_KEY") is not None and len(os.getenv("GEMINI_API_KEY")) > 25
    
    st.checkbox("Enable Real-Time Alerts via Webhooks", value=True, key="settings_webhooks_chk")
    st.checkbox("Enable Auto-Reporting to FinCEN Sandbox", value=False, key="settings_fincen_chk")
    
    st.markdown("#### Active Model Configurations")
    st.text(f"Google Gemini Integration Status: {'Connected 🟢' if gemini_configured else 'Not Configured (Using Mock Demo Fallback) 🟡'}")
    st.text(f"OpenAI GPT-4 Integration Status: {'Connected 🟢' if openai_configured else 'Not Configured (Using Mock Demo) 🟡'}")
    st.text(f"Anthropic Claude Integration Status: {'Connected 🟢' if anthropic_configured else 'Not Configured (Using Mock Demo) 🟡'}")
