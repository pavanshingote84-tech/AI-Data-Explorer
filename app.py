
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# AI DATAPILOT - FINAL DASHBOARD
# ==========================================

BASE_DIR = Path(__file__).parent
CSS_FILE = BASE_DIR / "assets" / "style.css"

st.set_page_config(
    page_title="AI DataPilot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# LOAD CSS
# ==========================================

if CSS_FILE.exists():
    with open(CSS_FILE, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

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

if "datasets" not in st.session_state:
    st.session_state.datasets = {}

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
                ◈ AI DataPilot
            </h1>
            <p style="font-size:10px; letter-spacing:2px;
                      color:#D5E2F5; font-weight:700;">
                YOUR PERSONAL AI DATA ANALYST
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
            <b style="color:#39B9FF;">AI DataPilot</b><br>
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
            AI DATAPILOT / WORKSPACE
        </p>
        <h1 style="font-size:31px; margin:0;">
            {active_page}
        </h1>
        <p style="color:#A9BCD8; margin-top:7px;">
            Your Personal AI Data Analyst
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ==========================================
# DASHBOARD
# ==========================================

if active_page == "Dashboard":

    # Welcome Banner
    st.markdown(
        """
        <div style="
            background:linear-gradient(110deg,#071A3B,#0B3472,#101F43);
            border:1px solid #2459A0;
            border-radius:15px;
            padding:30px;
            margin-bottom:20px;
        ">
            <h2 style="font-size:29px; margin-bottom:10px;">
                Welcome to AI DataPilot 👋
            </h2>
            <p style="font-size:16px; color:#D6E7FF;
                      max-width:650px;">
                Your intelligent workspace to upload, explore,
                analyze and understand data.
            </p>
            <p style="font-size:13px; color:#78BDFF;">
                Ask Anything. Analyze Everything.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Calculate real metrics from loaded datasets
    datasets = st.session_state.datasets

    total_datasets = len(datasets)
    total_records = sum(len(df) for df in datasets.values())
    total_columns = sum(len(df.columns) for df in datasets.values())
    total_reports = st.session_state.reports_generated

    # KPI Cards
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("📁 Datasets", total_datasets)

    with c2:
        st.metric("📄 Total Records", f"{total_records:,}")

    with c3:
        st.metric("▦ Columns", total_columns)

    with c4:
        st.metric("📑 Reports Generated", total_reports)

    st.markdown("---")

    # Data Overview and Quick Actions
    left_col, right_col = st.columns([2.1, 1])

    with left_col:

        with st.container(border=True):
            st.markdown("### 📊 Your Data Overview")

            if datasets:
                dataset_names = list(datasets.keys())

                selected_dataset = st.selectbox(
                    "Select Dataset",
                    dataset_names,
                    key="dashboard_dataset"
                )

                df = datasets[selected_dataset]

                st.caption(
                    f"Showing record count for {selected_dataset}"
                )

                fig = go.Figure()

                fig.add_trace(
                    go.Bar(
                        x=["Total Records"],
                        y=[len(df)],
                        marker_color="#2585FF",
                        text=[f"{len(df):,}"],
                        textposition="outside"
                    )
                )

                fig.update_layout(
                    height=280,
                    margin=dict(l=20, r=20, t=20, b=20),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#DCE8F8"),
                    showlegend=False,
                    yaxis=dict(
                        gridcolor="#263B5B",
                        title="Records"
                    ),
                    xaxis=dict(showgrid=False)
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.markdown(
                    """
                    <div style="padding:35px 15px;
                                text-align:center;">
                        <div style="font-size:42px;">📊</div>
                        <h3 style="color:#DCE8F8;">
                            Your Data Overview
                        </h3>
                        <p style="color:#91A9C8;">
                            Upload your first dataset to see
                            interactive charts and analytics here.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    with right_col:

        with st.container(border=True):
            st.markdown("### ⚡ Quick Actions")

            if st.button(
                "📂  Upload New Dataset",
                use_container_width=True
            ):
                st.session_state.active_page = "Upload Data"
                st.rerun()

            if st.button(
                "💬  Chat With Your Data",
                use_container_width=True
            ):
                st.session_state.active_page = "Chat With Data"
                st.rerun()

            if st.button(
                "📊  Explore Visualizations",
                use_container_width=True
            ):
                st.session_state.active_page = "Data Visualization"
                st.rerun()

            if st.button(
                "💡  Get Business Insights",
                use_container_width=True
            ):
                st.session_state.active_page = "Business Insights"
                st.rerun()

    st.markdown(" ")

    # Bottom Sections
    bottom_left, bottom_middle, bottom_right = st.columns(
        [1, 1.35, 1]
    )

    with bottom_left:
        with st.container(border=True):
            st.markdown("### ✨ What You Can Do")

            features = [
                "Ask questions in natural language",
                "Analyze CSV and Excel datasets",
                "Generate interactive charts",
                "Discover business insights",
                "Create professional reports"
            ]

            for feature in features:
                st.markdown(
                    f"<p style='color:#D5E5F8;'>"
                    f"🟢 {feature}</p>",
                    unsafe_allow_html=True
                )

    with bottom_middle:
        with st.container(border=True):
            st.markdown("### 🕒 Recent Activity")

            if datasets:
                for name, df in list(datasets.items())[-5:]:
                    st.markdown(
                        f"🟢 Dataset available: **{name}**"
                    )
                    st.caption(
                        f"{len(df):,} records · "
                        f"{len(df.columns)} columns"
                    )
            else:
                st.info(
                    "No recent activity yet. "
                    "Upload a dataset to get started."
                )

    with bottom_right:
        with st.container(border=True):
            st.markdown(
                """
                <div style="text-align:center; padding:10px 2px;">
                    <div style="font-size:38px;">🚀</div>
                    <h3>Unlock AI Analytics</h3>
                    <p style="color:#A9BCD8;">
                        Turn your data into actionable insights.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                "Explore AI DataPilot →",
                use_container_width=True
            ):
                st.session_state.active_page = "Upload Data"
                st.rerun()

# ==========================================
# OTHER PAGES
# ==========================================

elif active_page == "Chat With Data":
    st.markdown("### 💬 Ask Questions About Your Data")
    st.info("AI-powered data conversation will be implemented in a later step.")

elif active_page == "Data Management":
    st.markdown("### 🗂️ Data Management")
    st.info("View, search, filter and manage your datasets.")


elif active_page == "Upload Data":

    st.markdown("### 📂 Upload Your Dataset")
    st.write(
        "Upload CSV or Excel files to start exploring "
        "your data with AI DataPilot."
    )

    st.markdown("---")

    uploaded_files = st.file_uploader(
        "Choose your data files",
        type=["csv", "xlsx", "xls"],
        accept_multiple_files=True,
        help="Supported formats: CSV, XLSX and XLS"
    )

    if uploaded_files:
        st.success(
            f"{len(uploaded_files)} file(s) selected."
        )

        for file in uploaded_files:
            st.markdown(f"**📄 {file.name}**")

        if st.button(
            "Import Dataset",
            type="primary",
            use_container_width=True
        ):

            imported_count = 0

            for uploaded_file in uploaded_files:

                try:
                    file_extension = Path(
                        uploaded_file.name
                    ).suffix.lower()

                    if file_extension == ".csv":

                        df = pd.read_csv(uploaded_file)

                        dataset_name = Path(
                            uploaded_file.name
                        ).stem

                        st.session_state.datasets[
                            dataset_name
                        ] = df

                        imported_count += 1

                    elif file_extension in [".xlsx", ".xls"]:

                        excel_sheets = pd.read_excel(
                            uploaded_file,
                            sheet_name=None
                        )

                        for sheet_name, df in excel_sheets.items():

                            dataset_name = (
                                f"{Path(uploaded_file.name).stem}"
                                f"_{sheet_name}"
                            )

                            st.session_state.datasets[
                                dataset_name
                            ] = df

                            imported_count += 1

                except Exception as error:

                    st.error(
                        f"Could not import {uploaded_file.name}: "
                        f"{error}"
                    )

            if imported_count > 0:
                st.success(
                    f"Successfully imported "
                    f"{imported_count} dataset(s)!"
                )

                st.rerun()

    st.markdown("---")

    st.markdown("### 📊 Imported Datasets")

    datasets = st.session_state.datasets

    if datasets:

        for dataset_name, df in datasets.items():

            with st.expander(
                f"📁 {dataset_name} | "
                f"{len(df):,} Records | "
                f"{len(df.columns)} Columns"
            ):

                st.markdown("**Dataset Preview**")

                st.dataframe(
                    df.head(10),
                    use_container_width=True
                )

                st.markdown("**Column Information**")

                column_info = pd.DataFrame({
                    "Column Name": df.columns,
                    "Data Type": df.dtypes.astype(str).values,
                    "Missing Values": df.isna().sum().values
                })

                st.dataframe(
                    column_info,
                    use_container_width=True,
                    hide_index=True
                )

    else:

        st.info(
            "No datasets imported yet. "
            "Upload your first CSV or Excel file above."
        )


elif active_page == "Data Cleaning":
    st.markdown("### 🧹 Data Cleaning Studio")
    st.info("Clean missing values, duplicates and incorrect data types.")

elif active_page == "SQL Query Lab":
    st.markdown("### 💻 SQL Query Lab")
    st.info("Write, validate and execute SQL queries safely.")

elif active_page == "Data Visualization":
    st.markdown("### 📈 Data Visualization Studio")
    st.info("Create interactive charts and visualizations.")

elif active_page == "Business Insights":
    st.markdown("### 💡 Business Insights")
    st.info("Discover patterns, trends and business opportunities.")

elif active_page == "Report Generation":
    st.markdown("### 📑 Report Generation")
    st.info("Generate professional PDF and Excel reports.")

elif active_page == "Chat History":
    st.markdown("### 🕘 Chat History")
    st.info("View and continue previous data conversations.")

elif active_page == "Export Center":
    st.markdown("### 📤 Export Center")
    st.info("Export datasets, query results and reports.")

elif active_page == "Settings":
    st.markdown("### ⚙️ Settings")
    st.info("Manage AI configuration and application preferences.")

elif active_page == "Help & Guide":
    st.markdown("### 📖 Help & Guide")
    st.info("Learn how to use AI DataPilot.")

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#8298B5;
                font-size:11px; padding:10px;">
        AI DataPilot | Ask Anything. Analyze Everything.
    </div>
    """,
    unsafe_allow_html=True
)
