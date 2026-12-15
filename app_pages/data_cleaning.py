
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


    # Column-wise Missing Values Report
    st.markdown("---")
    st.subheader("📋 Column-wise Missing Values Report")

    missing_report = pd.DataFrame({
        "Column Name": original_df.columns,
        "Data Type": original_df.dtypes.astype(str).values,
        "Missing Values": original_df.isnull().sum().values,
        "Missing Percentage": (
            original_df.isnull().sum().values
            / max(len(original_df), 1) * 100
        ).round(2)
    })

    missing_report = missing_report.sort_values(
        by="Missing Values",
        ascending=False
    )

    st.dataframe(
        missing_report,
        use_container_width=True,
        hide_index=True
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


    # Individual Column Cleaning
    st.markdown("---")
    st.subheader("🧰 Individual Column Cleaning")

    selected_column = st.selectbox(
        "Select Column to Clean",
        list(cleaned_df.columns),
        key="individual_cleaning_column"
    )

    column_missing = cleaned_df[selected_column].isnull().sum()

    st.write(
        f"Missing Values in **{selected_column}**: "
        f"**{column_missing:,}**"
    )

    column_action = st.selectbox(
        "Choose Cleaning Action",
        [
            "No Action",
            "Remove Rows with Missing Values",
            "Fill with Mean",
            "Fill with Median",
            "Fill with Mode",
            "Fill with 0",
            "Fill with Not Available"
        ],
        key="individual_column_action"
    )

    if column_action == "Remove Rows with Missing Values":
        cleaned_df = cleaned_df.dropna(
            subset=[selected_column]
        )

    elif column_action == "Fill with Mean":
        if pd.api.types.is_numeric_dtype(cleaned_df[selected_column]):
            cleaned_df[selected_column] = cleaned_df[selected_column].fillna(
                cleaned_df[selected_column].mean()
            )
        else:
            st.warning("Mean can only be applied to numeric columns.")

    elif column_action == "Fill with Median":
        if pd.api.types.is_numeric_dtype(cleaned_df[selected_column]):
            cleaned_df[selected_column] = cleaned_df[selected_column].fillna(
                cleaned_df[selected_column].median()
            )
        else:
            st.warning("Median can only be applied to numeric columns.")

    elif column_action == "Fill with Mode":
        mode_values = cleaned_df[selected_column].mode()
        if not mode_values.empty:
            cleaned_df[selected_column] = cleaned_df[selected_column].fillna(
                mode_values.iloc[0]
            )

    elif column_action == "Fill with 0":
        cleaned_df[selected_column] = cleaned_df[selected_column].fillna(0)

    elif column_action == "Fill with Not Available":
        cleaned_df[selected_column] = cleaned_df[selected_column].fillna(
            "Not Available"
        )

    # Data Type Correction
    st.markdown("---")
    st.subheader("🔄 Data Type Correction")

    dtype_column = st.selectbox(
        "Select Column for Data Type Conversion",
        list(cleaned_df.columns),
        key="dtype_column"
    )

    dtype_action = st.selectbox(
        "Convert Column To",
        [
            "No Change",
            "String / Text",
            "Integer",
            "Float / Decimal",
            "Date"
        ],
        key="dtype_action"
    )

    if dtype_action == "String / Text":
        cleaned_df[dtype_column] = cleaned_df[dtype_column].astype("string")

    elif dtype_action == "Integer":
        converted = pd.to_numeric(
            cleaned_df[dtype_column],
            errors="coerce"
        )
        cleaned_df[dtype_column] = converted.astype("Int64")

    elif dtype_action == "Float / Decimal":
        cleaned_df[dtype_column] = pd.to_numeric(
            cleaned_df[dtype_column],
            errors="coerce"
        )

    elif dtype_action == "Date":
        cleaned_df[dtype_column] = pd.to_datetime(
            cleaned_df[dtype_column],
            errors="coerce"
        )

    st.caption(
        f"Current Data Type: {cleaned_df[dtype_column].dtype}"
    )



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
