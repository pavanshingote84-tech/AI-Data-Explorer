
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from app_pages.help_guide import render_help_guide
from app_pages.chat_with_data import render_chat_with_data
from app_pages.chat_history import render_chat_history
from app_pages.export_center import render_export_center
from app_pages.report_generation import render_report_generation
from app_pages.chat_with_data import render_chat_with_data
from app_pages.data_visualization import render_data_visualization
from pathlib import Path
from app_pages.upload_data import render_upload_data
from app_pages.data_management import render_data_management
from app_pages.data_cleaning import render_data_cleaning
from app_pages.sql_query_lab import render_sql_query_lab
from core.storage import initialize_database, load_all_datasets
from app_pages.settings import render_settings, load_settings
from app_pages.sql_query_lab import render_sql_query_lab

# ==========================================
# AI DATA EXPLORER - FINAL DASHBOARD
# ==========================================

BASE_DIR = Path(__file__).parent
CSS_FILE = BASE_DIR / "assets" / "style.css"

st.set_page_config(
    page_title="AI DATA EXPLORER",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# LOAD CSS
# ==========================================

APP_SETTINGS = load_settings()


if CSS_FILE.exists():
    with open(CSS_FILE, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

# Apply saved appearance preferences.
_theme = APP_SETTINGS.get("theme", "Midnight Purple")
_font = {"Small": "13px", "Medium": "15px", "Large": "17px"}.get(APP_SETTINGS.get("font_size"), "15px")
if _theme == "Light":
    _bg, _panel, _fg, _muted, _accent = "#F4F7FB", "#FFFFFF", "#172033", "#526078", "#2563EB"
elif _theme == "Dark Blue":
    _bg, _panel, _fg, _muted, _accent = "#081426", "#10213A", "#E8F0FF", "#A9BCD8", "#38BDF8"
else:
    _bg, _panel, _fg, _muted, _accent = "#100B1D", "#1B1230", "#F4EEFF", "#B9A5D5", "#A78BFA"
_sidebar_width = "250px" if APP_SETTINGS.get("sidebar_style") == "Expanded" else "205px"
st.markdown(f"""<style>
.stApp {{ background-color:{_bg}; color:{_fg}; font-size:{_font}; }}
[data-testid="stSidebar"] {{ background-color:{_panel}; min-width:{_sidebar_width}; max-width:{_sidebar_width}; }}
[data-testid="stHeader"] {{ background-color:{_bg}; }}
.stApp p, .stApp label, .stApp span {{ font-size: inherit; }}
</style>""", unsafe_allow_html=True)

# ==========================================
# BRANDING AND NAVIGATION
# ==========================================

MAIN_MENU = [
    "Dashboard",
    "Chat With Data",
    "Data Management",
    "Upload Data",
    "Data Cleaning",
    "SQL Query Lab",
    "Data Visualization",
    "Business Insights",
    "Report Generation"
]

OTHER_MENU = [
    "Chat History",
    "Export Center",
    "Settings",
    "Help & Guide"
]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

# Initialize Permanent Storage
initialize_database()

# Load Saved Datasets
if "datasets" not in st.session_state:
    st.session_state.datasets = load_all_datasets()

if "reports_generated" not in st.session_state:
    st.session_state.reports_generated = 0

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding:15px 5px 22px 5px;">
            <h1 style="color:#27B8FF; font-size:27px;">
                ◈  AI DATA EXPLORER
            </h1>
            <p style="font-size:10px; letter-spacing:2px;
                      color:#D5E2F5; font-weight:700;">
                YOUR INTELLIGENT DATA ANALYTICS PLATFORM
            </p>
            <p style="font-size:12px; color:#9DB4D2;">
                Ask Anything. Analyze Everything.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()
    st.caption("MAIN MENU")

    for page in MAIN_MENU:
        if st.button(
            page,
            key=f"main_{page}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.active_page == page
                else "secondary"
            )
        ):
            st.session_state.active_page = page
            st.rerun()

    st.divider()
    st.caption("OTHER OPTIONS")

    for page in OTHER_MENU:
        if st.button(
            page,
            key=f"other_{page}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.active_page == page
                else "secondary"
            )
        ):
            st.session_state.active_page = page
            st.rerun()

    st.divider()

    st.markdown(
        """
        <div style="padding:8px 4px; color:#8FA6C5;
                    font-size:12px;">
            <b style="color:#39B9FF;"> AI DATA EXPLORER</b><br>
            Version 1.0.0<br>
            Intelligent Data Analytics
        </div>
        """,
        unsafe_allow_html=True
    )

# ==========================================
# COMMON PAGE HEADER
# ==========================================

active_page = st.session_state.active_page

st.markdown(
    f"""
    <div style="margin-bottom:20px;">
        <p style="color:#46A5FF; font-size:11px;
                  letter-spacing:2px; font-weight:700;">
             AI DATA EXPLORER / WORKSPACE
        </p>
        <h1 style="font-size:31px; margin:0;">
            {active_page}
        </h1>
        <p style="color:#A9BCD8; margin-top:7px;">
            Your Intelligent Data Analytics Platform
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# PREMIUM MIDNIGHT PURPLE DASHBOARD
# ==========================================

if active_page == "Dashboard":

    datasets = st.session_state.datasets

    total_datasets = len(datasets)
    total_records = sum(len(df) for df in datasets.values())
    total_columns = sum(len(df.columns) for df in datasets.values())
    total_reports = st.session_state.reports_generated

    
    # HERO SECTION
    st.html("""
        <div style="
            background:linear-gradient(120deg,#21143B,#432477,#6D28D9);
            border:1px solid #8B5CF6;
            border-radius:20px;
            padding:32px;
            margin-bottom:25px;
            box-shadow:0 8px 30px rgba(139,92,246,0.15);
        ">
            <div style="
                color:#DDD6FE;
                font-size:11px;
                letter-spacing:3px;
                font-weight:700;
            ">WELCOME TO YOUR AI WORKSPACE</div>

            <h1 style="
                color:#FFFFFF;
                font-size:34px;
                margin:12px 0;
            ">Your Data. Your Intelligence. Your AI.</h1>

            <p style="
                color:#E9DDFF;
                font-size:15px;
                max-width:650px;
            ">
                Explore your datasets, discover meaningful insights
                and transform raw data into smarter decisions.
            </p>

            <div style="
                color:#C4B5FD;
                font-size:13px;
                font-weight:600;
                margin-top:15px;
            ">✦ ASK ANYTHING. ANALYZE EVERYTHING.</div>
        </div>
    """)

    

    # KPI SECTION
    st.markdown("### 📊 Workspace Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("📁 Total Datasets", f"{total_datasets:,}")

    with c2:
        st.metric("📄 Total Records", f"{total_records:,}")

    with c3:
        st.metric("▦ Total Columns", f"{total_columns:,}")

    with c4:
        st.metric("📑 Reports Generated", f"{total_reports:,}")

    st.markdown("---")

    # ANALYTICS AND QUICK ACTIONS
    left_col, right_col = st.columns([1.8, 1])

    with left_col:

        st.markdown("### 📈 Dataset Analytics")

        if datasets:

            chart_data = pd.DataFrame({
                "Dataset": list(datasets.keys()),
                "Records": [
                    len(df) for df in datasets.values()
                ]
            })

            fig = go.Figure()

            fig.add_trace(
                go.Bar(
                    x=chart_data["Dataset"],
                    y=chart_data["Records"],
                    marker=dict(
                        color=chart_data["Records"],
                        colorscale=[
                            [0, "#6D28D9"],
                            [0.5, "#8B5CF6"],
                            [1, "#C4B5FD"]
                        ],
                        line=dict(
                            color="#A78BFA",
                            width=1
                        )
                    ),
                    text=chart_data["Records"].apply(
                        lambda x: f"{x:,}"
                    ),
                    textposition="outside"
                )
            )

            fig.update_layout(
                height=350,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E9DDFF"),
                margin=dict(l=15, r=15, t=25, b=15),
                showlegend=False,
                xaxis=dict(
                    title="Datasets",
                    tickangle=-0,
                    showgrid=False
                ),
                yaxis=dict(
                    title="Total Records",
                    gridcolor="#302449",
                    zeroline=False
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "No datasets available. Upload your first dataset "
                "to view analytics."
            )

            if st.button(
                "📂 Upload Your First Dataset",
                key="empty_dashboard_upload",
                use_container_width=True
            ):
                st.session_state.active_page = "Upload Data"
                st.rerun()

    with right_col:

        st.markdown("### ⚡ Quick Actions")

        if st.button(
            "📂 Upload New Dataset",
            key="dashboard_upload",
            use_container_width=True
        ):
            st.session_state.active_page = "Upload Data"
            st.rerun()

        if st.button(
            "💬 Chat With Your Data",
            key="dashboard_chat",
            use_container_width=True
        ):
            st.session_state.active_page = "Chat With Data"
            st.rerun()

        if st.button(
            "🧹 Clean Your Data",
            key="dashboard_clean",
            use_container_width=True
        ):
            st.session_state.active_page = "Data Cleaning"
            st.rerun()

        if st.button(
            "📊 Create Visualizations",
            key="dashboard_visualize",
            use_container_width=True
        ):
            st.session_state.active_page = "Data Visualization"
            st.rerun()

        if st.button(
            "💡 Business Insights",
            key="dashboard_insights",
            use_container_width=True
        ):
            st.session_state.active_page = "Business Insights"
            st.rerun()

    st.markdown("---")

    # BOTTOM SECTION
    st.markdown("### ✨ Explore  AI DATA EXPLORER")

    b1, b2, b3 = st.columns(3)

    with b1:

        st.markdown(
            """
            <div style="
                background:#171426;
                border:1px solid #49366B;
                border-radius:15px;
                padding:20px;
                min-height:150px;
            ">
                <div style="font-size:28px;">🤖</div>
                <h4 style="color:#C4B5FD;">AI Data Assistant</h4>
                <p style="color:#B9A5D5;font-size:13px;">
                    Ask questions and understand your data
                    using natural language.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with b2:

        st.markdown(
            """
            <div style="
                background:#171426;
                border:1px solid #49366B;
                border-radius:15px;
                padding:20px;
                min-height:150px;
            ">
                <div style="font-size:28px;">📊</div>
                <h4 style="color:#C4B5FD;">Smart Analytics</h4>
                <p style="color:#B9A5D5;font-size:13px;">
                    Discover patterns, trends and
                    meaningful business insights.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with b3:

        st.markdown(
            """
            <div style="
                background:#171426;
                border:1px solid #49366B;
                border-radius:15px;
                padding:20px;
                min-height:150px;
            ">
                <div style="font-size:28px;">📑</div>
                <h4 style="color:#C4B5FD;">Reports & Exports</h4>
                <p style="color:#B9A5D5;font-size:13px;">
                    Prepare professional reports and
                    export analytical results.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    # RECENT DATASETS
    st.markdown("---")
    st.markdown("### 🕒 Available Datasets")

    if datasets:

        for name, df in list(datasets.items())[-5:]:

            with st.container(border=True):

                col1, col2, col3 = st.columns([2, 1, 1])

                with col1:
                    st.markdown(f"**📁 {name}**")

                with col2:
                    st.caption(f"{len(df):,} Records")

                with col3:
                    st.caption(f"{len(df.columns)} Columns")

    else:

        st.info(
            "No datasets available. Start by uploading your data."
        )

    # FOOTER MESSAGE
    st.markdown(
        """
        <div style="
            background:linear-gradient(90deg,#171426,#29203D);
            border:1px solid #49366B;
            border-radius:12px;
            padding:18px;
            text-align:center;
            margin-top:20px;
        ">
            <span style="color:#C4B5FD;font-weight:600;">
                ◈  AI DATA EXPLORER
            </span>
            <p style="color:#A78BFA;font-size:12px;margin:5px;">
                Your Intelligent Data Analytics Platform
            </p>
            <p style="color:#B9A5D5;font-size:12px;margin:0;">
                Ask Anything. Analyze Everything.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )



# ==========================================
# OTHER PAGES
# ==========================================

elif active_page == "Chat With Data":
    render_chat_with_data()

elif active_page == "Data Management":
    render_data_management()

elif active_page == "Data Cleaning":
    render_data_cleaning()

elif active_page == "Upload Data":
    render_upload_data()

elif active_page == "SQL Query Lab":
    render_sql_query_lab()
    st.info("Write, validate and execute SQL queries safely.")

elif active_page == "Data Visualization":
    render_data_visualization()

#

elif active_page == "Business Insights":
    st.markdown("### 💡 Business Insights")
    st.info("Discover patterns, trends and business opportunities.")

elif active_page == "Report Generation":
    render_report_generation()

elif active_page == "Chat History":
    render_chat_history()

elif active_page == "Export Center":
    render_export_center()

elif active_page == "Settings":
    render_settings()

elif active_page == "Help & Guide":
    render_help_guide()

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#8298B5;
                font-size:11px; padding:10px;">
         AI DATA EXPLORER | Ask Anything. Analyze Everything.
    </div>
    """,
    unsafe_allow_html=True
)
