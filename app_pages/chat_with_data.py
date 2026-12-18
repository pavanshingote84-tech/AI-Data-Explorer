 
import os
import json
import re
import streamlit as st
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from google import genai

from app_pages.settings import get_setting

from core.chat_history import (
    initialize_chat_history,
    create_conversation_id,
    save_chat_message,
    get_conversation_messages,
    get_latest_conversation_id,
    delete_conversation,
)


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GEMINI_MODEL = "gemini-3.5-flash-lite"


# ==========================================
# GEMINI CLIENT
# ==========================================

def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY .env file मध्ये सापडली नाही."
        )

    return genai.Client(api_key=api_key)


# ==========================================
# DATASET INFORMATION
# ==========================================

def build_dataset_context(df):

    numeric_columns = list(
        df.select_dtypes(include="number").columns
    )

    categorical_columns = list(
        df.select_dtypes(
            include=["object", "category", "bool"]
        ).columns
    )

    date_columns = list(
        df.select_dtypes(include=["datetime"]).columns
    )

    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "columns": list(df.columns),
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "date_columns": date_columns,
        "missing_values": df.isnull().sum().to_dict(),
        "data_types": df.dtypes.astype(str).to_dict()
    }


# ==========================================
# SAFE VALUE CONVERSION
# ==========================================

def safe_value(value):

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


# ==========================================
# EXECUTE DATA ANALYSIS
# ==========================================

def execute_analysis(df, plan):

    operation = str(
        plan.get("operation", "count_rows")
    ).lower().strip()

    column = plan.get("column")
    group_by = plan.get("group_by")

    valid_columns = list(df.columns)

    # --------------------------------------
    # ROW COUNT
    # --------------------------------------

    if operation == "count_rows":
        return {
            "operation": operation,
            "result": len(df)
        }

    # --------------------------------------
    # COLUMN COUNT
    # --------------------------------------

    if operation == "count_columns":
        return {
            "operation": operation,
            "result": len(df.columns)
        }

    # --------------------------------------
    # MISSING VALUES
    # --------------------------------------

    if operation == "missing_values":

        if column:
            if column not in valid_columns:
                raise ValueError("Invalid column name.")

            return {
                "operation": operation,
                "column": column,
                "result": int(df[column].isna().sum())
            }

        return {
            "operation": operation,
            "result": {
                k: int(v)
                for k, v in df.isna().sum().items()
            }
        }

    # --------------------------------------
    # UNIQUE VALUES
    # --------------------------------------

    if operation == "unique":

        if column not in valid_columns:
            raise ValueError("Invalid column name.")

        return {
            "operation": operation,
            "column": column,
            "result": int(df[column].nunique())
        }

    # --------------------------------------
    # GROUP BY ANALYSIS
    # --------------------------------------

    if operation == "group_count":

        if group_by not in valid_columns:
            raise ValueError("Invalid group column.")

        result = (
            df.groupby(group_by, dropna=False)
            .size()
            .reset_index(name="count")
            .sort_values("count", ascending=False)
            .head(30)
        )

        return {
            "operation": operation,
            "group_by": group_by,
            "result": result.to_dict(orient="records")
        }

    # --------------------------------------
    # NUMERIC OPERATIONS
    # --------------------------------------

    numeric_operations = [
        "sum",
        "average",
        "minimum",
        "maximum",
        "count"
    ]

    if operation in numeric_operations:

        if column not in valid_columns:
            raise ValueError("Invalid column name.")

        series = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        if operation == "sum":
            result = series.sum()

        elif operation == "average":
            result = series.mean()

        elif operation == "minimum":
            result = series.min()

        elif operation == "maximum":
            result = series.max()

        else:
            result = int(series.count())

        return {
            "operation": operation,
            "column": column,
            "result": safe_value(result)
        }

    # --------------------------------------
    # GROUP BY NUMERIC AGGREGATION
    # --------------------------------------

    if operation == "group_sum":

        if group_by not in valid_columns:
            raise ValueError("Invalid group column.")

        if column not in valid_columns:
            raise ValueError("Invalid numeric column.")

        working_df = df[[group_by, column]].copy()

        working_df[column] = pd.to_numeric(
            working_df[column],
            errors="coerce"
        )

        result = (
            working_df.groupby(
                group_by,
                dropna=False
            )[column]
            .sum()
            .reset_index()
            .sort_values(column, ascending=False)
            .head(30)
        )

        return {
            "operation": operation,
            "column": column,
            "group_by": group_by,
            "result": result.to_dict(orient="records")
        }

    if operation == "group_average":

        if group_by not in valid_columns:
            raise ValueError("Invalid group column.")

        if column not in valid_columns:
            raise ValueError("Invalid numeric column.")

        working_df = df[[group_by, column]].copy()

        working_df[column] = pd.to_numeric(
            working_df[column],
            errors="coerce"
        )

        result = (
            working_df.groupby(
                group_by,
                dropna=False
            )[column]
            .mean()
            .reset_index()
            .sort_values(column, ascending=False)
            .head(30)
        )

        return {
            "operation": operation,
            "column": column,
            "group_by": group_by,
            "result": result.to_dict(orient="records")
        }

    raise ValueError(
        f"Unsupported analysis operation: {operation}"
    )


# ==========================================
# GEMINI QUESTION UNDERSTANDING
# ==========================================

def create_analysis_plan(client, df, question):

    context = build_dataset_context(df)
    model = get_setting("gemini_model", GEMINI_MODEL)
    temperature = float(get_setting("temperature", 0.2))

    prompt = f"""
You are a professional Data Analyst.

Convert the user's question into one JSON analysis plan.

AVAILABLE OPERATIONS:
- count_rows
- count_columns
- sum
- average
- minimum
- maximum
- count
- unique
- missing_values
- group_count
- group_sum
- group_average

DATASET INFORMATION:
{json.dumps(context, default=str)}

USER QUESTION:
{question}

RULES:
1. Select only one operation.
2. Use exact column names from the dataset.
3. Never invent column names.
4. For total number of rows use count_rows.
5. For number of columns use count_columns.
6. For number of non-empty values in a column use count.
7. For category-wise number of records use group_count.
8. For category-wise total use group_sum.
9. For category-wise average use group_average.
10. For total loan amount use sum with loan_amount.
11. For average interest rate use average with int_rate.
12. If the question cannot be understood, use count_rows.

RETURN ONLY VALID JSON:
{{
    "operation": "count_rows",
    "column": null,
    "group_by": null
}}
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={"temperature": temperature}
    )

    text = (response.text or "").strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    plan = json.loads(text)

    if not isinstance(plan, dict):
        raise ValueError("Invalid analysis plan.")

    return plan


# ==========================================
# GEMINI RESULT EXPLANATION
# ==========================================

def explain_analysis_result(
    client,
    dataset_name,
    question,
    result
):

    model = get_setting("gemini_model", GEMINI_MODEL)
    temperature = float(get_setting("temperature", 0.2))
    response_detail = get_setting("response_detail", "Balanced")
    language = get_setting("language", "English")
    detail_instruction = {
        "Concise": "Keep the explanation short and direct.",
        "Balanced": "Give a clear explanation with useful details.",
        "Detailed": "Give a thorough explanation with context and implications.",
    }.get(response_detail, "Give a clear explanation with useful details.")

    prompt = f"""
You are an expert Data Analyst in AI Data Explorer.

The Python Pandas engine has calculated the following
result using the COMPLETE dataset.

Dataset: {dataset_name}

User Question:
{question}

Verified Python Calculation:
{json.dumps(result, indent=2, default=str)}

INSTRUCTIONS:
1. Explain the actual calculated result.
2. Never change or invent numerical values.
3. Use simple professional English.
4. Use bullet points or Markdown tables where useful.
5. Explain what the result means.
6. If the result is grouped, explain the leading categories.
7. Do not claim calculations that are not included in the result.
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={"temperature": temperature}
    )

    return response.text or "No explanation generated."


# ==========================================
# CHAT WITH DATA PAGE
# ==========================================

def render_chat_with_data():

    st.markdown("## 💬 Chat With Data")

    st.caption(
        "Ask questions and analyze your complete dataset "
        "using Gemini AI and Python."
    )

    datasets = st.session_state.get("datasets", {})

    if not datasets:
        st.warning("Please upload a dataset first.")
        return

    dataset_name = st.selectbox(
        "Select Dataset",
        list(datasets.keys()),
        key="chat_dataset"
    )

    df = datasets[dataset_name]

    st.info(
        f"📁 {dataset_name} | "
        f"{len(df):,} Rows | {len(df.columns)} Columns"
    )

    st.success(
        "Full Dataset Analysis Enabled: "
        "Python Pandas calculates results from all rows."
    )

    initialize_chat_history()

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    if "chat_dataset_previous" not in st.session_state:
        st.session_state.chat_dataset_previous = dataset_name
        st.session_state.chat_conversation_id = get_latest_conversation_id(dataset_name)
        if st.session_state.chat_conversation_id:
            st.session_state.chat_messages = [
                {"role": message["role"], "content": message["content"]}
                for message in get_conversation_messages(
                    st.session_state.chat_conversation_id
                )
            ]

    if st.session_state.chat_dataset_previous != dataset_name:
        st.session_state.chat_messages = []
        st.session_state.chat_dataset_previous = dataset_name
        st.session_state.chat_conversation_id = get_latest_conversation_id(dataset_name)
        if st.session_state.chat_conversation_id:
            st.session_state.chat_messages = [
                {"role": message["role"], "content": message["content"]}
                for message in get_conversation_messages(
                    st.session_state.chat_conversation_id
                )
            ]

    col1, col2 = st.columns([5, 1])

    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            conversation_id = st.session_state.get("chat_conversation_id")
            if conversation_id:
                delete_conversation(conversation_id)
            st.session_state.chat_messages = []
            st.session_state.chat_conversation_id = None
            st.rerun()

    # DISPLAY PERSISTENT CHAT HISTORY
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask anything about your complete dataset..."
    )

    if question:
        if not st.session_state.get("chat_conversation_id"):
            st.session_state.chat_conversation_id = create_conversation_id()

        conversation_id = st.session_state.chat_conversation_id

        st.session_state.chat_messages.append({
            "role": "user",
            "content": question
        })
        if get_setting("chat_history_enabled", True):
            save_chat_message(conversation_id, dataset_name, "user", question)

        with st.chat_message("user"):
            st.markdown(question)

        try:
            client = get_gemini_client()

            with st.chat_message("assistant"):
                with st.spinner("Understanding your question..."):
                    plan = create_analysis_plan(client, df, question)

                with st.spinner(
                    "Calculating results from the complete dataset..."
                ):
                    result = execute_analysis(df, plan)

                with st.spinner("Gemini is preparing your explanation..."):
                    answer = explain_analysis_result(
                        client,
                        dataset_name,
                        question,
                        result
                    )

                st.markdown(answer)

                with st.expander("🔍 View Actual Python Calculation"):
                    st.json(result)

            st.session_state.chat_messages.append({
                "role": "assistant",
                "content": answer
            })
            if get_setting("chat_history_enabled", True):
                save_chat_message(conversation_id, dataset_name, "assistant", answer)

        except json.JSONDecodeError:
            st.error(
                "Gemini returned an invalid analysis plan. "
                "Please try asking your question differently."
            )

        except Exception as error:
            st.error(f"Analysis Error: {error}")
