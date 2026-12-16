import sqlite3
from datetime import datetime
import streamlit as st
import pandas as pd
import sqlite3

from core.query_history import (
    save_query_history,
    get_query_history,
    delete_query_history
)

def render_sql_query_lab():

        # Migrate Existing Session History to SQLite
    if not st.session_state.get("sql_history_migrated", False):

        old_history = st.session_state.get("sql_history", [])

        for item in old_history:
            save_query_history(
                item["dataset"],
                item["query"]
            )

        st.session_state["sql_history_migrated"] = True

   # st.title("🧪 SQL Query Lab")
   # st.caption("Write, execute and analyze SQL queries on your datasets.")

    #st.markdown("---")

    # Dataset Selection
    datasets = st.session_state.get("datasets", {})

    if not datasets:
        st.info("Please upload a dataset first.")
        return

    st.subheader("📁 Select Dataset")

    selected_dataset = st.selectbox(
        "Choose dataset for SQL analysis",
        list(datasets.keys()),
        key="sql_dataset"
    )

    df = datasets[selected_dataset]

    st.markdown("---")

    # Dataset Overview
    st.subheader("📊 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Rows", f"{len(df):,}")

    with col2:
        st.metric("Total Columns", len(df.columns))

    with col3:
        st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB")

    # Table Information
    st.markdown("---")
    st.subheader("📋 Table Structure")

    column_info = pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Non-Null Values": df.notnull().sum().values,
        "Missing Values": df.isnull().sum().values
    })

    st.write("### Dataset Columns Details")
    st.table(column_info)

    st.info("SQL Table Name: `data`")

    # SQL Query Editor
    st.markdown("---")
    st.subheader("⌨️ SQL Query Editor")

    default_query = """SELECT *
FROM data
LIMIT 10;"""

    sql_query = st.text_area(
        "Write your SQL Query",
        value=default_query,
        height=180,
        key="sql_query_input"
    )

    st.caption(
        "Use the table name 'data' when writing SQL queries."
    )

    # Sample Queries
    with st.expander("💡 Sample SQL Queries"):

        st.code(
            "SELECT * FROM data LIMIT 10;",
            language="sql"
        )

        st.code(
            "SELECT COUNT(*) AS total_records FROM data;",
            language="sql"
        )

        st.code(
            "SELECT * FROM data WHERE id IS NOT NULL LIMIT 20;",
            language="sql"
        )

    # Execute Query
    st.markdown("---")

    
    if st.button("▶️ Execute SQL Query", type="primary"):

        if not sql_query.strip():
            st.warning("Please enter a SQL query.")

        elif not sql_query.strip().upper().startswith(
            ("SELECT", "WITH")
        ):
            st.error("Only SELECT and read-only queries are allowed.")

        else:
            try:
                connection = sqlite3.connect(":memory:")

                df.to_sql(
                    "data",
                    connection,
                    index=False,
                    if_exists="replace"
                )

                connection.execute("PRAGMA query_only = ON")

                result_df = pd.read_sql_query(
                    sql_query,
                    connection
                )

                connection.close()

                st.session_state["sql_result"] = result_df
                st.session_state["sql_error"] = None

                # Save SQL Query History Permanently
                save_query_history(
                    selected_dataset,
                    sql_query
                )

            except Exception as e:
                st.session_state["sql_result"] = None
                st.session_state["sql_error"] = str(e)


     
     

           # SQL Query History
    st.markdown("---")
    st.subheader("🕘 SQL Query History")

    history = get_query_history()

    search_query = st.text_input(
        "🔍 Search SQL Query History",
        placeholder="Search SQL keywords..."
    )

    if search_query:
        history = [
            item for item in history
            if search_query.lower() in item["query"].lower()
        ]

    with st.container(height=350, border=True):

        if history:

            st.caption(f"Matching Queries: {len(history)}")

            for index, item in enumerate(history):

                col1, col2 = st.columns([0.88, 0.12])

                with col1:
                    with st.expander(
                        f"Query {len(history) - index} | {item['time']}"
                    ):
                       
                        st.caption(f"Dataset: {item['dataset']}")
                        st.code(item["query"], language="sql")


                        if st.button(
                            "📋 Use This Query",
                            key=f"use_sql_history_{item['id']}",
                            on_click=lambda query=item["query"]: st.session_state.update(
                                {"sql_query_input": query}
                            )
                        ):
                            pass



                with col2:
                    if st.button(
                        "🗑️",
                        key=f"delete_sql_history_{item['id']}",
                        help="Delete this query"
                    ):
                        delete_query_history(item["id"])
                        st.rerun()

        else:
            st.info("No SQL query history available yet.")


    # Query Results
    if "sql_error" in st.session_state:

        if st.session_state["sql_error"]:
            st.error(
                f"SQL Error: {st.session_state['sql_error']}"
            )

    if (
        st.session_state.get("sql_result") is not None
        and st.session_state.get("sql_error") is None
    ):

        result_df = st.session_state["sql_result"]

        st.markdown("---")
        st.subheader("📊 Query Results")

        st.success("SQL Query Executed Successfully!")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Result Rows", f"{len(result_df):,}")

        with col2:
            st.metric("Result Columns", len(result_df.columns))

        st.write("### SQL Output Table")
        st.table(result_df)

        # Download Results
        csv_data = result_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Results as CSV",
            data=csv_data,
            file_name="sql_query_results.csv",
            mime="text/csv"
        )
