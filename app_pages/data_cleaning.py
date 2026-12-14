
import streamlit as st
import pandas as pd


def render_data_cleaning():

    st.title("🧹 Data Cleaning")
    st.caption("Clean, transform and prepare your datasets for analysis.")

    st.markdown("---")

    datasets = st.session_state.get("datasets", {})

    if not datasets:
        st.info("Please upload a dataset first.")
        return

    st.subheader("📁 Select Dataset")

    selected_dataset = st.selectbox(
        "Choose dataset for cleaning",
        list(datasets.keys()),
        key="cleaning_dataset"
    )

    original_df = datasets[selected_dataset]

    st.markdown("---")

    st.subheader("📊 Data Quality Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Rows", f"{len(original_df):,}")

    with col2:
        st.metric("Total Columns", len(original_df.columns))

    with col3:
        st.metric(
            "Missing Values",
            f"{original_df.isnull().sum().sum():,}"
        )

    with col4:
        st.metric(
            "Duplicate Rows",
            f"{original_df.duplicated().sum():,}"
        )

    st.markdown("---")

    st.subheader("🛠️ Cleaning Operations")

    cleaned_df = original_df.copy()

    # Missing Values
    st.markdown("### 1. Missing Values")

    missing_count = cleaned_df.isnull().sum().sum()

    st.write(f"Total Missing Values: **{missing_count:,}**")

    missing_action = st.selectbox(
        "Choose missing value treatment",
        [
            "No Action",
            "Remove Rows with Missing Values",
            "Fill Numeric Values with Mean",
            "Fill Numeric Values with Median",
            "Fill Missing Values with 0",
            "Fill Missing Values with Not Available"
        ],
        key="missing_action"
    )

    if missing_action == "Remove Rows with Missing Values":
        cleaned_df = cleaned_df.dropna()

    elif missing_action == "Fill Numeric Values with Mean":
        numeric_cols = cleaned_df.select_dtypes(
            include="number"
        ).columns
        cleaned_df[numeric_cols] = cleaned_df[numeric_cols].fillna(
            cleaned_df[numeric_cols].mean()
        )

    elif missing_action == "Fill Numeric Values with Median":
        numeric_cols = cleaned_df.select_dtypes(
            include="number"
        ).columns
        cleaned_df[numeric_cols] = cleaned_df[numeric_cols].fillna(
            cleaned_df[numeric_cols].median()
        )

    elif missing_action == "Fill Missing Values with 0":
        cleaned_df = cleaned_df.fillna(0)

    elif missing_action == "Fill Missing Values with Not Available":
        cleaned_df = cleaned_df.fillna("Not Available")

    # Duplicate Rows
    st.markdown("### 2. Duplicate Records")

    duplicate_count = cleaned_df.duplicated().sum()

    st.write(f"Duplicate Rows Found: **{duplicate_count:,}**")

    remove_duplicates = st.checkbox(
        "Remove Duplicate Rows",
        key="remove_duplicates"
    )

    if remove_duplicates:
        cleaned_df = cleaned_df.drop_duplicates()

    # Preview
    st.markdown("---")
    st.subheader("👀 Cleaned Dataset Preview")

    st.dataframe(
        cleaned_df.head(100),
        use_container_width=True,
        height=350
    )

    st.markdown("---")

    st.subheader("📈 Cleaning Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Original Rows", f"{len(original_df):,}")

    with col2:
        st.metric("Cleaned Rows", f"{len(cleaned_df):,}")

    with col3:
        st.metric(
            "Remaining Missing Values",
            f"{cleaned_df.isnull().sum().sum():,}"
        )

    # Save Cleaned Dataset
    st.markdown("---")
    st.subheader("💾 Save Cleaned Dataset")

    new_dataset_name = st.text_input(
        "Enter cleaned dataset name",
        value=f"{selected_dataset}_cleaned"
    )

    if st.button("Save Cleaned Dataset", type="primary"):

        if not new_dataset_name.strip():
            st.error("Please enter a dataset name.")

        elif new_dataset_name in st.session_state.datasets:
            st.error("A dataset with this name already exists.")

        else:
            from core.storage import save_dataset

            st.session_state.datasets[new_dataset_name] = cleaned_df.copy()

            save_dataset(new_dataset_name, cleaned_df)

            st.success(
                f"Dataset '{new_dataset_name}' saved successfully!"
            )

            st.rerun()
