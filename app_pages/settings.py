from __future__ import annotations

import json
import platform
import sqlite3
from pathlib import Path

import streamlit as st

from core.storage import DB_PATH, get_connection, initialize_database
from core.chat_history import clear_chat_history, get_chat_history_stats
from core.query_history import get_query_history

DEFAULT_SETTINGS = {
    "theme": "Midnight Purple",
    "font_size": "Medium",
    "sidebar_style": "Expanded",
    "default_dataset": "Last used",
    "export_format": "Excel (.xlsx)",
    "preview_rows": 10,
    "missing_values": "Show",
    "gemini_model": "gemini-3.5-flash-lite",
    "response_detail": "Balanced",
    "temperature": 0.2,
    "language": "English",
    "chat_history_enabled": True,
    "include_column_names": True,
    "include_index": False,
    "excel_sheet_name": "Data",
}


def _ensure_settings_table():
    initialize_database()
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
        """)


def load_settings():
    _ensure_settings_table()
    values = DEFAULT_SETTINGS.copy()
    with get_connection() as conn:
        rows = conn.execute("SELECT setting_key, setting_value FROM app_settings").fetchall()
    for key, value in rows:
        if key in values:
            try:
                values[key] = json.loads(value)
            except (TypeError, json.JSONDecodeError):
                pass
    return values


def save_settings(values):
    _ensure_settings_table()
    with get_connection() as conn:
        for key, value in values.items():
            if key in DEFAULT_SETTINGS:
                conn.execute(
                    "INSERT OR REPLACE INTO app_settings (setting_key, setting_value) VALUES (?, ?)",
                    (key, json.dumps(value, ensure_ascii=False)),
                )


def get_setting(key, default=None):
    if "app_settings_cache" not in st.session_state:
        st.session_state.app_settings_cache = load_settings()
    return st.session_state.app_settings_cache.get(key, default)


def _clear_sql_history():
    _ensure_settings_table()
    with get_connection() as conn:
        conn.execute("DELETE FROM sql_query_history")


def render_settings():
    st.markdown("## ⚙️ Application Settings")
    st.caption("Customize your AI Data Explorer workspace and manage saved history.")

    current = load_settings()
    datasets = st.session_state.get("datasets", {})
    dataset_options = ["Last used"] + list(datasets.keys())
    if current["default_dataset"] not in dataset_options:
        current["default_dataset"] = "Last used"

    with st.form("ai_data_explorer_settings_form"):
        st.markdown("### 🎨 1. Appearance")
        c1, c2, c3 = st.columns(3)
        with c1:
            theme = st.selectbox("Color theme", ["Midnight Purple", "Dark Blue", "Light"], index=["Midnight Purple", "Dark Blue", "Light"].index(current["theme"]))
        with c2:
            font_size = st.selectbox("Font size", ["Small", "Medium", "Large"], index=["Small", "Medium", "Large"].index(current["font_size"]))
        with c3:
            sidebar_style = st.selectbox("Sidebar appearance", ["Expanded", "Compact"], index=["Expanded", "Compact"].index(current["sidebar_style"]))

        st.divider()
        st.markdown("### 📁 2. Data Preferences")
        c1, c2 = st.columns(2)
        with c1:
            default_dataset = st.selectbox("Default dataset", dataset_options, index=dataset_options.index(current["default_dataset"]))
            preview_rows = st.number_input("Preview rows", min_value=5, max_value=500, step=5, value=int(current["preview_rows"]))
        with c2:
            missing_values = st.selectbox("Missing values display", ["Show", "Hide"], index=["Show", "Hide"].index(current["missing_values"]))
            export_format = st.selectbox("Default export format", ["Excel (.xlsx)", "CSV (.csv)", "JSON (.json)"], index=["Excel (.xlsx)", "CSV (.csv)", "JSON (.json)"].index(current["export_format"]))

        st.divider()
        st.markdown("### 🤖 3. AI Preferences")
        st.caption("Your Gemini API key remains in the local .env file and is never displayed here.")
        c1, c2 = st.columns(2)
        with c1:
            gemini_model = st.selectbox("Gemini model", ["gemini-3.5-flash-lite", "gemini-2.5-flash"], index=["gemini-3.5-flash-lite", "gemini-2.5-flash"].index(current["gemini_model"]) if current["gemini_model"] in ["gemini-3.5-flash-lite", "gemini-2.5-flash"] else 0)
            response_detail = st.selectbox("Response detail", ["Concise", "Balanced", "Detailed"], index=["Concise", "Balanced", "Detailed"].index(current["response_detail"]))
        with c2:
            temperature = st.slider("AI creativity (temperature)", 0.0, 1.0, float(current["temperature"]), 0.1)
            language = st.selectbox("Response language", ["English", "Marathi"], index=["English", "Marathi"].index(current["language"]))

        st.divider()
        st.markdown("### 🕘 4. History Preferences")
        chat_history_enabled = st.checkbox("Enable saving Chat With Data conversations", value=bool(current["chat_history_enabled"]))
        st.caption("Disabling this preference prevents future chat messages from being saved only after the chat page is connected to this preference. Existing saved conversations are not deleted.")

        st.divider()
        st.markdown("### 📤 5. Export Preferences")
        c1, c2 = st.columns(2)
        with c1:
            include_column_names = st.checkbox("Include column names", value=bool(current["include_column_names"]))
            include_index = st.checkbox("Include row index", value=bool(current["include_index"]))
        with c2:
            excel_sheet_name = st.text_input("Default Excel sheet name", value=str(current["excel_sheet_name"]), max_chars=31)

        st.divider()
        st.markdown("### ℹ️ 6. Application Information")
        st.write("**Application:** AI Data Explorer")
        st.write("**Version:** 1.0.0")
        st.write(f"**Python:** {platform.python_version()}  ·  **Streamlit:** {st.__version__}")
        st.write("**Developer:** Pavan Shingote")
        submitted = st.form_submit_button("💾 Save Settings", type="primary", use_container_width=True)

    if submitted:
        values = {
            "theme": theme, "font_size": font_size, "sidebar_style": sidebar_style,
            "default_dataset": default_dataset, "preview_rows": int(preview_rows),
            "missing_values": missing_values, "export_format": export_format,
            "gemini_model": gemini_model, "response_detail": response_detail,
            "temperature": float(temperature), "language": language,
            "chat_history_enabled": chat_history_enabled,
            "include_column_names": include_column_names, "include_index": include_index,
            "excel_sheet_name": (excel_sheet_name.strip() or "Data")[:31],
        }
        save_settings(values)
        st.session_state.app_settings_cache = values
        st.success("Settings saved successfully.")
        st.rerun()

    st.divider()
    st.markdown("### 🧹 History Management")
    chat_stats = get_chat_history_stats()
    sql_count = len(get_query_history())
    c1, c2 = st.columns(2)
    c1.metric("Saved Chat Messages", f"{chat_stats['messages']:,}")
    c2.metric("Saved SQL Queries", f"{sql_count:,}")

    with st.expander("Clear Chat History", expanded=False):
        st.warning("This permanently deletes all saved Chat With Data conversations.")
        confirm_chat = st.checkbox("I understand — delete all chat history", key="confirm_clear_chat_history")
        if st.button("Delete All Chat History", disabled=not confirm_chat, type="secondary", key="clear_all_chat_history_btn"):
            deleted = clear_chat_history()
            st.success(f"Deleted {deleted:,} saved chat messages.")
            st.rerun()

    with st.expander("Clear SQL Query History", expanded=False):
        st.warning("This permanently deletes all saved SQL query history. It does not delete datasets or query results.")
        confirm_sql = st.checkbox("I understand — delete all SQL query history", key="confirm_clear_sql_history")
        if st.button("Delete All SQL History", disabled=not confirm_sql, type="secondary", key="clear_all_sql_history_btn"):
            _clear_sql_history()
            st.success("All SQL query history has been deleted.")
            st.rerun()
