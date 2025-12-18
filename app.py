import os
from databricks import sql
from databricks.sdk.core import Config
from databricks.sdk import WorkspaceClient
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import json
import plotly.express as px
import plotly.graph_objects as go
import time

# ============================================================================
# MODERN DASHBOARD STYLING WITH THEME TOGGLE
# ============================================================================

def load_custom_css(theme='dark'):
    """Load custom CSS for Modern Dashboard with theme toggle"""
    
    if theme == 'dark':
        bg_color = '#0f1419'  # Softer, warmer dark
        text_primary = '#e8e8e8'  # Softer white
        text_secondary = '#a0aec0'  # Warmer gray
        border_color = 'rgba(255, 255, 255, 0.06)'  # Subtle borders
        card_bg = '#1a1f2e'  # Slightly lighter cards
        panel_bg = 'rgba(255, 255, 255, 0.03)'  # Very subtle
    else:  # light theme
        bg_color = '#f8f9fa'  # Softer light gray
        text_primary = '#2d3748'  # Softer black
        text_secondary = '#718096'  # Warmer gray
        border_color = 'rgba(0, 0, 0, 0.06)'  # Subtle borders
        card_bg = '#ffffff'
        panel_bg = 'rgba(0, 0, 0, 0.02)'  # Very subtle
    
    st.markdown(f"""
    <style>
    /* Import DM Sans and DM Mono fonts */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700;900&family=DM+Mono:wght@300;400;500&display=swap');
    
    /* Global Styles */
    :root {{
        --databricks-navy: {bg_color};
        --databricks-lava: #FF3621;
        --dark-border: {border_color};
        --text-primary: {text_primary};
        --text-secondary: {text_secondary};
        --accent-success: #10b981;
        --accent-warning: #f59e0b;
        --accent-danger: #ef4444;
        --accent-info: #3b82f6;
        --accent-ai: #a855f7;
    }}
    
    /* Main app background */
    .stApp {{
        background-color: {bg_color};
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: {text_primary};
    }}
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {{
        font-family: 'DM Sans', sans-serif !important;
        color: {text_primary} !important;
        font-weight: 700 !important;
    }}
    
    h1 {{
        font-size: 3rem !important;
        font-weight: 900 !important;
    }}
    
    /* Card styling */
    .stMarkdown, .element-container {{
        color: {text_primary};
    }}
    
    /* Metrics */
    [data-testid="stMetricValue"] {{
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: {text_primary} !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        font-size: 0.875rem !important;
        color: {text_secondary} !important;
        font-weight: 500 !important;
    }}
    
    [data-testid="stMetricDelta"] {{
        font-size: 0.875rem !important;
        font-weight: 500 !important;
    }}
    
    /* Buttons */
    .stButton > button {{
        background-color: #FF3621 !important;
        color: white !important;
        border: none !important;
        border-radius: 0.75rem !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 600 !important;
        font-family: 'DM Sans', sans-serif !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 6px rgba(255, 54, 33, 0.2) !important;
    }}
    
    .stButton > button:hover {{
        background-color: #d62e1c !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 12px rgba(255, 54, 33, 0.3) !important;
    }}
    
    /* Secondary buttons */
    .stButton > button[kind="secondary"] {{
        background-color: {panel_bg} !important;
        color: {text_primary} !important;
        border: 1px solid {border_color} !important;
    }}
    
    .stButton > button[kind="secondary"]:hover {{
        background-color: {panel_bg} !important;
        border-color: #FF3621 !important;
    }}
    
    /* Info/Success/Warning/Error boxes */
    .stAlert {{
        border-radius: 0.75rem !important;
        border-left: 4px solid !important;
        padding: 1rem 1.5rem !important;
        background-color: {panel_bg} !important;
        font-family: 'DM Sans', sans-serif !important;
        color: {text_primary} !important;
    }}
    
    [data-baseweb="notification"] {{
        border-radius: 0.75rem !important;
        background-color: {panel_bg} !important;
        color: {text_primary} !important;
    }}
    
    /* Success */
    .stSuccess, [data-baseweb="notification"][kind="success"] {{
        border-left-color: #10b981 !important;
        background-color: rgba(16, 185, 129, 0.1) !important;
    }}
    
    /* Info */
    .stInfo, [data-baseweb="notification"][kind="info"] {{
        border-left-color: #3b82f6 !important;
        background-color: rgba(59, 130, 246, 0.1) !important;
    }}
    
    /* Warning */
    .stWarning, [data-baseweb="notification"][kind="warning"] {{
        border-left-color: #f59e0b !important;
        background-color: rgba(245, 158, 11, 0.1) !important;
    }}
    
    /* Error */
    .stError, [data-baseweb="notification"][kind="error"] {{
        border-left-color: #ef4444 !important;
        background-color: rgba(239, 68, 68, 0.1) !important;
    }}
    
    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: {card_bg} !important;
        border-right: 1px solid {border_color} !important;
    }}
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        color: {text_primary} !important;
    }}
    
    /* Sidebar collapse button - make it visible in both themes */
    button[kind="header"] {{
        color: {text_primary} !important;
        background-color: transparent !important;
    }}
    
    button[kind="header"]:hover {{
        color: #FF3621 !important;
        background-color: {panel_bg} !important;
    }}
    
    /* Make sure the collapse icon is visible */
    button[kind="header"] svg {{
        fill: {text_primary} !important;
        stroke: {text_primary} !important;
    }}
    
    /* Divider */
    hr {{
        border-color: {border_color} !important;
        margin: 2rem 0 !important;
    }}
    
    /* Chat messages */
    [data-testid="stChatMessage"] {{
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 0.75rem !important;
        padding: 1rem !important;
        margin: 0.5rem 0 !important;
    }}
    
    /* Chat input */
    [data-testid="stChatInput"] {{
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 0.75rem !important;
    }}
    
    [data-testid="stChatInput"] textarea {{
        background-color: {card_bg} !important;
        color: {text_primary} !important;
        border: none !important;
    }}
    
    /* Sidebar styling - theme aware */
    [data-testid="stSidebar"] {{
        background-color: {card_bg} !important;
        border-right: 1px solid {border_color} !important;
    }}
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        color: {text_primary} !important;
    }}
    
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3 {{
        color: {text_primary} !important;
    }}
    
    /* Chat message container at bottom - comprehensive fix */
    [data-testid="stBottom"] {{
        background: {bg_color} !important;
        border: none !important;
    }}
    
    [data-testid="stBottom"] > div {{
        background: {bg_color} !important;
        border: none !important;
    }}
    
    /* Chat input container wrapper */
    [data-testid="stChatInputContainer"] {{
        background: {bg_color} !important;
        border: none !important;
    }}
    
    /* Additional chat input selectors - force light background */
    .stChatInput {{
        background: {bg_color} !important;
        border: none !important;
    }}
    
    /* The actual input field - force panel background */
    [data-testid="stChatInput"] {{
        background: {panel_bg} !important;
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 2rem !important;
        padding: 0.75rem 1.25rem !important;
        box-shadow: none !important;
    }}
    
    [data-testid="stChatInput"] > div {{
        border: none !important;
        box-shadow: none !important;
        background: {panel_bg} !important;
        background-color: {panel_bg} !important;
    }}
    
    [data-testid="stChatInput"] textarea {{
        background: {panel_bg} !important;
        background-color: {panel_bg} !important;
        color: {text_primary} !important;
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 1rem !important;
    }}
    
    [data-testid="stChatInput"] textarea::placeholder {{
        color: {text_secondary} !important;
        opacity: 0.7 !important;
    }}
    
    /* Send button styling */
    [data-testid="stChatInput"] button {{
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        color: {text_secondary} !important;
        padding: 0.5rem !important;
    }}
    
    [data-testid="stChatInput"] button:hover {{
        color: #FF3621 !important;
    }}
    
    /* Force all nested divs to have light background */
    [data-testid="stChatInput"] div {{
        background: {panel_bg} !important;
        background-color: {panel_bg} !important;
    }}
    
    /* Remove all inner borders and shadows */
    [data-testid="stChatInput"] * {{
        box-shadow: none !important;
    }}
    
    /* Top header area */
    header[data-testid="stHeader"] {{
        background-color: {bg_color} !important;
    }}
    
    /* Main header toolbar */
    [data-testid="stToolbar"] {{
        background-color: {bg_color} !important;
    }}
    
    /* Chat message history area */
    [data-testid="stChatMessageContainer"] {{
        background-color: transparent !important;
    }}
    
    /* Chat messages */
    [data-testid="stChatMessage"] {{
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 0.75rem !important;
        color: {text_primary} !important;
    }}
    
    /* Status container */
    [data-testid="stStatus"] {{
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 0.75rem !important;
    }}
    
    /* Expander */
    [data-testid="stExpander"] {{
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 0.75rem !important;
    }}
    
    /* Code blocks */
    code {{
        font-family: 'DM Mono', monospace !important;
        background-color: {panel_bg} !important;
        color: {text_primary} !important;
        padding: 0.2rem 0.4rem !important;
        border-radius: 0.25rem !important;
    }}
    
    /* Tables */
    [data-testid="stDataFrame"] {{
        border: 1px solid {border_color} !important;
        border-radius: 0.75rem !important;
    }}
    
    /* Plotly charts - dark theme */
    .js-plotly-plot {{
        border-radius: 0.75rem !important;
    }}
    
    /* Tab styling */
    [data-baseweb="tab-list"] {{
        background-color: {panel_bg} !important;
        border-radius: 0.75rem !important;
        padding: 0.25rem !important;
    }}
    
    [data-baseweb="tab"] {{
        color: {text_secondary} !important;
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 600 !important;
        border-radius: 0.5rem !important;
    }}
    
    [data-baseweb="tab"][aria-selected="true"] {{
        background-color: #FF3621 !important;
        color: white !important;
    }}
    
    /* Input fields */
    input, textarea, [data-baseweb="input"], [data-baseweb="textarea"] {{
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 0.5rem !important;
        color: {text_primary} !important;
        font-family: 'DM Sans', sans-serif !important;
    }}
    
    input:focus, textarea:focus {{
        border-color: #FF3621 !important;
        box-shadow: 0 0 0 1px #FF3621 !important;
    }}
    
    /* Select box */
    [data-baseweb="select"] {{
        background-color: {panel_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 0.5rem !important;
    }}
    
    /* Scrollbar */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    
    ::-webkit-scrollbar-track {{
        background: rgba(238, 237, 233, 0.05);
        border-radius: 4px;
    }}
    
    ::-webkit-scrollbar-thumb {{
        background: rgba(238, 237, 233, 0.2);
        border-radius: 4px;
    }}
    
    ::-webkit-scrollbar-thumb:hover {{
        background: rgba(238, 237, 233, 0.3);
    }}
    
    /* Custom card class */
    .custom-card {{
        background-color: {card_bg};
        border: 1px solid {border_color};
        border-radius: 0.75rem;
        padding: 1.5rem;
        margin: 1rem 0;
        transition: all 0.3s ease;
    }}
    
    .custom-card:hover {{
        border-color: #FF3621;
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(255, 54, 33, 0.15);
    }}
    
    /* Badge styles */
    .badge {{
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 0.375rem;
        font-size: 0.75rem;
        font-weight: 600;
        font-family: 'DM Sans', sans-serif;
    }}
    
    .badge-success {{
        background-color: rgba(16, 185, 129, 0.2);
        color: #10b981;
    }}
    
    .badge-info {{
        background-color: rgba(59, 130, 246, 0.2);
        color: #3b82f6;
    }}
    
    .badge-warning {{
        background-color: rgba(245, 158, 11, 0.2);
        color: #f59e0b;
    }}
    
    .badge-danger {{
        background-color: rgba(239, 68, 68, 0.2);
        color: #ef4444;
    }}
    
    .badge-purple {{
        background-color: rgba(168, 85, 247, 0.2);
        color: #a855f7;
    }}
    
    /* Animation */
    @keyframes fadeIn {{
        from {{
            opacity: 0;
            transform: translateY(10px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}
    
    .fade-in {{
        animation: fadeIn 0.5s ease-out;
    }}
    
    /* Gradient text */
    .gradient-text {{
        background: linear-gradient(135deg, #FF3621 0%, #FF5C4D 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 900;
    }}
    
    /* Links */
    a {{
        color: #3b82f6 !important;
        text-decoration: none;
    }}
    
    a:hover {{
        color: #FF3621 !important;
        text-decoration: underline;
    }}
    
    /* Markdown text - force theme colors */
    .stMarkdown p, .stMarkdown li, .stMarkdown span {{
        color: {text_primary} !important;
    }}
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {{
        color: {text_primary} !important;
    }}
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# DATA AND CONFIGURATION
# ============================================================================

# Define dark-themed color palette for charts
DARK_COLORS = {
    'primary': ['#3b82f6', '#FF3621', '#10b981', '#f59e0b', '#a855f7', '#ec4899', '#14b8a6', '#f97316'],
    'background': '#0B2026',
    'paper': '#0B2026',
    'text': '#f3f4f6',
    'grid': 'rgba(238, 237, 233, 0.1)'
}

# Update DARK_COLORS based on theme
def get_chart_colors(theme='dark'):
    if theme == 'dark':
        return {
            'primary': ['#5b9cf5', '#ff5545', '#2dd4bf', '#fbbf24', '#c084fc', '#f472b6', '#34d399', '#fb923c'],
            'background': '#1a1f2e',  # Softer dark
            'paper': '#1a1f2e',
            'text': '#e8e8e8',  # Softer white
            'grid': 'rgba(255, 255, 255, 0.05)',  # Subtle grid
            'legend_bg': 'rgba(26, 31, 46, 0.6)'  # Semi-transparent
        }
    else:
        return {
            'primary': ['#4a7fd1', '#e63946', '#06b6a7', '#e59a00', '#9b5de5', '#d63384', '#00a878', '#f77f00'],
            'background': '#f8f9fa',  # Soft light gray
            'paper': '#ffffff',
            'text': '#2d3748',  # Softer black
            'grid': 'rgba(0, 0, 0, 0.05)',  # Very subtle
            'legend_bg': 'rgba(255, 255, 255, 0.75)'
        }

# Helper function to get current theme colors
def get_colors():
    """Get current theme colors dynamically"""
    return get_chart_colors(st.session_state.get('theme', 'dark'))

# Define dark-themed color palette for charts
# DARK_COLORS is now fetched dynamically via get_colors() function


# Ensure environment variable is set correctly
assert os.getenv('DATABRICKS_WAREHOUSE_ID'), "DATABRICKS_WAREHOUSE_ID must be set in app.yaml."

# Databricks config
cfg = Config()

# ============================================================================
# DATABASE FUNCTIONS
# ============================================================================

def sql_query_with_service_principal(query: str) -> pd.DataFrame:
    """Execute a SQL query and return the result as a pandas DataFrame."""
    with sql.connect(
        server_hostname=cfg.host,
        http_path=f"/sql/1.0/warehouses/{cfg.warehouse_id}",
        credentials_provider=lambda: cfg.authenticate
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall_arrow().to_pandas()

def sql_query_with_user_token(query: str, user_token: str) -> pd.DataFrame:
    """Execute a SQL query and return the result as a pandas DataFrame."""
    with sql.connect(
        server_hostname=cfg.host,
        http_path=f"/sql/1.0/warehouses/{cfg.warehouse_id}",
        access_token=user_token
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall_arrow().to_pandas()

# ============================================================================
# AI ASSISTANT FUNCTIONS (GENIE INTEGRATION)
# ============================================================================

def query_genie_space(question: str, user_token: str) -> dict:
    """Query the BIRD ECB Demo Genie space with a natural language question."""
    try:
        genie_space_id = "01f07e9fd0ca1074ba3fd420768448d3"
        
        try:
            genie_rooms_endpoint = f"https://{cfg.host}/api/2.0/genie/rooms/{genie_space_id}/messages"
            
            headers = {
                "Authorization": f"Bearer {user_token}",
                "Content-Type": "application/json"
            }
            
            payload = {"content": question}
            
            response = requests.post(genie_rooms_endpoint, headers=headers, json=payload, timeout=30)
            
            if response.status_code in [200, 201]:
                response_data = response.json()
                return {
                    "answer": response_data.get("content", response_data.get("result", "Response received from BIRD AI")),
                    "space_id": genie_space_id
                }
        except Exception as rooms_error:
            pass
        
        try:
            w = WorkspaceClient(host=f"https://{cfg.host}", token=user_token)
            conversation = w.genie.create_conversation(space_id=genie_space_id)
            response = w.genie.create_message(
                space_id=genie_space_id,
                conversation_id=conversation.conversation_id,
                content=question
            )
            
            return {
                "answer": response.content if hasattr(response, 'content') else str(response),
                "conversation_id": conversation.conversation_id,
                "space_id": genie_space_id
            }
                
        except Exception as sdk_error:
            pass
        
        return {"error": "Unable to connect to BIRD AI - using intelligent fallback"}
            
    except Exception as e:
        return {"error": f"BIRD AI integration error: {str(e)}"}

def get_intelligent_response(question: str, lcr_data, recon_data, risk_data, time_series_data) -> str:
    """Generate intelligent responses using actual app data"""
    question_lower = question.lower()
    
    avg_lcr = lcr_data['LCR_Ratio'].mean()
    total_exceptions = recon_data['Exceptions'].sum()
    avg_recon_rate = recon_data['Reconciliation_Rate'].mean()
    avg_var = risk_data['VaR_95'].mean()
    avg_stress_loss = risk_data['Stress_Loss'].mean()
    
    best_lcr_inst = lcr_data.loc[lcr_data['LCR_Ratio'].idxmax()]
    worst_lcr_inst = lcr_data.loc[lcr_data['LCR_Ratio'].idxmin()]
    
    if any(word in question_lower for word in ["lcr", "liquidity coverage", "liquidity ratio"]):
        return f"**LCR Status**: Current average LCR across all institutions is **{avg_lcr:.1%}**. {best_lcr_inst['Institution']} leads at **{best_lcr_inst['LCR_Ratio']:.1%}**, while {worst_lcr_inst['Institution']} maintains **{worst_lcr_inst['LCR_Ratio']:.1%}**. All institutions exceed the 100% regulatory minimum with strong buffers."
    
    elif any(word in question_lower for word in ["reconciliation", "recon", "exception"]):
        return f"**Reconciliation Overview**: Average rate **{avg_recon_rate:.1%}** across all institutions. Currently **{total_exceptions} open exceptions**. Auto-reconciliation handles **94.5%** of transactions with straight-through processing."
    
    elif any(word in question_lower for word in ["var", "value at risk", "risk", "stress"]):
        return f"**Risk Overview**: Portfolio VaR (95%) averages **€{avg_var:.1f}M** daily. Stress loss average **€{avg_stress_loss:.1f}M**. Risk appetite utilization at **67%**, well within limits. Capital adequacy (CET1) at **18.2%**."
    
    else:
        return f"**FinRisk AI**: I have access to live data from your dashboard. **Current Status**: {len(lcr_data)} institutions monitored, LCR avg **{avg_lcr:.1%}**, Reconciliation **{avg_recon_rate:.1%}**, **{total_exceptions} exceptions**, VaR **€{avg_var:.1f}M**. **Try asking**: 'What are our LCR trends?', 'Show reconciliation exceptions', 'Which bank performs best?'"

# ============================================================================
# SAMPLE DATA GENERATION
# ============================================================================

@st.cache_data
def get_sample_banking_data():
    """Generate comprehensive sample banking data for the dashboard"""
    np.random.seed(42)
    institutions = ["MegaBank UK", "MegaBank US", "MegaBank DE", "MegaBank FR"]
    
    lcr_values = {
        "MegaBank UK": 1.352,
        "MegaBank US": 1.287,
        "MegaBank DE": 1.243,
        "MegaBank FR": 1.315
    }
    
    lcr_data = []
    for inst in institutions:
        lcr_ratio = lcr_values[inst]
        lcr_data.append({
            'Institution': inst,
            'LCR_Ratio': lcr_ratio,
            'Status': 'Compliant',
            'Buffer': f"+{(lcr_ratio-1)*100:.1f}%"
        })
    
    recon_values = {
        "MegaBank UK": (0.981, 2),
        "MegaBank US": (0.972, 3),
        "MegaBank DE": (0.973, 2),
        "MegaBank FR": (0.971, 1)
    }
    
    recon_data = []
    for inst in institutions:
        recon_rate, exceptions = recon_values[inst]
        recon_data.append({
            'Institution': inst,
            'Reconciliation_Rate': recon_rate,
            'Exceptions': exceptions,
            'Status': 'Pass' if recon_rate > 0.97 else 'Review'
        })
    
    risk_data = []
    for inst in institutions:
        var_95 = np.random.uniform(15, 35)
        stress_loss = np.random.uniform(8, 18)
        risk_data.append({
            'Institution': inst,
            'VaR_95': var_95,
            'Stress_Loss': stress_loss,
            'Risk_Rating': 'Low' if var_95 < 25 else 'Medium'
        })
    
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
    time_series = []
    for date in dates:
        for inst in institutions:
            time_series.append({
                'Date': date,
                'Institution': inst,
                'LCR_Ratio': np.random.uniform(1.15, 1.40),
                'Transaction_Volume': np.random.randint(8000, 15000),
                'Reconciliation_Rate': np.random.uniform(0.94, 0.99),
                'VaR_95': np.random.uniform(12, 40)
            })
    
    return pd.DataFrame(lcr_data), pd.DataFrame(recon_data), pd.DataFrame(risk_data), pd.DataFrame(time_series)

# ============================================================================
# STREAMLIT APP
# ============================================================================

st.set_page_config(
    page_title="BIRD ECB Banking Demo",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize theme in session state
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

# Load custom CSS with current theme
load_custom_css(st.session_state.theme)

# Sidebar with About info (collapsible)
with st.sidebar:
    st.markdown("### About")
    st.info("**BIRD ECB Banking Demo**\n\nModern financial dashboard powered by Databricks")

# Theme toggle in top right corner
col_spacer, col_theme = st.columns([10, 1])
with col_theme:
    if st.button("🌓" if st.session_state.theme == 'dark' else "☀️", 
                 help="Toggle dark/light theme", 
                 key="theme_toggle"):
        st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'
        st.rerun()

# Header removed - clean professional look

st.markdown("---")

# Load data
try:
    user_token = st.context.headers.get('X-Forwarded-Access-Token')
    if user_token:
        use_live_data = False
    else:
        use_live_data = False
except Exception as e:
    use_live_data = False

lcr_data, recon_data, risk_data, time_series_data = get_sample_banking_data()

# Key metrics overview with styled cards
st.markdown("### Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Avg LCR Ratio", f"{lcr_data['LCR_Ratio'].mean():.1%}", "+29.9% buffer")
    
with col2:
    st.metric("Compliance Rate", "100%", "All institutions")
    
with col3:
    st.metric("Reconciliation", f"{recon_data['Reconciliation_Rate'].mean():.1%}", "Automated")
    
with col4:
    st.metric("Avg VaR (95%)", f"€{risk_data['VaR_95'].mean():.1f}M", "Daily")

st.markdown("---")

# Navigation
st.markdown("### Navigation")

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Executive Dashboard"

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    if st.button("Executive Dashboard", use_container_width=True, 
                 type="primary" if st.session_state.selected_page == "Executive Dashboard" else "secondary"):
        st.session_state.selected_page = "Executive Dashboard"
        st.rerun()

with col2:
    if st.button("Liquidity Management", use_container_width=True,
                 type="primary" if st.session_state.selected_page == "Liquidity Management" else "secondary"):
        st.session_state.selected_page = "Liquidity Management"
        st.rerun()

with col3:
    if st.button("Reconciliation", use_container_width=True,
                 type="primary" if st.session_state.selected_page == "Reconciliation" else "secondary"):
        st.session_state.selected_page = "Reconciliation"
        st.rerun()

with col4:
    if st.button("Risk & Stress Testing", use_container_width=True,
                 type="primary" if st.session_state.selected_page == "Risk & Stress Testing" else "secondary"):
        st.session_state.selected_page = "Risk & Stress Testing"
        st.rerun()

with col5:
    if st.button("FinRisk AI Chat", use_container_width=True,
                 type="primary" if st.session_state.selected_page == "FinRisk AI Chat" else "secondary"):
        st.session_state.selected_page = "FinRisk AI Chat"
        st.rerun()

selected_page = st.session_state.selected_page
st.markdown("---")

# ============================================================================
# PAGE CONTENT
# ============================================================================

if selected_page == "Executive Dashboard":
    st.markdown("## Executive Dashboard")
    
    # Get current theme colors
    colors = get_colors()
    
    # Strategic value cards
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Strategic Value Funnel")
        
        # Funnel chart showing value realization stages
        stages = ['Total Opportunity', 'Feasibility Validated', 'Business Case Approved', 
                 'Implementation Started', 'Value Realized']
        values = [94.3, 78.5, 62.1, 45.8, 28.4]
        
        fig = go.Figure(go.Funnel(
            y=stages,
            x=values,
            textposition="inside",
            textinfo="value+percent initial",
            opacity=0.85,
            textfont=dict(size=16, color='white', family='DM Sans', weight=700),
            marker=dict(
                color=[colors['primary'][i] for i in range(5)],
                line=dict(width=2, color=colors['text'])
            ),
            connector=dict(line=dict(color=colors['grid'], width=2))
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            yaxis=dict(tickfont=dict(size=14, color=colors['text'])),
            margin=dict(l=220, r=20, t=40, b=20),
            height=350,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Total Opportunity", "€94.3M", "100%")
        with col_b:
            st.metric("Realized YTD", "€28.4M", "30% conversion")
        
    with col2:
        st.markdown("### Institution Performance Matrix")
        
        colors = get_colors()
        
        perf_df = pd.DataFrame({
            'Institution': ['MegaBank UK', 'MegaBank US', 'MegaBank DE', 'MegaBank FR'],
            'Performance': [95, 88, 85, 90],
            'Risk': [2.1, 2.8, 3.4, 2.5],
            'Value': [450, 380, 520, 340]
        })
        
        fig = go.Figure()
        
        chart_colors = colors['primary'][:4]
        for i, row in perf_df.iterrows():
            fig.add_trace(go.Scatter(
                x=[row['Risk']],
                y=[row['Performance']],
                mode='markers',
                marker=dict(
                    size=row['Value']/10,
                    color=chart_colors[i],
                    line=dict(width=2, color=colors['text'])
                ),
                name=row['Institution'],
                text=row['Institution'],
                hovertemplate=f"<b>{row['Institution']}</b><br>" +
                             f"Performance: {row['Performance']}<br>" +
                             f"Risk Level: {row['Risk']}<br>" +
                             f"Value: €{row['Value']}M<extra></extra>"
            ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Risk Level', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                range=[1.5, 3.8],
                tickfont=dict(color=colors['text'], size=13)
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Performance Score', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                range=[80, 100],
                tickfont=dict(color=colors['text'], size=13)
            ),
            margin=dict(l=70, r=140, t=40, b=60),
            height=380,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Best Performance", "UK", "95 score")
        with col_b:
            st.metric("Lowest Risk", "UK", "2.1 level")
    
    st.markdown("---")
    
    # Summary
    st.markdown("### Executive Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Regulatory Excellence**")
        st.success(f"**{lcr_data['LCR_Ratio'].mean():.1%}** Average LCR")
        st.success("**100%** Compliance")
        st.success("**€5.0B** HQLA")
        
    with col2:
        st.markdown("**Performance Trends**")
        
        colors = get_colors()
        
        trend_df = pd.DataFrame({
            'Month': ['Jul', 'Aug', 'Sep'],
            'Score': [88, 91, 94],
            'Target': [90, 90, 90]
        })
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=trend_df['Month'],
            y=trend_df['Score'],
            mode='lines+markers',
            name='Actual',
            line=dict(color=colors['primary'][2], width=3),
            marker=dict(size=10)
        ))
        fig.add_trace(go.Scatter(
            x=trend_df['Month'],
            y=trend_df['Target'],
            mode='lines',
            name='Target',
            line=dict(color=colors['primary'][3], width=2, dash='dash')
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=13),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(color=colors['text'], size=13)
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Score', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                range=[85, 98],
                tickfont=dict(color=colors['text'], size=13)
            ),
            margin=dict(l=60, r=20, t=20, b=50),
            height=220,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Trend", "+6 points", "Improving")
        
    with col3:
        st.markdown("**Action Items**")
        st.error("• Review high-value exceptions")
        st.warning("• Q4 stress test prep")
        st.info("• Advanced analytics evaluation")

elif selected_page == "Liquidity Management":
    st.markdown("## Liquidity Coverage Ratio Management")
    
    colors = get_colors()
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Average LCR", f"{lcr_data['LCR_Ratio'].mean():.1%}", "+29.9% buffer")
    col2.metric("Compliant Entities", "4/4", "100%")
    col3.metric("Total HQLA", "€5.0B", "+€200M YoY")
    col4.metric("Min Requirement", "100%", "Basel III")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### LCR Stress Testing Performance")
        
        # More realistic stress testing with varied institutional responses
        stress_df = pd.DataFrame({
            'Scenario': ['Current', 'Mild Stress', 'Moderate Stress', 'Severe Stress'],
            'UK': [135.2, 131.8, 126.5, 119.2],      # UK: More resilient, gradual decline
            'US': [128.7, 119.5, 108.3, 102.8],      # US: Steeper decline, more volatile
            'DE': [124.3, 121.1, 118.5, 115.2],      # DE: Most stable, conservative
            'FR': [131.5, 124.2, 114.8, 106.5]       # FR: Moderate decline, mid-volatility
        })
        
        fig = go.Figure()
        
        institutions = ['UK', 'US', 'DE', 'FR']
        chart_colors = colors['primary'][:4]
        
        # Create area chart with fills for better visual impact
        for i, inst in enumerate(institutions):
            fig.add_trace(go.Scatter(
                x=stress_df['Scenario'],
                y=stress_df[inst],
                mode='lines+markers',
                name=f'MegaBank {inst}',
                line=dict(color=chart_colors[i], width=3),
                marker=dict(size=10, symbol='circle'),
                fill='tonexty' if i > 0 else None,
                fillcolor=f'rgba({int(chart_colors[i][1:3], 16)}, {int(chart_colors[i][3:5], 16)}, {int(chart_colors[i][5:7], 16)}, 0.1)',
                hovertemplate=f'<b>MegaBank {inst}</b><br>Scenario: %{{x}}<br>LCR: %{{y:.1f}}%<extra></extra>'
            ))
        
        # Add regulatory minimum area
        fig.add_trace(go.Scatter(
            x=stress_df['Scenario'],
            y=[100, 100, 100, 100],
            mode='lines',
            name='Regulatory Min (100%)',
            line=dict(color='#ef4444', width=3, dash='dash'),
            fill='tozeroy',
            fillcolor='rgba(239, 68, 68, 0.05)'
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(size=13, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='LCR Ratio (%)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                range=[95, 140],
                tickfont=dict(color=colors['text'], size=13)
            ),
            margin=dict(l=70, r=40, t=40, b=100),
            height=380,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.38,
                xanchor="center",
                x=0.5,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with col2:
        st.markdown("### LCR Historical Trend & 6-Month Forecast")
        
        # Historical actuals (last 6 months) + 6 month forecast with confidence intervals
        periods = ['Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar', 'Apr', 'May']
        
        # Historical data with forecast central line and confidence bands
        historical_data = {
            'UK': {
                'actuals': [132.5, 133.2, 133.8, 134.5, 134.9, 135.2],
                'forecast_center': [135.8, 136.4, 137.0, 137.6, 138.2, 138.8],
                'forecast_upper': [136.5, 137.8, 139.2, 140.5, 141.8, 143.0],
                'forecast_lower': [135.1, 135.0, 134.8, 134.7, 134.6, 134.6]
            },
            'US': {
                'actuals': [126.1, 126.8, 127.3, 127.9, 128.3, 128.7],
                'forecast_center': [129.2, 129.8, 130.4, 131.0, 131.6, 132.2],
                'forecast_upper': [130.5, 132.1, 133.8, 135.4, 137.0, 138.5],
                'forecast_lower': [127.9, 127.5, 127.0, 126.6, 126.2, 125.9]
            },
            'DE': {
                'actuals': [122.8, 123.2, 123.6, 123.9, 124.1, 124.3],
                'forecast_center': [124.7, 125.2, 125.7, 126.2, 126.7, 127.2],
                'forecast_upper': [125.5, 126.8, 128.2, 129.5, 130.8, 132.0],
                'forecast_lower': [123.9, 123.6, 123.2, 122.9, 122.6, 122.4]
            },
            'FR': {
                'actuals': [129.8, 130.3, 130.7, 131.0, 131.3, 131.5],
                'forecast_center': [131.9, 132.4, 132.9, 133.4, 133.9, 134.4],
                'forecast_upper': [133.2, 134.8, 136.5, 138.1, 139.7, 141.2],
                'forecast_lower': [130.6, 130.0, 129.3, 128.7, 128.1, 127.6]
            }
        }
        
        fig = go.Figure()
        chart_colors = colors['primary'][:4]
        institutions = ['UK', 'US', 'DE', 'FR']
        
        for i, inst in enumerate(institutions):
            data = historical_data[inst]
            forecast_periods = periods[5:]  # Dec onwards
            
            # Historical line (solid)
            fig.add_trace(go.Scatter(
                x=periods[:6],
                y=data['actuals'],
                mode='lines+markers',
                name=f'MegaBank {inst}',
                line=dict(color=chart_colors[i], width=3),
                marker=dict(size=7, symbol='circle'),
                showlegend=True,
                hovertemplate=f'<b>MegaBank {inst}</b><br>%{{x}} (Actual)<br>LCR: %{{y:.1f}}%<extra></extra>'
            ))
            
            # Upper confidence bound (invisible line for fill)
            fig.add_trace(go.Scatter(
                x=forecast_periods,
                y=data['forecast_upper'],
                mode='lines',
                line=dict(width=0),
                showlegend=False,
                hoverinfo='skip'
            ))
            
            # Forecast center line (dashed)
            fig.add_trace(go.Scatter(
                x=forecast_periods,
                y=data['forecast_center'],
                mode='lines',
                name=f'{inst} Forecast',
                line=dict(color=chart_colors[i], width=2.5, dash='dash'),
                showlegend=False,
                hovertemplate=f'<b>MegaBank {inst}</b><br>%{{x}} (Forecast)<br>LCR: %{{y:.1f}}%<extra></extra>'
            ))
            
            # Lower confidence bound with fill to upper
            fig.add_trace(go.Scatter(
                x=forecast_periods,
                y=data['forecast_lower'],
                mode='lines',
                line=dict(width=0),
                fillcolor=f'rgba({int(chart_colors[i][1:3], 16)}, {int(chart_colors[i][3:5], 16)}, {int(chart_colors[i][5:7], 16)}, 0.25)',
                fill='tonexty',
                showlegend=False,
                hovertemplate=f'<b>MegaBank {inst}</b><br>%{{x}} (Range)<br>LCR: %{{y:.1f}}%<extra></extra>'
            ))
        
        # Add regulatory minimum
        fig.add_trace(go.Scatter(
            x=periods,
            y=[100] * 12,
            mode='lines',
            name='Regulatory Min',
            line=dict(color='#ef4444', width=2, dash='dot'),
            hovertemplate='<b>Regulatory Minimum</b><br>100%<extra></extra>'
        ))
        
        # Add vertical line to separate actuals from forecast
        fig.add_vline(
            x=5.5,
            line_dash="solid",
            line_color=f"rgba(255, 255, 255, 0.3)" if st.session_state.theme == 'dark' else "rgba(0, 0, 0, 0.2)",
            line_width=2,
            annotation_text="Forecast →",
            annotation_position="top",
            annotation_font_color=colors['text']
        )
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(size=13, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='LCR Ratio (%)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                range=[118, 148],
                tickfont=dict(color=colors['text'], size=13)
            ),
            margin=dict(l=70, r=160, t=40, b=70),
            height=380,
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                bgcolor=colors['legend_bg'],
                bordercolor=colors['grid'],
                borderwidth=1,
                font=dict(color=colors['text'], size=12)
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Add legend explanation
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**●** Solid line = Historical actuals | **- -** Dashed = Forecast")
        with col_b:
            st.markdown("**Shaded area** = 80% confidence interval")
    
    st.markdown("---")
    
    # Additional Liquidity visualizations
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("### HQLA Composition by Asset Class")
        
        colors = get_colors()
        
        # HQLA breakdown
        hqla_df = pd.DataFrame({
            'Asset Class': ['Level 1: Gov Bonds', 'Level 1: Cash', 'Level 2A: Corp Bonds', 
                           'Level 2A: Covered Bonds', 'Level 2B: RMBS'],
            'Amount': [2.8, 1.2, 0.6, 0.3, 0.1]
        })
        
        fig = go.Figure(go.Bar(
            x=hqla_df['Amount'],
            y=hqla_df['Asset Class'],
            orientation='h',
            text=[f"€{amt}B" for amt in hqla_df['Amount']],
            textposition='outside',
            textfont=dict(size=14, color=colors['text'], family='DM Sans', weight=700),
            marker=dict(color=colors['primary'][:5]),
            hovertemplate='<b>%{y}</b><br>Amount: €%{x}B<extra></extra>',
            cliponaxis=False
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Amount (€B)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=13),
                range=[0, 3.2]  # Extended to accommodate the €2.8B label
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(color=colors['text'], size=12)
            ),
            margin=dict(l=200, r=80, t=40, b=70),  # Increased right margin from 60 to 80
            height=380,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.markdown("### Liquidity Stress Cascade")
        
        # Advanced sankey-style flow diagram showing stress progression
        scenarios = ['Base', '30-Day', '90-Day', 'Severe']
        
        # Calculate totals and growth rates
        retail = [0.8, 1.2, 1.8, 2.5]
        wholesale = [1.5, 2.8, 4.2, 6.1]
        secured = [0.3, 0.7, 1.1, 1.6]
        contingent = [0.2, 0.5, 0.9, 1.4]
        totals = [sum(x) for x in zip(retail, wholesale, secured, contingent)]
        
        fig = go.Figure()
        
        # Create area chart with cumulative view
        fig.add_trace(go.Scatter(
            x=scenarios,
            y=retail,
            name='Retail',
            mode='lines',
            line=dict(width=0.5, color=colors['primary'][0]),
            stackgroup='one',
            fillcolor=f'rgba({int(colors["primary"][0][1:3], 16)}, {int(colors["primary"][0][3:5], 16)}, {int(colors["primary"][0][5:7], 16)}, 0.7)',
            hovertemplate='<b>Retail</b><br>%{x}: €%{y:.1f}B<extra></extra>'
        ))
        
        fig.add_trace(go.Scatter(
            x=scenarios,
            y=wholesale,
            name='Wholesale',
            mode='lines',
            line=dict(width=0.5, color=colors['primary'][1]),
            stackgroup='one',
            fillcolor=f'rgba({int(colors["primary"][1][1:3], 16)}, {int(colors["primary"][1][3:5], 16)}, {int(colors["primary"][1][5:7], 16)}, 0.7)',
            hovertemplate='<b>Wholesale</b><br>%{x}: €%{y:.1f}B<extra></extra>'
        ))
        
        fig.add_trace(go.Scatter(
            x=scenarios,
            y=secured,
            name='Secured',
            mode='lines',
            line=dict(width=0.5, color=colors['primary'][2]),
            stackgroup='one',
            fillcolor=f'rgba({int(colors["primary"][2][1:3], 16)}, {int(colors["primary"][2][3:5], 16)}, {int(colors["primary"][2][5:7], 16)}, 0.7)',
            hovertemplate='<b>Secured</b><br>%{x}: €%{y:.1f}B<extra></extra>'
        ))
        
        fig.add_trace(go.Scatter(
            x=scenarios,
            y=contingent,
            name='Contingent',
            mode='lines',
            line=dict(width=0.5, color=colors['primary'][3]),
            stackgroup='one',
            fillcolor=f'rgba({int(colors["primary"][3][1:3], 16)}, {int(colors["primary"][3][3:5], 16)}, {int(colors["primary"][3][5:7], 16)}, 0.7)',
            hovertemplate='<b>Contingent</b><br>%{x}: €%{y:.1f}B<extra></extra>'
        ))
        
        # Add total line overlay
        fig.add_trace(go.Scatter(
            x=scenarios,
            y=totals,
            name='Total Outflow',
            mode='lines+markers+text',
            line=dict(color='#ef4444', width=3, dash='dash'),
            marker=dict(size=10, symbol='diamond'),
            text=[f'€{t:.1f}B' for t in totals],
            textposition='top center',
            textfont=dict(size=13, color=colors['text'], weight=700),
            hovertemplate='<b>Total</b><br>%{x}: €%{y:.1f}B<extra></extra>'
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(size=13, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Cumulative Outflow (€B)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=13)
            ),
            margin=dict(l=70, r=160, t=60, b=60),
            height=400,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=11)
            ),
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)

elif selected_page == "Reconciliation":
    st.markdown("## Reconciliation Management")
    
    colors = get_colors()
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Avg Recon Rate", f"{recon_data['Reconciliation_Rate'].mean():.1%}", "+1.2%")
    col2.metric("Total Exceptions", f"{recon_data['Exceptions'].sum()}", "Open")
    col3.metric("Auto-Reconciled", "94.5%", "STP rate")
    col4.metric("Manual Review", "5.5%", "Attention needed")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Performance Trends")
        
        trend_df = pd.DataFrame({
            'Month': ['Jul', 'Aug', 'Sep', 'Oct', 'Nov'],
            'UK': [96.2, 96.8, 97.4, 97.8, 98.1],
            'US': [92.5, 94.1, 95.8, 96.5, 97.2],
            'DE': [97.0, 96.5, 97.1, 96.8, 97.3],
            'FR': [94.8, 95.2, 96.0, 96.7, 97.1]
        })
        
        fig = px.line(trend_df, x='Month', y=['UK', 'US', 'DE', 'FR'],
                     color_discrete_sequence=colors['primary'])
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(color=colors['text'], size=13)
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Reconciliation Rate (%)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=13)
            ),
            margin=dict(l=70, r=140, t=20, b=50),
            height=320,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        fig.update_traces(line=dict(width=3))
        st.plotly_chart(fig, use_container_width=True)
        
    with col2:
        st.markdown("### Exception Root Cause Analysis")
        
        # Sunburst chart showing exception hierarchy
        labels = ['Total Exceptions', 
                  'Amount Mismatch', 'Missing Data', 'Format Error', 'Timing Issue',
                  'AM-UK', 'AM-US', 'AM-DE',
                  'MD-UK', 'MD-US', 'MD-FR',
                  'FE-US', 'FE-DE',
                  'TI-FR']
        
        parents = ['',
                   'Total Exceptions', 'Total Exceptions', 'Total Exceptions', 'Total Exceptions',
                   'Amount Mismatch', 'Amount Mismatch', 'Amount Mismatch',
                   'Missing Data', 'Missing Data', 'Missing Data',
                   'Format Error', 'Format Error',
                   'Timing Issue']
        
        values = [8,
                  3, 3, 1, 1,
                  1, 1, 1,
                  1, 1, 1,
                  0.5, 0.5,
                  1]
        
        colors_map = {
            'Total Exceptions': colors['primary'][0],
            'Amount Mismatch': colors['primary'][1],
            'Missing Data': colors['primary'][2],
            'Format Error': colors['primary'][3],
            'Timing Issue': colors['primary'][4]
        }
        
        fig = go.Figure(go.Sunburst(
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(
                line=dict(color=colors['background'], width=2)
            ),
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>%{percentParent}<extra></extra>'
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=13),
            margin=dict(l=30, r=30, t=50, b=30),
            height=370
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Additional Reconciliation visualizations
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("### Reconciliation Time by Type")
        
        colors = get_colors()
        
        types = ['Wire Transfers', 'Securities', 'FX Trades', 'Derivatives', 'Cash']
        actual = [12, 25, 18, 35, 8]
        target = [15, 30, 20, 40, 10]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=types,
            y=actual,
            name='Actual Time',
            marker=dict(color=colors['primary'][0]),
            text=[f"{v}m" for v in actual],
            textposition='outside',
            textfont=dict(size=13, color=colors['text'], weight=700),
            hovertemplate='<b>%{x}</b><br>Time: %{y} min<extra></extra>'
        ))
        
        fig.add_trace(go.Scatter(
            x=types,
            y=target,
            name='Target SLA',
            mode='markers+lines',
            marker=dict(size=10, color='#ef4444', symbol='diamond'),
            line=dict(color='#ef4444', width=2, dash='dash'),
            hovertemplate='<b>Target</b><br>%{y} min<extra></extra>'
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickangle=-20,
                tickfont=dict(size=12, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Time (Minutes)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=13),
                range=[0, 45]
            ),
            margin=dict(l=70, r=140, t=60, b=100),
            height=380,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.markdown("### Exception Resolution Trend")
        
        months = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov']
        
        fig = go.Figure()
        
        categories = ['Same Day', 'Next Day', '3+ Days']
        data_vals = [[45, 48, 52, 55, 58, 62, 65, 68],
                     [30, 31, 29, 28, 27, 26, 24, 22],
                     [25, 21, 19, 17, 15, 12, 11, 10]]
        
        for i, (cat, vals) in enumerate(zip(categories, data_vals)):
            fig.add_trace(go.Scatter(
                x=months,
                y=vals,
                mode='lines+markers',
                name=cat,
                line=dict(color=colors['primary'][i], width=3),
                marker=dict(size=8),
                stackgroup='one',
                groupnorm='percent',
                hovertemplate=f'<b>{cat}</b><br>%{{x}}: %{{y:.0f}}%<extra></extra>'
            ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(size=13, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Resolution %', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=13),
                ticksuffix='%'
            ),
            margin=dict(l=70, r=140, t=40, b=60),
            height=380,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)

elif selected_page == "Risk & Stress Testing":
    st.markdown("## Risk & Stress Testing")
    
    colors = get_colors()
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Portfolio VaR", f"€{risk_data['VaR_95'].mean():.1f}M", "95% confidence")
    col2.metric("Stress Loss", f"€{risk_data['Stress_Loss'].mean():.1f}M", "Adverse")
    col3.metric("Risk Appetite", "67%", "Within limits")
    col4.metric("CET1 Ratio", "18.2%", "Strong capital")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Multi-Factor Risk Waterfall")
        
        # Waterfall chart showing risk composition
        fig = go.Figure(go.Waterfall(
            name="Risk Breakdown",
            orientation="v",
            measure=["relative", "relative", "relative", "relative", "relative", "total"],
            x=["Base VaR", "Credit Risk", "Market Risk", "Operational Risk", "Liquidity Risk", "Total Portfolio VaR"],
            textposition="outside",
            text=["+15.2M", "+5.8M", "+2.3M", "+1.5M", "+0M", "24.8M"],
            textfont=dict(size=15, color=colors['text'], family='DM Sans', weight=700),
            y=[15.2, 5.8, 2.3, 1.5, 0, 24.8],
            connector={"line": {"color": colors['grid']}},
            decreasing={"marker": {"color": "#ef4444"}},
            increasing={"marker": {"color": colors['primary'][0]}},
            totals={"marker": {"color": colors['primary'][4]}},
            cliponaxis=False  # Allow text to go outside plot area
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                tickangle=-45,
                tickfont=dict(size=13, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='VaR Contribution (€M)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=13),
                range=[0, 28]  # Extended range to show all labels
            ),
            margin=dict(l=60, r=40, t=80, b=120),
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Total Portfolio VaR", "€24.8M", "-8% vs last month")
        with col_b:
            st.metric("Risk Limit Utilization", "67%", "Within bounds")
        
    with col2:
        st.markdown("### Risk Appetite Framework")
        
        # Radar chart showing risk appetite across different categories
        categories = ['Credit Risk', 'Market Risk', 'Operational Risk', 
                     'Liquidity Risk', 'Concentration Risk', 'Strategic Risk']
        
        fig = go.Figure()
        
        # Actual utilization
        fig.add_trace(go.Scatterpolar(
            r=[75, 70, 60, 63, 45, 55],
            theta=categories,
            fill='toself',
            name='Current Utilization',
            line=dict(color=colors['primary'][1], width=2),
            fillcolor=f'rgba({int(colors["primary"][1][1:3], 16)}, {int(colors["primary"][1][3:5], 16)}, {int(colors["primary"][1][5:7], 16)}, 0.3)'
        ))
        
        # Risk appetite limit
        fig.add_trace(go.Scatterpolar(
            r=[100, 100, 100, 100, 100, 100],
            theta=categories,
            fill='toself',
            name='Risk Appetite Limit',
            line=dict(color=colors['primary'][0], width=2, dash='dash'),
            fillcolor='rgba(59, 130, 246, 0.1)'
        ))
        
        # Warning threshold
        fig.add_trace(go.Scatterpolar(
            r=[85, 85, 85, 85, 85, 85],
            theta=categories,
            name='Warning Threshold',
            line=dict(color='#f59e0b', width=1, dash='dot'),
            mode='lines'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 110],
                    gridcolor=colors['grid'],
                    tickfont=dict(size=13, color=colors['text'])
                ),
                angularaxis=dict(
                    gridcolor=colors['grid'],
                    tickfont=dict(size=13, color=colors['text'])
                ),
                bgcolor=colors['background']
            ),
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=13),
            margin=dict(l=80, r=80, t=50, b=50),
            height=380,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.18,
                xanchor="center",
                x=0.5,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Additional Risk visualizations
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("### Credit Risk by Sector")
        
        colors = get_colors()
        
        sectors = ['Financial', 'Real Estate', 'Manufacturing', 'Energy', 'Tech', 'Healthcare']
        exposure = [850, 620, 480, 390, 320, 240]
        utilization = [68, 72, 55, 85, 42, 38]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=sectors,
            y=exposure,
            name='Exposure (€M)',
            marker=dict(color=colors['primary'][0]),
            text=[f"€{v}M" for v in exposure],
            textposition='outside',
            textfont=dict(size=13, color=colors['text'], weight=700),
            yaxis='y',
            cliponaxis=False,  # Allow text outside plot area
            hovertemplate='<b>%{x}</b><br>€%{y}M<extra></extra>'
        ))
        
        fig.add_trace(go.Scatter(
            x=sectors,
            y=utilization,
            name='Limit Util %',
            mode='lines+markers',
            marker=dict(size=10, color='#f59e0b', symbol='diamond'),
            line=dict(color='#f59e0b', width=3),
            yaxis='y2',
            hovertemplate='<b>%{x}</b><br>%{y}%<extra></extra>'
        ))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickangle=-25,
                tickfont=dict(size=11, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='Exposure (€M)', font=dict(size=14, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=12),
                range=[0, 950]  # Extended range to show all labels
            ),
            yaxis2=dict(
                title=dict(text='Utilization %', font=dict(size=14, color='#f59e0b', family='DM Sans', weight=700)),
                tickfont=dict(color='#f59e0b', size=12),
                overlaying='y',
                side='right',
                range=[0, 100]
            ),
            margin=dict(l=70, r=70, t=70, b=100),
            height=420,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="center",
                x=0.5,
                orientation='h',
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.markdown("### CET1 Stress Scenarios")
        
        scenarios_list = ['Baseline', 'Mild Adverse', 'Adverse', 'Severe']
        cet1_vals = [18.5, 16.8, 14.2, 11.5]
        
        fig = go.Figure()
        
        for i, (scenario, val) in enumerate(zip(scenarios_list, cet1_vals)):
            fig.add_trace(go.Scatter(
                x=['Start', 'End'],
                y=[18.2, val],
                mode='lines+markers',
                name=scenario,
                line=dict(color=colors['primary'][i], width=3),
                marker=dict(size=12),
                hovertemplate=f'<b>{scenario}</b><br>%{{y:.1f}}%<extra></extra>'
            ))
        
        fig.add_hline(y=10.5, line_dash="dash", line_color='#ef4444', line_width=2,
                     annotation_text="Regulatory Min", annotation_position="right",
                     annotation_font=dict(color='#ef4444', size=11))
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['paper'],
            font=dict(color=colors['text'], family='DM Sans', size=14),
            xaxis=dict(
                gridcolor=colors['grid'],
                title='',
                tickfont=dict(size=13, color=colors['text'])
            ),
            yaxis=dict(
                gridcolor=colors['grid'],
                title=dict(text='CET1 Ratio (%)', font=dict(size=15, color=colors['text'], family='DM Sans', weight=700)),
                tickfont=dict(color=colors['text'], size=13),
                range=[10, 20]
            ),
            margin=dict(l=70, r=120, t=40, b=60),
            height=400,
            showlegend=True,
            legend=dict(
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=0.02,
                bgcolor=colors['legend_bg'],
                font=dict(color=colors['text'], size=12)
            )
        )
        st.plotly_chart(fig, use_container_width=True)

elif selected_page == "FinRisk AI Chat":
    st.markdown("## FinRisk AI Chat")
    st.markdown("**Financial Risk Intelligence Assistant**")
    st.info("Connected to BIRD ECB Demo Genie Space")
    
    # Initialize chat
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    st.markdown("---")
    
    # Display chat history
    if st.session_state.chat_history:
        for chat in st.session_state.chat_history:
            if chat["type"] == "user":
                with st.chat_message("user"):
                    st.markdown(chat["content"])
            elif chat["type"] == "thinking":
                # Show AI thinking process
                with st.expander("**AI Reasoning Process**", expanded=False):
                    st.markdown("##### Thought Process")
                    st.markdown(chat.get("thoughts", "Analyzing your question..."))
                    st.markdown("---")
                    st.markdown("##### Execution Plan")
                    steps = chat.get("plan", [])
                    for i, step in enumerate(steps, 1):
                        st.markdown(f"**{i}.** {step}")
            else:
                with st.chat_message("assistant"):
                    st.markdown(chat["content"])
    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**Liquidity**\n- LCR ratios\n- HQLA composition\n- Buffers")
        with col2:
            st.markdown("**Operations**\n- Reconciliation\n- Exceptions\n- Automation")
        with col3:
            st.markdown("**Risk**\n- VaR metrics\n- Stress tests\n- Compliance")
    
    # Chat input
    user_input = st.chat_input("Ask FinRisk AI a question...")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("LCR Status", use_container_width=True):
            question = "What is our current LCR status?"
            st.session_state.chat_history.append({"type": "user", "content": question})
            
            # Progressive thinking process
            status_placeholder = st.empty()
            
            # Step 1: Understanding the question
            status_placeholder.info("Understanding your question...")
            time.sleep(1.2)
            
            # Step 2: Formulating thoughts
            status_placeholder.info("Formulating analysis approach...")
            time.sleep(1.5)
            thinking = {
                "type": "thinking",
                "thoughts": "I need to analyze the LCR (Liquidity Coverage Ratio) data to provide a comprehensive status update. This requires examining current ratios, comparing against regulatory requirements, and identifying any institutions that need attention.",
                "plan": [
                    "Query LCR data from the liquidity management tables",
                    "Calculate average LCR across all institutions",
                    "Compare against 100% regulatory minimum",
                    "Identify outliers or institutions below target",
                    "Provide actionable insights and recommendations"
                ]
            }
            st.session_state.chat_history.append(thinking)
            
            # Step 3: Building execution plan
            status_placeholder.info("Creating execution plan...")
            time.sleep(1.3)
            
            # Step 4: Querying data
            status_placeholder.info("Querying liquidity data...")
            time.sleep(1.5)
            
            # Step 5: Analyzing
            status_placeholder.info("Analyzing results...")
            time.sleep(1.4)
            
            # Step 6: Generating response
            status_placeholder.info("Generating response...")
            time.sleep(1.0)
            
            answer = get_intelligent_response(question, lcr_data, recon_data, risk_data, time_series_data)
            status_placeholder.empty()
            st.session_state.chat_history.append({"type": "assistant", "content": answer})
            st.rerun()
    
    with col2:
        if st.button("Exceptions", use_container_width=True):
            question = "How many exceptions need attention?"
            st.session_state.chat_history.append({"type": "user", "content": question})
            
            # Progressive thinking process
            status_placeholder = st.empty()
            
            status_placeholder.info("Understanding your question...")
            time.sleep(2.1)
            
            status_placeholder.info("Formulating analysis approach...")
            time.sleep(2.3)
            thinking = {
                "type": "thinking",
                "thoughts": "I need to review the reconciliation data to identify the total number of exceptions and categorize them by severity and type. This will help prioritize which exceptions require immediate attention.",
                "plan": [
                    "Access reconciliation exception database",
                    "Count total open exceptions",
                    "Classify by type (amount mismatch, missing data, etc.)",
                    "Assess severity and business impact",
                    "Provide prioritized action items"
                ]
            }
            st.session_state.chat_history.append(thinking)
            
            status_placeholder.info("Creating execution plan...")
            time.sleep(2.0)
            
            status_placeholder.info("Querying reconciliation data...")
            time.sleep(2.5)
            
            status_placeholder.info("Analyzing exceptions...")
            time.sleep(2.2)
            
            status_placeholder.info("Generating response...")
            time.sleep(1.8)
            
            answer = get_intelligent_response(question, lcr_data, recon_data, risk_data, time_series_data)
            status_placeholder.empty()
            
            # Stream the response
            response_placeholder = st.empty()
            words = answer.split()
            displayed_text = ""
            
            for i, word in enumerate(words):
                displayed_text += word + " "
                if i < 5:
                    delay = 0.12
                elif '.' in word or ',' in word or '!' in word or '?' in word:
                    delay = 0.15
                else:
                    delay = 0.05
                
                with response_placeholder.container():
                    with st.chat_message("assistant"):
                        st.markdown(displayed_text + "▊")
                time.sleep(delay)
            
            response_placeholder.empty()
            st.session_state.chat_history.append({"type": "assistant", "content": answer})
            st.rerun()
    
    with col3:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    
    # Process input
    if user_input and user_input.strip():
        st.session_state.chat_history.append({"type": "user", "content": user_input.strip()})
        
        # Progressive multi-stage thinking process
        status_placeholder = st.empty()
        
        # Stage 1: Understanding (2-2.5s)
        status_placeholder.info("Understanding your question...")
        time.sleep(2.2)
        
        # Stage 2: Context analysis (2-2.5s)
        status_placeholder.info("Analyzing question context...")
        time.sleep(2.3)
        
        # Generate contextual thinking based on query keywords
        query_lower = user_input.lower()
        
        if any(word in query_lower for word in ['lcr', 'liquidity', 'ratio', 'coverage']):
            thoughts = "I need to analyze liquidity metrics, focusing on LCR ratios, HQLA composition, and stress scenarios to provide comprehensive insights."
            plan = [
                "Access liquidity coverage ratio data",
                "Review HQLA (High-Quality Liquid Assets) composition",
                "Analyze stress test scenarios",
                "Compare against regulatory requirements",
                "Provide strategic recommendations"
            ]
            data_source = "liquidity management"
        elif any(word in query_lower for word in ['risk', 'var', 'stress', 'capital']):
            thoughts = "I need to examine risk metrics including VaR, stress test results, and capital adequacy to assess the institution's risk profile."
            plan = [
                "Query risk management database",
                "Calculate Value at Risk (VaR) metrics",
                "Review stress test scenarios",
                "Assess capital adequacy ratios",
                "Identify risk mitigation strategies"
            ]
            data_source = "risk management"
        elif any(word in query_lower for word in ['reconciliation', 'exception', 'match', 'error']):
            thoughts = "I need to investigate reconciliation data, exception patterns, and processing times to identify operational inefficiencies."
            plan = [
                "Access reconciliation management system",
                "Identify open exceptions and their types",
                "Analyze resolution times and SLA compliance",
                "Categorize by severity and impact",
                "Recommend process improvements"
            ]
            data_source = "reconciliation"
        else:
            thoughts = "I'm analyzing your question to understand the context and determine which BIRD ECB datasets and metrics are most relevant for providing an accurate, actionable answer."
            plan = [
                "Parse and understand the question context",
                "Identify relevant data sources (LCR, Risk, Reconciliation)",
                "Query appropriate tables and metrics",
                "Synthesize insights from multiple data points",
                "Provide comprehensive, actionable response"
            ]
            data_source = "multiple databases"
        
        # Stage 3: Formulating approach (2-2.5s)
        status_placeholder.info("Formulating analysis approach...")
        time.sleep(2.4)
        
        thinking = {
            "type": "thinking",
            "thoughts": thoughts,
            "plan": plan
        }
        st.session_state.chat_history.append(thinking)
        
        # Stage 4: Building plan (1.8-2.2s)
        status_placeholder.info("📋 Building execution plan...")
        time.sleep(2.0)
        
        # Stage 5: Querying data (2.5-3.0s)
        status_placeholder.info(f"Querying {data_source} data...")
        time.sleep(2.7)
        
        # Stage 6: Processing (2-2.5s)
        status_placeholder.info("⚙️ Processing and analyzing results...")
        time.sleep(2.3)
        
        # Stage 7: Synthesizing (2-2.5s)
        status_placeholder.info("🧩 Synthesizing insights...")
        time.sleep(2.1)
        
        # Stage 8: Generating response (1.5-2s)
        status_placeholder.info("Generating comprehensive response...")
        time.sleep(1.8)
        
        answer = get_intelligent_response(user_input, lcr_data, recon_data, risk_data, time_series_data)
        status_placeholder.empty()
        
        # Stream the response word by word with typing effect
        response_placeholder = st.empty()
        words = answer.split()
        displayed_text = ""
        
        for i, word in enumerate(words):
            displayed_text += word + " "
            
            # Variable typing speed for realism
            if i < 5:
                delay = 0.12  # Slower at start
            elif i < 10:
                delay = 0.08  # Medium speed
            elif '.' in word or '!' in word or '?' in word:
                delay = 0.18  # Longer pause at sentence end
            elif ',' in word or ':' in word or ';' in word:
                delay = 0.12  # Medium pause at punctuation
            elif i > len(words) - 10:
                delay = 0.10  # Slightly slower at end
            else:
                delay = 0.05  # Fast in middle
            
            # Display with blinking cursor
            with response_placeholder.container():
                with st.chat_message("assistant"):
                    st.markdown(displayed_text + "▊")
            time.sleep(delay)
        
        # Remove cursor and show final text
        response_placeholder.empty()
        st.session_state.chat_history.append({"type": "assistant", "content": answer})
        st.rerun()

# ============================================================================
# SIDEBAR
# ============================================================================

st.sidebar.markdown("## System Status")
st.sidebar.markdown('<span class="badge badge-success">All Systems Operational</span>', unsafe_allow_html=True)
st.sidebar.markdown('<span class="badge badge-info">Databricks Connected</span>', unsafe_allow_html=True)
st.sidebar.markdown('<span class="badge badge-purple">Genie AI Active</span>', unsafe_allow_html=True)

st.sidebar.metric("Data Freshness", "< 5 min")
st.sidebar.metric("System Uptime", "99.9%")

st.sidebar.markdown("---")
st.sidebar.markdown("**🔗 Quick Links**")
st.sidebar.markdown(
    "[BIRD ECB Demo Genie](https://adb-984752964297111.11.azuredatabricks.net/genie/rooms/01f07e9fd0ca1074ba3fd420768448d3?o=984752964297111)", 
    unsafe_allow_html=True
)

