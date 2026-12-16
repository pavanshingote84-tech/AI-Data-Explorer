import io
import copy
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    Table,
    TableStyle
)
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.io as pio


CHART_TYPES = [
    "Bar Chart",
    "Line Chart",
    "Pie Chart",
    "Donut Chart",
    "Scatter Plot",
    "Histogram",
    "Area Chart",
    "Box Plot",
    "Violin Plot",
    "Heatmap",
    "Treemap",
    "Sunburst",
]


def render_data_visualization():

    st.markdown("### 📈 Data Visualization Studio")
    st.caption("Build interactive dashboards with multiple charts and filters.")

    datasets = st.session_state.get("datasets", {})

    if not datasets:
        st.warning("Please upload a dataset first.")
        return

    dataset_name = st.selectbox(
        "Select Dataset",
        list(datasets.keys()),
        key="dv_dataset"
    )

    df = datasets[dataset_name]

    if df.empty:
        st.warning("Selected dataset is empty.")
        return

    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    all_columns = df.columns.tolist()

    if not numeric_columns:
        st.warning("This dataset does not contain numeric columns.")
        return

    st.markdown("---")
    st.markdown("#### ⚙️ Dashboard Configuration")

    with st.form("dashboard_configuration"):

        col1, col2 = st.columns(2)

        with col1:
            selected_charts = st.multiselect(
                "Select Multiple Chart Types",
                CHART_TYPES,
                default=["Bar Chart", "Pie Chart"],
                key="dv_chart_types"
            )

        with col2:
            x_axis = st.selectbox(
                "Select Category / X-Axis",
                all_columns,
                key="dv_x_axis"
            )

            y_axis = st.selectbox(
                "Select Numeric / Y-Axis",
                numeric_columns,
                key="dv_y_axis"
            )
        st.markdown("#### 🧮 Custom Measures")

        measure_name = st.text_input(
            "Measure Name",
            value="Total Loan Amount"
        )

        measure_column = st.selectbox(
            "Select Measure Column",
            numeric_columns,
            key="dv_measure_column"
        )

        measure_function = st.selectbox(
            "Select Calculation",
            ["SUM", "AVERAGE", "COUNT", "MIN", "MAX"],
            key="dv_measure_function"
        )

        add_measure = st.checkbox(
            "Add this measure to KPI Cards",
            value=True
        )

        st.markdown("#### 🎛️ Dashboard Filters")

        filter_columns = st.multiselect(
            "Choose fields to use as slicers",
            all_columns,
            key="dv_filter_columns"
        )

        #

        generate = st.form_submit_button(
            "🚀 Generate Dashboard",
            use_container_width=True
        )

    if generate:

        filtered_df = df.copy()

        #

        if filtered_df.empty:
            st.warning("No records found for the selected filters.")
            return
        st.session_state["dv_slicer_columns"] = filter_columns 
        st.session_state["dv_dashboard_data"] = filtered_df
        st.session_state["dv_dashboard_charts"] = selected_charts
        st.session_state["dv_dashboard_x"] = x_axis
        st.session_state["dv_dashboard_y"] = y_axis
        st.session_state["dv_dashboard_dataset"] = dataset_name

        st.session_state["dv_custom_measure"] = {
            "name": measure_name,
            "column": measure_column,
            "function": measure_function,
            "enabled": add_measure
        }

    if "dv_dashboard_data" not in st.session_state:
        st.info("Select your charts and filters, then click Generate Dashboard.")
        return

    if st.session_state["dv_dashboard_dataset"] != dataset_name:
        st.info("Generate the dashboard again for the newly selected dataset.")
        return

    dashboard_df = st.session_state["dv_dashboard_data"]
    slicer_columns = st.session_state.get("dv_slicer_columns", [])
    selected_filters = {}

    st.markdown("#### 🎛️ Dashboard Slicers")

    slicer_layout = st.columns(max(1, len(slicer_columns)))

    for index, column in enumerate(slicer_columns):
        options = dashboard_df[column].dropna().unique().tolist()

        if len(options) > 100:
            options = options[:100]

        with slicer_layout[index]:
            selected_filters[column] = st.multiselect(
                column.replace("_", " ").title(),
                options,
                key=f"dv_live_slicer_{index}"
            )

    for column, values in selected_filters.items():
        if values:
            dashboard_df = dashboard_df[
                dashboard_df[column].isin(values)
            ]

    if dashboard_df.empty:
        st.warning("No records found for the selected filters.")
        return
    charts = st.session_state["dv_dashboard_charts"]
    x_axis = st.session_state["dv_dashboard_x"]
    y_axis = st.session_state["dv_dashboard_y"]

    st.markdown("---")
    st.markdown("#### 📊 Dashboard Overview")


    custom_measure = st.session_state.get("dv_custom_measure", {})
    show_custom = custom_measure.get("enabled", False)

    kpi_columns = st.columns(5 if show_custom else 4)

    with kpi_columns[0]:
        st.metric("Total Records", f"{len(dashboard_df):,}")

    with kpi_columns[1]:
        st.metric("Total Columns", len(dashboard_df.columns))

    with kpi_columns[2]:
        st.metric(
            f"Total {y_axis}",
            f"{dashboard_df[y_axis].sum():,.2f}"
        )

    with kpi_columns[3]:
        st.metric(
            f"Average {y_axis}",
            f"{dashboard_df[y_axis].mean():,.2f}"
        )

    if show_custom:
        column = custom_measure["column"]
        function = custom_measure["function"]

        if function == "SUM":
            value = dashboard_df[column].sum()
        elif function == "AVERAGE":
            value = dashboard_df[column].mean()
        elif function == "COUNT":
            value = dashboard_df[column].count()
        elif function == "MIN":
            value = dashboard_df[column].min()
        else:
            value = dashboard_df[column].max()

        with kpi_columns[4]:
            st.metric(
                custom_measure["name"] or function,
                f"{value:,.2f}"
            )


    st.markdown("---")
    st.markdown("#### 📈 Interactive Dashboard")

    chart_figures = []

    def category_data():
        result = (
            dashboard_df.groupby(x_axis, dropna=False)[y_axis]
            .sum()
            .reset_index()
            .sort_values(y_axis, ascending=False)
        )
        return result.head(20)

    chart_columns = st.columns(3)

    for index, chart_type in enumerate(charts):

        fig = None

        if chart_type == "Bar Chart":
            fig = px.bar(
                category_data(),
                x=x_axis,
                y=y_axis,
                title=f"{y_axis} by {x_axis}"
            )

        elif chart_type == "Line Chart":
            line_df = dashboard_df[[x_axis, y_axis]].copy()
            if not pd.api.types.is_numeric_dtype(line_df[x_axis]):
                line_df = category_data()
            fig = px.line(
                line_df,
                x=x_axis,
                y=y_axis,
                title=f"{y_axis} Trend"
            )

        elif chart_type == "Pie Chart":
            fig = px.pie(
                category_data(),
                names=x_axis,
                values=y_axis,
                title=f"{y_axis} Distribution"
            )

        elif chart_type == "Donut Chart":
            fig = px.pie(
                category_data(),
                names=x_axis,
                values=y_axis,
                hole=0.55,
                title=f"{y_axis} Donut Distribution"
            )

        elif chart_type == "Scatter Plot":
            scatter_df = dashboard_df[[x_axis, y_axis]].dropna()
            if len(scatter_df) > 5000:
                scatter_df = scatter_df.sample(5000, random_state=42)
            fig = px.scatter(
                scatter_df,
                x=x_axis,
                y=y_axis,
                title=f"{y_axis} vs {x_axis}"
            )

        elif chart_type == "Histogram":
            fig = px.histogram(
                dashboard_df,
                x=y_axis,
                title=f"{y_axis} Distribution"
            )

        elif chart_type == "Area Chart":
            fig = px.area(
                category_data(),
                x=x_axis,
                y=y_axis,
                title=f"{y_axis} Area Chart"
            )

        elif chart_type == "Box Plot":
            fig = px.box(
                dashboard_df,
                x=x_axis,
                y=y_axis,
                title=f"{y_axis} Box Plot"
            )

        elif chart_type == "Violin Plot":
            fig = px.violin(
                dashboard_df,
                x=x_axis,
                y=y_axis,
                box=True,
                title=f"{y_axis} Violin Plot"
            )

        elif chart_type == "Heatmap":
            heat_df = dashboard_df[numeric_columns].corr()
            fig = px.imshow(
                heat_df,
                text_auto=True,
                aspect="auto",
                title="Correlation Heatmap"
            )

        elif chart_type == "Treemap":
            fig = px.treemap(
                category_data(),
                path=[x_axis],
                values=y_axis,
                title=f"{y_axis} Treemap"
            )

        elif chart_type == "Sunburst":
            fig = px.sunburst(
                category_data(),
                path=[x_axis],
                values=y_axis,
                title=f"{y_axis} Sunburst"
            )

        if fig is not None:
            fig.update_layout(
                height=320,
                margin=dict(l=15, r=15, t=45, b=15),
                template="plotly_dark"
            )
            chart_figures.append((chart_type, fig))

            with chart_columns[index % 3]:
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key=f"dv_chart_{index}"
                )
    if chart_figures:
        pdf_buffer = io.BytesIO()

        pdf_doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=landscape(A4),
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30
        )

        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph(
            "AI Data Explorer Dashboard",
            styles["Title"]
        ))
        story.append(Spacer(1, 15))


        kpi_data = [
            ["Metric", "Value"],
            ["Total Records", f"{len(dashboard_df):,}"],
            ["Total Columns", str(len(dashboard_df.columns))],
            [f"Total {y_axis}", f"{dashboard_df[y_axis].sum():,.2f}"],
            [f"Average {y_axis}", f"{dashboard_df[y_axis].mean():,.2f}"]
        ]

        if show_custom:
            kpi_data.append([
                custom_measure["name"] or function,
                f"{value:,.2f}"
            ])

        kpi_table = Table(kpi_data, hAlign="LEFT")
        kpi_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B5E")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))

        story.append(kpi_table)
        story.append(Spacer(1, 15))



        chart_grid = []

        for chart_name, fig in chart_figures:
            pdf_fig = copy.deepcopy(fig)

            pdf_fig.update_layout(
                template="plotly_white",
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(color="#1F2937"),
                title_font=dict(color="#111827"),
                legend=dict(font=dict(color="#1F2937"))
            )

            pdf_fig.update_xaxes(
                color="#374151",
                gridcolor="#E5E7EB"
            )

            pdf_fig.update_yaxes(
                color="#374151",
                gridcolor="#E5E7EB"
            )

            chart_image = pdf_fig.to_image(
                format="png",
                width=600,
                height=350
            )

            image_buffer = io.BytesIO(chart_image)

            chart_img = Image(
                image_buffer,
                width=250,
                height=145
            )

            chart_cell = [
                Paragraph(chart_name, styles["Heading3"]),
                chart_img
            ]

            chart_grid.append(chart_cell)

        chart_rows = []

        for i in range(0, len(chart_grid), 3):
            row = chart_grid[i:i + 3]

            while len(row) < 3:
                row.append("")

            chart_rows.append(row)

        chart_table = Table(
            chart_rows,
            colWidths=[255, 255, 255],
            hAlign="CENTER"
        )

        chart_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))

        story.append(chart_table)

        pdf_doc.build(story)

        pdf_buffer.seek(0)

        st.download_button(
            "⬇️ Export Dashboard (PDF)",
            data=pdf_buffer.getvalue(),
            file_name="AI_Data_Explorer_Dashboard.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="pdf_dashboard_download"
        )


    

         


 
        html_parts = [
            "<html><head><meta charset='utf-8'></head><body>",
            "<h1>AI Data Explorer Dashboard</h1>"
        ]

        for chart_name, fig in chart_figures:
            html_parts.append(f"<h2>{chart_name}</h2>")
            html_parts.append(
                pio.to_html(
                    fig,
                    full_html=False,
                    include_plotlyjs="cdn"
                )
            )

       
        html_parts.append("</body></html>")
        dashboard_html = "\n".join(html_parts)

        st.download_button(
            "⬇️ Export Dashboard (HTML)",
            data=dashboard_html,
            file_name="AI_Data_Explorer_Dashboard.html",
            mime="text/html",
            use_container_width=True,
            key="html_dashboard_download"
        )
# 125 