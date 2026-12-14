
import streamlit as st
import pandas as pd
from core.storage import delete_dataset

def render_data_management():

    st.markdown("### 🗂️ Dataset Management")
    st.write(
        "Search, explore and manage all your imported datasets."
    )

    st.markdown("---")

    datasets = st.session_state.datasets

    if not datasets:
        st.info(
            "No datasets available. "
            "Please upload a dataset first."
        )
        return

    # Dataset Summary
    total_datasets = len(datasets)
    total_records = sum(len(df) for df in datasets.values())
    total_columns = sum(len(df.columns) for df in datasets.values())

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Datasets", total_datasets)
    col2.metric("Total Records", f"{total_records:,}")
    col3.metric("Total Columns", total_columns)

    st.markdown("---")

    # Search Dataset
    st.markdown("### 🔍 Search Datasets")

    search_term = st.text_input(
        "Search by dataset name",
        placeholder="Enter dataset name..."
    )

    filtered_datasets = {
        name: df
        for name, df in datasets.items()
        if search_term.lower() in name.lower()
    }

    if not filtered_datasets:
        st.warning("No matching datasets found.")
        return

    # Dataset Selection
    st.markdown("### 📁 Your Datasets")

    selected_dataset = st.selectbox(
        "Select Dataset",
        list(filtered_datasets.keys()),
        key="management_dataset"
    )

    df = filtered_datasets[selected_dataset]

    # Dataset Details
    st.markdown("### 📊 Dataset Details")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Rows", f"{len(df):,}")
    c2.metric("Columns", len(df.columns))
    c3.metric("Missing Values", f"{df.isna().sum().sum():,}")
    c4.metric("Duplicate Rows", f"{df.duplicated().sum():,}")

    # Dataset Preview
    st.markdown("---")
    st.markdown("### 👀 Dataset Preview")

    st.dataframe(
        df,
        use_container_width=True,
        height=450,
        hide_index=True
    )

    # Column Information
    st.markdown("---")
    st.markdown("### 📋 Column Information")

    column_info = pd.DataFrame({
        "Column Name": df.columns.astype(str),
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isna().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(
        column_info,
        use_container_width=True,
        hide_index=True
    )

        # Delete Dataset
    st.markdown("---")
    st.markdown("### 🗑️ Dataset Management Actions")

    with st.expander("Delete Selected Dataset"):

        st.warning(
            "Deleting a dataset will remove it permanently."
        )

        confirm_delete = st.checkbox(
            f"I confirm that I want to delete {selected_dataset}",
            key="confirm_dataset_delete"
        )

        if st.button(
            "Delete Dataset",
            type="primary",
            key="delete_dataset_button",
            disabled=not confirm_delete
        ):

            delete_dataset(selected_dataset)

            del st.session_state.datasets[selected_dataset]

            st.success(
                f"{selected_dataset} deleted successfully."
            )

            st.rerun()