"""Settings and Database Administration Page for PowerGuard AI."""

from pathlib import Path
import streamlit as st

from backend.database import get_case_statistics, get_db_path, sync_cases_from_anomalies
from frontend.styles import THEME_COLORS


def render_settings(df):
    """Render database management and maintenance settings."""
    st.markdown(
        """
        <div class="page-header">
            <h1>System Settings & Administration</h1>
            <p>Manage application data and database maintenance.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    db_path = get_db_path()
    stats = get_case_statistics()

    # Primary SQLite Database Maintenance Card
    st.markdown(
        f"""
        <div class="pg-card" style="margin-bottom: 1.5rem;">
            <div class="pg-card-title">
                <span>SQLite Database Maintenance</span>
                <span class="badge badge-blue">Active Storage</span>
            </div>
            <div style="font-size: 0.95rem; color: #475569; line-height: 1.6;">
                <b>Database Location:</b> <code>{db_path.name}</code> &nbsp;|&nbsp; 
                <b>Storage Engine:</b> SQLite 3 &nbsp;|&nbsp; 
                <b>Status:</b> Operational
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Investigation Docket Telemetry")

    # Clean Grid of 6 Telemetry Metrics (Responsive 3-column rows)
    row1_c1, row1_c2, row1_c3 = st.columns(3)
    with row1_c1:
        st.metric("Total Persistent Cases", f"{stats['total_cases']:,}")
    with row1_c2:
        st.metric("Pending Review", f"{stats['pending']:,}")
    with row1_c3:
        st.metric("Field Inspections", f"{stats['scheduled']:,}")

    row2_c1, row2_c2, row2_c3 = st.columns(3)
    with row2_c1:
        st.metric("Under Investigation", f"{stats['active']:,}")
    with row2_c2:
        st.metric("Confirmed Cases", f"{stats['theft_confirmed']:,}")
    with row2_c3:
        st.metric("Cleared Cases", f"{stats['cleared']:,}")

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Database Maintenance Operations
    st.markdown("### Database Operations")
    st.caption("Manage database synchronization and application cache.")

    op_col1, op_col2 = st.columns(2)
    with op_col1:
        st.markdown(
            """
            <div style="font-size: 0.88rem; color: #64748B; margin-bottom: 0.6rem; min-height: 40px;">
                Synchronize new high-risk and anomalous meters from the current dataset into the persistent SQLite queue without overwriting existing audit notes.
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Resynchronize High-Risk Meters to Database", key="btn_resync", use_container_width=True):
            newly_added = sync_cases_from_anomalies(df, top_limit=300)
            st.success(f"Synchronized! {newly_added} new cases added to SQLite queue without overwriting existing notes.")
            st.rerun()

    with op_col2:
        st.markdown(
            """
            <div style="font-size: 0.88rem; color: #64748B; margin-bottom: 0.6rem; min-height: 40px;">
                Flush cached machine learning models, computed anomaly matrices, and session state to refresh all calculations.
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Clear All Session Cache", key="btn_clear_cache", use_container_width=True):
            st.cache_data.clear()
            st.session_state.clear()
            st.success("Application cache cleared successfully!")
            st.rerun()
