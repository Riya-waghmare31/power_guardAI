"""Investigation Center Page for PowerGuard AI.
Provides persistent SQLite case management, prioritized meter queues,
officer audit notes, status transitions, and exportable dossier reports.
"""

import streamlit as st

from backend.database import (
    get_case_statistics,
    get_investigation_cases,
    update_case,
)
from frontend.styles import THEME_COLORS


def render_investigation_page(df):
    """Render operational case management interface backed by persistent SQLite storage."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Electricity Loss Investigation Center</h1>
            <p>Persistent revenue protection case management and field inspection tracking</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    stats = get_case_statistics()

    # ---------------------------------------------------------
    # 1. CASE STATISTICS (Clean 4-Card KPI Row)
    # ---------------------------------------------------------
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Active Cases", f"{stats['total_cases']:,}")
    k2.metric("Pending Review", f"{stats['pending']:,}")
    k3.metric("Inspections In Progress", f"{stats['scheduled'] + stats['active']:,}")
    k4.metric(
        "Confirmed Theft",
        f"{stats['theft_confirmed']:,}",
        delta=f"{stats['cleared']} cleared",
        delta_color="off",
    )

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 2. CASE FILTERS & QUEUE
    # ---------------------------------------------------------
    st.markdown("### 📋 Prioritized Investigation Docket")
    st.caption("Cases saved in SQLite persistent storage surviving application restarts.")

    f_col1, f_col2, f_col3 = st.columns(3)
    with f_col1:
        sel_status = st.selectbox(
            "Filter by Case Status:",
            [
                "ALL",
                "PENDING REVIEW",
                "FIELD INSPECTION SCHEDULED",
                "UNDER INVESTIGATION",
                "TAMPERING CONFIRMED",
                "CLEARED NORMAL",
            ],
            key="inv_filter_status",
        )
    with f_col2:
        sel_prio = st.selectbox(
            "Filter by Priority:",
            ["ALL", "P1 - URGENT", "P2 - HIGH", "P3 - MEDIUM", "P4 - ROUTINE"],
            key="inv_filter_prio",
        )
    with f_col3:
        all_cities = sorted(df["City"].unique())
        sel_city = st.selectbox(
            "Filter by City:",
            ["ALL"] + all_cities,
            key="inv_filter_city",
        )

    cases_df = get_investigation_cases(
        status=sel_status,
        priority=sel_prio,
        city=sel_city,
    )

    if cases_df.empty:
        st.info("No investigation cases match the selected filters.")
        return

    st.write(f"Showing **{len(cases_df):,}** cases in queue:")

    # Clean display columns (5-7 key fields)
    display_cols = [
        "record_id",
        "city",
        "risk_score",
        "priority",
        "status",
        "assigned_officer",
        "updated_at",
    ]

    st.dataframe(
        cases_df[display_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "record_id": "Meter ID",
            "city": "City",
            "risk_score": st.column_config.NumberColumn("Risk Score", format="%.1f"),
            "priority": "Priority",
            "status": "Audit Status",
            "assigned_officer": "Assigned Squad",
            "updated_at": "Last Updated",
        },
    )

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 3. CASE ACTION & OFFICER NOTES EDITOR (Single-Column Form)
    # ---------------------------------------------------------
    st.markdown("### ✏️ Case Review & Officer Field Action Editor")

    case_ids = cases_df["record_id"].tolist()
    active_record_id = st.selectbox("Select Case to Update / Review:", case_ids, key="inv_case_sel")
    case_row = cases_df[cases_df["record_id"] == active_record_id].iloc[0]

    # Case Summary Card
    st.markdown(
        f"""
        <div class="pg-card">
            <div class="pg-card-title">
                <span>Case #{case_row['case_id']}: Meter <b>{case_row['record_id']}</b></span>
                <span class="badge {'badge-high' if case_row['risk_score'] >= 70 else 'badge-mod'}">
                    Risk: {case_row['risk_score']:.1f}/100 | {case_row['priority']}
                </span>
            </div>
            <div style="font-size: 0.95rem; line-height: 1.6;">
                <b>Location & Utility:</b> {case_row['city']} — {case_row['company']}<br>
                <b>Billed Consumption:</b> {case_row['monthly_hours']:.1f} kWh (Expected: {case_row.get('expected_hours', 0.0):.1f} kWh, Deviation: {case_row.get('deviation_pct', 0.0):+.1f}%)<br>
                <b>Primary Alert Reason:</b> {case_row.get('flagged_reason', 'N/A')}<br>
                <b>Recommended Field Action:</b> <span style="color: {THEME_COLORS['blue']};">{case_row.get('recommended_action', 'N/A')}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Status & Notes Form in 2 columns
    edit_left, edit_right = st.columns(2)

    status_options = [
        "PENDING REVIEW",
        "FIELD INSPECTION SCHEDULED",
        "UNDER INVESTIGATION",
        "TAMPERING CONFIRMED",
        "CLEARED NORMAL",
    ]
    curr_status_idx = (
        status_options.index(case_row["status"])
        if case_row["status"] in status_options
        else 0
    )

    prio_options = ["P1 - URGENT", "P2 - HIGH", "P3 - MEDIUM", "P4 - ROUTINE"]
    curr_prio_idx = (
        prio_options.index(case_row["priority"])
        if case_row["priority"] in prio_options
        else 1
    )

    with edit_left:
        new_status = st.selectbox(
            "Update Case Status:",
            status_options,
            index=curr_status_idx,
            key="inv_edit_status",
        )
        new_priority = st.selectbox(
            "Update Priority:",
            prio_options,
            index=curr_prio_idx,
            key="inv_edit_prio",
        )
        new_officer = st.text_input(
            "Assigned Officer / Squad:",
            value=case_row.get("assigned_officer", "Unassigned"),
            key="inv_edit_officer",
        )

    with edit_right:
        new_notes = st.text_area(
            "Officer Field Audit Notes & Findings:",
            value=case_row.get("officer_notes", ""),
            height=130,
            help="Document physical inspection findings, tamper seal status, clamp readings, or audit clearance reasons.",
            key="inv_edit_notes",
        )

    if st.button("💾 Save Case Updates to Database", key="inv_save_btn"):
        success = update_case(
            record_id=case_row["record_id"],
            status=new_status,
            assigned_officer=new_officer,
            officer_notes=new_notes,
            priority=new_priority,
        )
        if success:
            st.success(f"Case {case_row['record_id']} successfully updated in SQLite database!")
            st.rerun()
        else:
            st.error("Failed to update case in database.")

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 4. EXPORT INVESTIGATION DOSSIER
    # ---------------------------------------------------------
    st.markdown("### 📥 Export Official Investigation Dossier")
    st.caption("Download all case tracking records, officer notes, and evidence for revenue protection filing.")

    csv_data = cases_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Investigation Docket (CSV)",
        data=csv_data,
        file_name="powerguard_investigation_docket.csv",
        mime="text/csv",
        key="btn_download_cases",
    )
