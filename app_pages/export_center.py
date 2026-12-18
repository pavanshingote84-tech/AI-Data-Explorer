from __future__ import annotations

from io import BytesIO
import json

import pandas as pd
import streamlit as st

from core.chat_history import (
    get_conversation_messages,
    list_conversations,
    initialize_chat_history,
)


def _excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for sheet_name, frame in sheets.items():
            safe_name = sheet_name[:31]
            frame.to_excel(writer, sheet_name=safe_name, index=False)
    output.seek(0)
    return output.getvalue()


def _download_dataset_section(datasets: dict):
    st.subheader("📁 Export Dataset")
    if not datasets:
        st.info("No dataset is currently loaded. Upload or select a dataset first.")
        return

    dataset_name = st.selectbox(
        "Select dataset",
        list(datasets.keys()),
        key="export_dataset_name",
    )
    df = datasets[dataset_name]
    st.caption(f"{len(df):,} rows · {len(df.columns)} columns")

    csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Download Dataset as CSV",
        data=csv_bytes,
        file_name=f"{dataset_name}_export.csv",
        mime="text/csv",
        key="export_dataset_csv",
        use_container_width=True,
    )

    excel_bytes = _excel_bytes({"Dataset": df})
    st.download_button(
        "⬇️ Download Dataset as Excel",
        data=excel_bytes,
        file_name=f"{dataset_name}_export.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="export_dataset_excel",
        use_container_width=True,
    )


def _download_sql_section():
    st.subheader("🧪 Export SQL Query Results")
    result_df = st.session_state.get("sql_result")
    sql_error = st.session_state.get("sql_error")

    if sql_error:
        st.warning("The last SQL query has an error. Execute a successful query before exporting.")
        return
    if not isinstance(result_df, pd.DataFrame):
        st.info("No SQL query result is available yet. Run a SELECT query in SQL Query Lab first.")
        return

    st.caption(f"{len(result_df):,} result rows · {len(result_df.columns)} columns")
    csv_bytes = result_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Download SQL Results as CSV",
        data=csv_bytes,
        file_name="sql_query_results.csv",
        mime="text/csv",
        key="export_sql_csv",
        use_container_width=True,
    )
    excel_bytes = _excel_bytes({"SQL Results": result_df})
    st.download_button(
        "⬇️ Download SQL Results as Excel",
        data=excel_bytes,
        file_name="sql_query_results.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="export_sql_excel",
        use_container_width=True,
    )


def _download_chat_section():
    st.subheader("💬 Export Chat History")
    initialize_chat_history()
    conversations = list_conversations()

    if not conversations:
        st.info("No saved chat conversations are available to export.")
        return

    options = {
        f"{item['last_question'] or 'Conversation'} | {item['dataset_name']} | {item['updated_at']}": item["conversation_id"]
        for item in conversations
    }
    selected_label = st.selectbox(
        "Choose conversation",
        list(options.keys()),
        key="export_chat_conversation",
    )
    conversation_id = options[selected_label]
    messages = get_conversation_messages(conversation_id)
    messages_df = pd.DataFrame(messages)

    csv_bytes = messages_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Download Selected Conversation as CSV",
        data=csv_bytes,
        file_name="chat_conversation.csv",
        mime="text/csv",
        key="export_chat_csv",
        use_container_width=True,
    )

    excel_bytes = _excel_bytes({"Chat History": messages_df})
    st.download_button(
        "⬇️ Download Selected Conversation as Excel",
        data=excel_bytes,
        file_name="chat_conversation.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="export_chat_excel",
        use_container_width=True,
    )

    json_bytes = json.dumps(messages, ensure_ascii=False, indent=2).encode("utf-8")
    st.download_button(
        "⬇️ Download Selected Conversation as JSON",
        data=json_bytes,
        file_name="chat_conversation.json",
        mime="application/json",
        key="export_chat_json",
        use_container_width=True,
    )

    if st.checkbox("Export all saved conversations", key="export_all_chats"):
        all_messages = []
        for conversation in conversations:
            all_messages.extend(
                get_conversation_messages(conversation["conversation_id"])
            )
        all_df = pd.DataFrame(all_messages)
        st.download_button(
            "⬇️ Download All Chat History as Excel",
            data=_excel_bytes({"All Chat History": all_df}),
            file_name="all_chat_history.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="export_all_chat_excel",
            use_container_width=True,
        )


def render_export_center():
    st.markdown("## 📤 Export Center")
    st.caption("Download your datasets, SQL query results and saved AI conversations.")

    datasets = st.session_state.get("datasets", {})

    tab_dataset, tab_sql, tab_chat, tab_reports = st.tabs(
        ["📁 Dataset", "🧪 SQL Results", "💬 Chat History", "📄 Reports"]
    )

    with tab_dataset:
        _download_dataset_section(datasets)

    with tab_sql:
        _download_sql_section()

    with tab_chat:
        _download_chat_section()

    with tab_reports:
        st.subheader("📄 Download Reports")
        st.info(
            "Generate and download PDF or Excel reports from the Report Generation page. "
            "Open Report Generation from the sidebar to create a fresh report."
        )
        if st.button("Go to Report Generation", key="go_to_report_generation"):
            st.session_state["active_page"] = "Report Generation"
            st.rerun()
