"""Reports and Audit Data Export Page for PowerGuard AI.
Allows compliance and utility officers to export analytical summaries,
high-risk anomaly dockets, and investigation dossiers in CSV format.
"""

import streamlit as st

from backend.analytics import (
    appliance_analysis,
    city_analysis,
    company_analysis,
    highest_risk_records,
    monthly_analysis,
)
from backend.database import get_investigation_cases


def _csv_download_button(data, filename: str, label: str):
    st.download_button(
        label=label,
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=f"dl_{filename}",
    )


def render_reports(df):
    """Render exportable reports interface."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Reports & Audit Export Center</h1>
            <p>Generate and download official compliance reports, anomaly dockets, and regional summaries</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    report_type = st.selectbox(
        "Select Report Type to Preview & Download:",
        [
            "High-Risk Anomaly Docket (Priority Audit Queue)",
            "Active Investigation Docket (From SQLite Database)",
            "Monthly Electricity Consumption & Baseline Report",
            "City-wise Consumption & Risk Benchmark",
            "Power Distribution Company (DISCOM) Report",
            "Appliance Correlation & Operating Load Analysis",
            "Full Analyzed Dataset (All Features & Predictions)",
        ],
        key="rep_type_select",
    )

    if report_type == "High-Risk Anomaly Docket (Priority Audit Queue)":
        export_cols = [
            "Record ID",
            "City",
            "Company",
            "Month",
            "MonthlyHours",
            "ExpectedHours",
            "DeviationPct",
            "ElectricityBill",
            "Risk Score",
            "Risk Level",
            "anomaly_category",
            "anomaly_reason",
            "recommended_action",
        ]
        report_df = (
            df[df["Risk Level"].isin(["HIGH", "MODERATE"])]
            .sort_values("Risk Score", ascending=False)[export_cols]
        )
        filename = "powerguard_high_risk_anomalies.csv"
        desc = "Prioritized list of anomalous meters exhibiting severe consumption deviations or multivariate outlier scores."

    elif report_type == "Active Investigation Docket (From SQLite Database)":
        report_df = get_investigation_cases()
        filename = "powerguard_investigation_docket.csv"
        desc = "Official case management records including assigned field officers, investigation statuses, and audit notes."

    elif report_type == "Monthly Electricity Consumption & Baseline Report":
        report_df = monthly_analysis(df)
        filename = "powerguard_monthly_consumption_report.csv"
        desc = "Aggregated monthly consumption, billing, tariff rates, and baseline comparisons."

    elif report_type == "City-wise Consumption & Risk Benchmark":
        report_df = city_analysis(df)
        filename = "powerguard_city_benchmark_report.csv"
        desc = "City-level billing averages, total energy demand, and collective risk indices."

    elif report_type == "Power Distribution Company (DISCOM) Report":
        report_df = company_analysis(df)
        filename = "powerguard_discom_report.csv"
        desc = "Comparative performance and total revenue statistics for all 32 power utilities."

    elif report_type == "Appliance Correlation & Operating Load Analysis":
        report_df = appliance_analysis(df)
        filename = "powerguard_appliance_correlation_report.csv"
        desc = "Appliance daily operating runtimes and their statistical correlation to consumption."

    else:
        report_df = df
        filename = "powerguard_full_analyzed_dataset.csv"
        desc = "Complete 45,345 records with engineered baseline predictions, anomaly diagnostics, and risk scores."

    st.markdown(f"**Report Description:** {desc}")
    st.write(f"Total Rows: **{len(report_df):,}**")

    # Preview table
    st.dataframe(report_df.head(100), use_container_width=True, hide_index=True)

    _csv_download_button(report_df, filename, f"📥 Download {filename}")
