
import streamlit as st
import sys
import platform
from datetime import datetime


def render_help_guide():

    st.markdown("""
    <style>
    .guide-hero {
        background: linear-gradient(120deg,#21143B,#432477,#6D28D9);
        border: 1px solid #8B5CF6;
        border-radius: 18px;
        padding: 28px;
        margin-bottom: 22px;
    }
    .guide-hero h2 {
        color: white;
        margin-bottom: 8px;
    }
    .guide-hero p {
        color: #E9DDFF;
        margin-bottom: 0;
    }
    .guide-card {
        background: rgba(139,92,246,0.08);
        border: 1px solid rgba(167,139,250,0.3);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .guide-card h4 {
        color: #C4B5FD;
        margin-top: 0;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="guide-hero">
        <div style="letter-spacing:3px;color:#DDD6FE;
                    font-size:11px;font-weight:700;">
            KNOW YOUR WORKSPACE
        </div>
        <h2>📖 AI DATA EXPLORER – Help & Guide</h2>
        <p>
            Your complete guide to uploading, managing,
            analyzing, visualizing and exporting data.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "Welcome to AI Data Explorer! This guide explains "
        "the available modules and how to use them."
    )

    # OVERVIEW
    st.markdown("## 🚀 1. Application Overview")

    st.markdown("""
    AI Data Explorer is an intelligent data analytics platform
    designed to help users work with datasets and understand
    information through analytics tools.

    **Main capabilities:**
    - Upload and manage datasets.
    - Clean and prepare data.
    - Ask questions about data using AI.
    - Execute SQL queries.
    - Create interactive visualizations.
    - Generate analytical reports.
    - Save and review chat conversations.
    - Export data and results.
    """)

    # NAVIGATION
    st.markdown("## 🧭 2. Workspace Navigation")

    navigation = [
        ("Dashboard", "View dataset statistics and workspace overview."),
        ("Chat With Data", "Ask natural-language questions about datasets."),
        ("Data Management", "View and manage imported datasets."),
        ("Upload Data", "Import supported data files."),
        ("Data Cleaning", "Inspect and handle data-quality issues."),
        ("SQL Query Lab", "Write and execute supported SQL queries."),
        ("Data Visualization", "Explore data through charts and dashboards."),
        ("Business Insights", "Open the business insights workspace."),
        ("Report Generation", "Generate analytical reports."),
        ("Chat History", "Review saved AI conversations."),
        ("Export Center", "Download datasets and analysis results."),
        ("Settings", "Configure application preferences."),
        ("Help & Guide", "Read application documentation.")
    ]

    for name, description in navigation:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.caption(description)

    # DASHBOARD
    st.markdown("## 📊 3. Dashboard Guide")

    st.markdown("""
    The Dashboard provides a summary of your analytics workspace.

    **Available information:**
    - Total Datasets
    - Total Records
    - Total Columns
    - Reports Generated
    - Dataset Analytics chart
    - Available Datasets

    **Quick Actions:**
    - Upload New Dataset
    - Chat With Your Data
    - Clean Your Data
    - Create Visualizations
    - Business Insights

    Upload a dataset to begin working with your data.
    """)

    # UPLOAD
    st.markdown("## 📂 4. Upload Data Guide")

    st.markdown("""
    Follow these steps:

    1. Open **Upload Data** from the sidebar.
    2. Select the file upload option.
    3. Choose a supported dataset file.
    4. Review the file and available data.
    5. Complete the import action shown on the page.
    6. Open Data Management to verify the imported dataset.

    **Tip:** Use clear column names and check your file before
    importing it.
    """)

    # DATA MANAGEMENT
    st.markdown("## 🗂️ 5. Data Management Guide")

    st.markdown("""
    Data Management helps you inspect and manage imported datasets.

    You can use this module to:
    - View available datasets.
    - Check record and column information.
    - Inspect dataset structure.
    - Review available dataset details.

    Always verify that you selected the correct dataset before
    performing analysis.
    """)

    # CLEANING
    st.markdown("## 🧹 6. Data Cleaning Guide")

    st.markdown("""
    Data Cleaning helps prepare data for reliable analysis.

    Common data-quality checks include:

    - Missing values
    - Duplicate records
    - Incorrect data types
    - Inconsistent values
    - Unnecessary columns

    **Recommended workflow:**

    1. Select the dataset.
    2. Inspect its columns and data types.
    3. Review missing values.
    4. Check duplicate records.
    5. Apply the available cleaning operations.
    6. Verify the cleaned dataset.

    **Important:** Review cleaning operations before applying
    them to important data.
    """)

    # CHAT WITH DATA
    st.markdown("## 🤖 7. Chat With Data – AI Assistant")

    st.markdown("""
    Chat With Data allows you to ask questions about your dataset
    using natural language.

    **How to use:**

    1. Open Chat With Data.
    2. Select the dataset.
    3. Enter a question in the chat input.
    4. Submit your question.
    5. Review the generated answer.

    **Example questions:**
    """)

    examples = [
        "How many records are in this dataset?",
        "What is the total loan amount?",
        "Show the top 10 records.",
        "Which category has the highest count?",
        "Find missing values in the dataset.",
        "Show the average of numerical columns."
    ]

    for example in examples:
        st.code(example, language=None)

    st.info(
        "AI answers should be checked against the underlying "
        "dataset, especially before making business decisions."
    )

    # SQL
    st.markdown("## 💻 8. SQL Query Lab Guide")

    st.markdown("""
    SQL Query Lab allows you to query the active dataset using SQL.

    **Example query:**
    """)

    st.code(
        "SELECT * FROM data LIMIT 10;",
        language="sql"
    )

    st.markdown("**Other examples:**")

    st.code(
        "SELECT COUNT(*) AS total_records FROM data;",
        language="sql"
    )

    st.code(
        "SELECT * FROM data LIMIT 20;",
        language="sql"
    )

    st.warning(
        "The query interface is designed for SELECT and WITH "
        "queries. Do not use INSERT, UPDATE, DELETE or DROP."
    )

    st.markdown("""
    **Recommended steps:**

    1. Select the available dataset.
    2. Write a SELECT query.
    3. Execute the query.
    4. Review the result table.
    5. Save or export results when required.

    Query history can be reviewed from SQL Query Lab.
    """)

    # VISUALIZATION
    st.markdown("## 📈 9. Data Visualization Guide")

    st.markdown("""
    Data Visualization helps represent information using charts.

    Common chart types include:

    - Bar Chart
    - Line Chart
    - Pie Chart
    - Scatter Plot
    - Histogram
    - Other chart types available in the module.

    **Recommended workflow:**

    1. Open Data Visualization.
    2. Select a dataset.
    3. Select the required columns.
    4. Choose a chart type.
    5. Configure available options and filters.
    6. Generate and review the visualization.

    Choose chart types according to the data and the question
    you want to answer.
    """)

    # BUSINESS INSIGHTS
    st.markdown("## 💡 10. Business Insights Guide")

    st.markdown("""
    Business Insights is the workspace entry for exploring
    business-related patterns and opportunities.

    Examples of useful business questions:

    - Which category performs best?
    - How are values distributed?
    - Which segments need attention?
    - What trends are visible in the data?

    The current Business Insights page provides an introductory
    workspace. Availability of automated analysis depends on
    the implemented page functionality.
    """)

    # REPORTS
    st.markdown("## 📑 11. Report Generation Guide")

    st.markdown("""
    Report Generation helps prepare analytical reports from
    available datasets.

    **Typical workflow:**

    1. Open Report Generation.
    2. Select the dataset.
    3. Choose the available report options.
    4. Select chart or analysis options when requested.
    5. Generate the report.
    6. Review the report preview.
    7. Download the available report formats.

    Generated reports may include:
    - Dataset Overview
    - Numerical Analysis
    - Categorical Analysis
    - Data Quality Summary
    - Charts and analytical summaries
    """)

    # CHAT HISTORY
    st.markdown("## 🕘 12. Chat History Guide")

    st.markdown("""
    Chat History stores conversations from Chat With Data when
    history saving is enabled.

    **Available actions may include:**
    - View saved conversations.
    - Search conversations.
    - Filter by dataset.
    - Expand a conversation.
    - Delete an individual conversation.
    - Clear all saved conversations.

    Be careful when using Clear All History because this action
    removes saved conversations.
    """)

    # EXPORT CENTER
    st.markdown("## 📤 13. Export Center Guide")

    st.markdown("""
    Export Center provides download options for available data
    and analysis results.

    **Available export categories include:**

    - Dataset CSV
    - Dataset Excel
    - SQL Query Results CSV
    - SQL Query Results Excel
    - Chat History CSV
    - Chat History Excel
    - Chat History JSON
    - All Conversations Excel

    **How to export:**

    1. Open Export Center.
    2. Select the relevant export tab.
    3. Review the available data.
    4. Click the required download option.
    5. Save the downloaded file.
    """)

    # SETTINGS
    st.markdown("## ⚙️ 14. Settings Guide")

    st.markdown("""
    Settings provides application preferences.

    **Appearance**
    - Theme
    - Font size
    - Sidebar appearance

    **Data Preferences**
    - Default dataset
    - Preview row limit
    - Missing-value display
    - Export format

    **AI Preferences**
    - Gemini model
    - Response detail
    - Temperature
    - Response language

    **History Preferences**
    - Enable or disable chat history saving
    - Clear chat history
    - Clear SQL query history

    **Export Preferences**
    - Include column names
    - Include row index
    - Excel sheet name

    Click Save Settings after changing preferences.
    """)

    st.warning(
        "Keep your Gemini API key private. It should remain in "
        "your environment configuration and must not be shared."
    )

    # TROUBLESHOOTING
    st.markdown("## 🛠️ 15. Troubleshooting & FAQ")

    faq_items = [
        (
            "Dataset is not visible",
            "Open Data Management and check whether the dataset "
            "was imported successfully. If needed, upload it again."
        ),
        (
            "AI response shows an error",
            "Check your internet connection, Gemini model selection "
            "and API configuration. Keep your API key private."
        ),
        (
            "SQL query is not working",
            "Check the table name, column names and SQL syntax. "
            "Use supported SELECT or WITH queries."
        ),
        (
            "Download is not starting",
            "Check your browser download settings and available "
            "disk space. Try the download again."
        ),
        (
            "Chat history is empty",
            "Check whether chat history saving is enabled in Settings "
            "and whether conversations were saved."
        ),
        (
            "Settings are not applied",
            "Save your settings using the Save Settings button. "
            "Refresh the application if necessary."
        ),
        (
            "Page is not loading",
            "Check the Streamlit terminal for errors and restart "
            "the application if necessary."
        )
    ]

    for question, answer in faq_items:
        with st.expander(f"❓ {question}"):
            st.write(answer)

    # SYSTEM INFORMATION
    st.markdown("## ℹ️ 16. Application Information")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            "**Application:** AI Data Explorer"
        )
        st.markdown("**Version:** 1.0.0")
        st.markdown("**Developer:** Pavan Shingote")

    with col2:
        st.markdown(f"**Python:** {platform.python_version()}")
        st.markdown(
            f"**Platform:** {platform.system()}"
        )
        st.markdown(
            f"**Date:** {datetime.now().strftime('%d %b %Y')}"
        )

    st.divider()

    st.markdown("""
    <div style="text-align:center;padding:18px;
                color:#B9A5D5;">
        <h3 style="color:#C4B5FD;">◈ AI DATA EXPLORER</h3>
        Your Intelligent Data Analytics Platform<br>
        <b>Ask Anything. Analyze Everything.</b>
    </div>
    """, unsafe_allow_html=True)
