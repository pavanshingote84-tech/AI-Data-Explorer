
import streamlit as st
import pandas as pd
from pathlib import Path
from core.storage import save_dataset


def render_upload_data():

    st.markdown("### 📂 Select Your Data File")

    st.write(
        "Upload CSV or Excel files to start exploring "
       "your data with AI Data Explorer." 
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

                    if file_name.lower().endswith(".csv"):
                        file_name = Path(file_name).stem

                    file_name = file_name.replace("_", " ").title()

                    if extension == ".csv":

                        df = pd.read_csv(uploaded_file)

                        st.session_state.datasets[file_name] = df
                        save_dataset(file_name, df)

                    elif extension in [".xlsx", ".xls"]:

                        sheets = pd.read_excel(
                            uploaded_file,
                            sheet_name=None
                        )

                        for sheet_name, df in sheets.items():

                            if len(sheets) == 1:
                                dataset_name = file_name
                            else:
                                dataset_name = f"{file_name} - {sheet_name}"

                            st.session_state.datasets[dataset_name] = df
                            save_dataset(dataset_name, df)

                    st.success(
                        f"Imported: {uploaded_file.name}"
                    )

                except Exception as error:

                    st.error(
                        f"Unable to import "
                        f"{uploaded_file.name}: {error}"
                    )
