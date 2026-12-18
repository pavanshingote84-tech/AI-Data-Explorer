from __future__ import annotations

import io
from datetime import datetime
from xml.sax.saxutils import escape

import pandas as pd
import plotly.express as px
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

from core.storage import load_all_datasets


def _safe_sheet_name(name: str) -> str:
    invalid = ["[", "]", ":", "*", "?", "/", "\\"]
    for char in invalid:
        name = name.replace(char, "_")
    return (name[:31] or "Sheet1")


def _format_value(value):
    if pd.isna(value):
        return "—"
    if isinstance(value, (int, float)):
        return f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"
    return str(value)


def _get_analysis(df: pd.DataFrame):
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(exclude="number").columns.tolist()

    numeric_summary = (
        df[numeric_cols].describe().T.reset_index().rename(columns={"index": "Column"})
        if numeric_cols else pd.DataFrame()
    )

    categorical_rows = []
    for col in categorical_cols:
        series = df[col]
        top = series.mode(dropna=True)
        categorical_rows.append({
            "Column": col,
            "Unique Values": int(series.nunique(dropna=True)),
            "Most Frequent": str(top.iloc[0]) if not top.empty else "—",
            "Missing Values": int(series.isna().sum()),
        })
    categorical_summary = pd.DataFrame(categorical_rows)

    missing_summary = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isna().sum().values,
        "Missing %": (df.isna().mean().values * 100).round(2),
        "Data Type": [str(dtype) for dtype in df.dtypes],
    }).sort_values("Missing Values", ascending=False)

    return numeric_summary, categorical_summary, missing_summary


def _make_pdf(dataset_name, report_type, df, numeric_summary, categorical_summary, missing_summary):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=14 * mm,
        leftMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"], alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"), spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name="SmallCell", parent=styles["BodyText"], fontSize=7, leading=9
    ))

    story = [
        Paragraph("AI DATA EXPLORER", styles["ReportTitle"]),
        Paragraph("Dataset Analysis Report", styles["Heading2"]),
        Spacer(1, 5),
        Paragraph(f"<b>Dataset:</b> {escape(str(dataset_name))}", styles["BodyText"]),
        Paragraph(f"<b>Report type:</b> {escape(str(report_type))}", styles["BodyText"]),
        Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%d %b %Y, %I:%M %p')}", styles["BodyText"]),
        Spacer(1, 10),
        Paragraph("Dataset Overview", styles["Heading2"]),
    ]

    overview = [
        ["Metric", "Value"],
        ["Rows", f"{len(df):,}"],
        ["Columns", f"{len(df.columns):,}"],
        ["Missing cells", f"{int(df.isna().sum().sum()):,}"],
        ["Duplicate rows", f"{int(df.duplicated().sum()):,}"],
        ["Numeric columns", f"{len(df.select_dtypes(include='number').columns):,}"],
        ["Categorical / other columns", f"{len(df.select_dtypes(exclude='number').columns):,}"],
    ]
    table = Table(overview, colWidths=[65 * mm, 45 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EEF3F8")]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.extend([table, Spacer(1, 12)])

    def add_dataframe_section(title, frame, max_rows=30):
        story.append(Paragraph(title, styles["Heading2"]))
        if frame.empty:
            story.append(Paragraph("No data available for this section.", styles["BodyText"]))
            story.append(Spacer(1, 8))
            return
        display = frame.head(max_rows).copy()
        headers = [str(c) for c in display.columns]
        rows = [[Paragraph(escape(h), styles["SmallCell"]) for h in headers]]
        for row in display.itertuples(index=False, name=None):
            rows.append([
                Paragraph(escape(_format_value(v)), styles["SmallCell"])
                for v in row
            ])
        widths = [max(28 * mm, (landscape(A4)[0] - 28 * mm) / max(1, len(headers)))] * len(headers)
        tbl = Table(rows, repeatRows=1, colWidths=widths, hAlign="LEFT")
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(tbl)
        if len(frame) > max_rows:
            story.append(Paragraph(f"Showing first {max_rows} of {len(frame):,} rows.", styles["Italic"]))
        story.append(Spacer(1, 10))

    if report_type in ("Complete Dataset Report", "Numerical Analysis Report"):
        add_dataframe_section("Numerical Analysis", numeric_summary)
    if report_type in ("Complete Dataset Report", "Categorical Analysis Report"):
        add_dataframe_section("Categorical Analysis", categorical_summary)
    if report_type in ("Complete Dataset Report", "Data Quality Report"):
        add_dataframe_section("Data Quality — Missing Values", missing_summary)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def _make_excel(dataset_name, report_type, df, numeric_summary, categorical_summary, missing_summary):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        overview = pd.DataFrame({
            "Metric": ["Dataset", "Report Type", "Generated", "Rows", "Columns",
                       "Missing Cells", "Duplicate Rows"],
            "Value": [dataset_name, report_type, datetime.now().strftime("%Y-%m-%d %H:%M"),
                      len(df), len(df.columns), int(df.isna().sum().sum()),
                      int(df.duplicated().sum())],
        })
        overview.to_excel(writer, sheet_name="Summary", index=False)
        if report_type in ("Complete Dataset Report", "Numerical Analysis Report") and not numeric_summary.empty:
            numeric_summary.to_excel(writer, sheet_name="Numerical Analysis", index=False)
        if report_type in ("Complete Dataset Report", "Categorical Analysis Report") and not categorical_summary.empty:
            categorical_summary.to_excel(writer, sheet_name="Categorical Analysis", index=False)
        if report_type in ("Complete Dataset Report", "Data Quality Report"):
            missing_summary.to_excel(writer, sheet_name="Data Quality", index=False)
        df.to_excel(writer, sheet_name="Dataset", index=False)

        workbook = writer.book
        header_format = workbook.add_format({
            "bold": True, "font_color": "white", "bg_color": "#17365D",
            "border": 1, "text_wrap": True, "valign": "top"
        })
        for worksheet in writer.sheets.values():
            worksheet.freeze_panes(1, 0)
            worksheet.set_row(0, 28, header_format)
            worksheet.autofilter(0, 0, max(1, worksheet.dim_rowmax), max(0, worksheet.dim_colmax))
            worksheet.set_column(0, max(0, worksheet.dim_colmax), 18)
    output.seek(0)
    return output.getvalue()


def render_report_generation():
    st.title("📑 Report Generation")
    st.caption("Generate downloadable PDF and Excel reports from your datasets.")

    try:
        datasets = load_all_datasets()
    except Exception as exc:
        st.error(f"Unable to load datasets: {exc}")
        return

    if not datasets:
        st.info("No dataset found. Please upload a dataset first.")
        return

    dataset_names = list(datasets.keys())
    selected_dataset = st.selectbox("Select Dataset", dataset_names)
    df = datasets[selected_dataset]

    if df is None or df.empty:
        st.warning("The selected dataset is empty.")
        return

    report_type = st.selectbox(
        "Select Report Type",
        [
            "Complete Dataset Report",
            "Numerical Analysis Report",
            "Categorical Analysis Report",
            "Data Quality Report",
        ],
    )

    numeric_summary, categorical_summary, missing_summary = _get_analysis(df)

    st.markdown("### Dataset Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Rows", f"{len(df):,}")
    c2.metric("Total Columns", f"{len(df.columns):,}")
    c3.metric("Missing Values", f"{int(df.isna().sum().sum()):,}")
    c4.metric("Duplicate Rows", f"{int(df.duplicated().sum()):,}")

    st.markdown("### Report Preview")
    if report_type in ("Complete Dataset Report", "Numerical Analysis Report"):
        st.markdown("**Numerical Analysis**")
        if numeric_summary.empty:
            st.info("No numeric columns found.")
        else:
            st.dataframe(numeric_summary, use_container_width=True)
    if report_type in ("Complete Dataset Report", "Categorical Analysis Report"):
        st.markdown("**Categorical Analysis**")
        if categorical_summary.empty:
            st.info("No categorical columns found.")
        else:
            st.dataframe(categorical_summary, use_container_width=True)
    if report_type in ("Complete Dataset Report", "Data Quality Report"):
        st.markdown("**Missing Values Analysis**")
        st.dataframe(missing_summary, use_container_width=True)

    st.markdown("### Chart Preview")
    chart_candidates = df.select_dtypes(include="number").columns.tolist()
    categorical_candidates = df.select_dtypes(exclude="number").columns.tolist()
    if chart_candidates:
        chart_column = st.selectbox("Numeric Column", chart_candidates)
        chart_type = st.selectbox("Chart Type", ["Histogram", "Box Plot", "Bar Chart"])
        if chart_type == "Histogram":
            fig = px.histogram(df, x=chart_column, title=f"Distribution of {chart_column}")
        elif chart_type == "Box Plot":
            fig = px.box(df, y=chart_column, title=f"Box Plot — {chart_column}")
        else:
            chart_data = df[chart_column].dropna().value_counts().head(15).reset_index()
            chart_data.columns = [chart_column, "Count"]
            fig = px.bar(chart_data, x=chart_column, y="Count", title=f"Top values — {chart_column}")
        st.plotly_chart(fig, use_container_width=True)
    elif categorical_candidates:
        chart_column = st.selectbox("Categorical Column", categorical_candidates)
        chart_data = df[chart_column].fillna("Missing").astype(str).value_counts().head(15).reset_index()
        chart_data.columns = [chart_column, "Count"]
        fig = px.bar(chart_data, x=chart_column, y="Count", title=f"Top categories — {chart_column}")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No suitable columns are available for chart preview.")

    st.markdown("### Download Reports")
    col_pdf, col_excel = st.columns(2)
    with col_pdf:
        if st.button("Generate PDF Report", use_container_width=True):
            try:
                pdf_bytes = _make_pdf(
                    selected_dataset, report_type, df,
                    numeric_summary, categorical_summary, missing_summary
                )
                st.download_button(
                    "⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=f"{_safe_sheet_name(selected_dataset)}_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            except Exception as exc:
                st.error(f"PDF generation failed: {exc}")

    with col_excel:
        if st.button("Generate Excel Report", use_container_width=True):
            try:
                excel_bytes = _make_excel(
                    selected_dataset, report_type, df,
                    numeric_summary, categorical_summary, missing_summary
                )
                st.download_button(
                    "⬇️ Download Excel",
                    data=excel_bytes,
                    file_name=f"{_safe_sheet_name(selected_dataset)}_report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            except Exception as exc:
                st.error(f"Excel generation failed: {exc}")
