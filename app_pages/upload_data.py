
import streamlit as st
import pandas as pd
from pathlib import Path


def render_upload_data():

    st.markdown("### 📂 Select Your Data File")

    st.write(
        "Upload CSV or Excel files to start exploring "
        "your data with AI DataPilot."
    )

    st.markdown("---")

    uploaded_files = st.file_uploader(
        "Choose your data files",
        type=["csv", "xlsx", "xls"],
        accept_multiple_files=True,
        help="Supported formats: CSV, XLSX and XLS",
        key="dataset_uploader"
    )

    if uploaded_files:

        st.success(f"{len(uploaded_files)} file(s) selected.")

        if st.button(
            "Import Dataset",
            type="primary",
            use_container_width=True
        ):

            for uploaded_file in uploaded_files:

                try:
                    extension = Path(
                        uploaded_file.name
                    ).suffix.lower()

                    file_name = Path(
                        uploaded_file.name
                    ).stem

                    if extension == ".csv":

                        df = pd.read_csv(uploaded_file)

                        st.session_state.datasets[
                            file_name
                        ] = df

                    elif extension in [".xlsx", ".xls"]:

                        sheets = pd.read_excel(
                            uploaded_file,
                            sheet_name=None
                        )

                        for sheet_name, df in sheets.items():

                            dataset_name = (
                                f"{file_name}_{sheet_name}"
                            )

                            st.session_state.datasets[
                                dataset_name
                            ] = df

                    st.success(
                        f"Imported: {uploaded_file.name}"
                    )

                except Exception as error:

                    st.error(
                        f"Unable to import "
                        f"{uploaded_file.name}: {error}"
                    )

            st.rerun()

    st.markdown("---")

    st.markdown("### 📊 Imported Datasets")

    datasets = st.session_state.datasets

    if not datasets:

        st.info(
            "No datasets imported yet. "
            "Upload your first CSV or Excel file."
        )

        return

    for dataset_name, df in datasets.items():

        with st.expander(
            f"📁 {dataset_name} | "
            f"{len(df):,} Records | "
            f"{len(df.columns)} Columns"
        ):

            col1, col2, col3 = st.columns(3)

            col1.metric("Rows", f"{len(df):,}")
            col2.metric("Columns", len(df.columns))
            col3.metric(
                "Missing Values",
                f"{df.isna().sum().sum():,}"
            )

            st.markdown("**Dataset Preview**")

            st.dataframe(
           df,
           use_container_width=True,
           height=500,
           hide_index=True
)

            st.markdown("**Column Information**")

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
