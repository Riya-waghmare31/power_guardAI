"""PowerGuard AI — Smart Electricity Monitoring, Consumption Analysis, and Explainable Anomaly Detection.

Main application entry point.
"""

from pathlib import Path
import io
import streamlit as st

from backend.data_processing import load_csv, clean_dataframe
from backend.consumption_model import fit_consumption_baseline
from backend.anomaly_detection import detect_anomalies
from backend.risk_scoring import calculate_risk_scores
from backend.database import initialize_database, log_processing, sync_cases_from_anomalies

from frontend.styles import apply_theme_css, THEME_COLORS
from frontend.overview_page import render_overview
from frontend.consumption_page import render_consumption_page
from frontend.anomaly_page import render_anomaly_page
from frontend.investigation_page import render_investigation_page
from frontend.evaluation_page import render_evaluation_page
from frontend.energy_balance_page import render_energy_balance_page
from frontend.reports_page import render_reports
from frontend.settings_page import render_settings

# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="PowerGuard AI | Electricity Anomaly & Theft Detection",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply global CSS design system
apply_theme_css()

DATASET_PATH = Path(__file__).parent / "electricity_bill_dataset.csv"


# =========================================================
# CACHED DATA PIPELINE EXECUTION
# =========================================================
@st.cache_data(show_spinner="Analyzing electricity consumption and training anomaly models...")
def load_and_analyze_data(file_bytes=None):
    """Execute complete end-to-end data processing and ML pipeline."""
    if file_bytes is None:
        df = load_csv(DATASET_PATH)
    else:
        df = clean_dataframe(__import__("pandas").read_csv(io.BytesIO(file_bytes)))

    # 1. Supervised Physical Consumption Baseline Modeling
    analyzed_df, baseline_model, eval_metrics = fit_consumption_baseline(df)

    # 2. Unsupervised Isolation Forest & Diagnostic Reasoning
    analyzed_df, iso_model = detect_anomalies(analyzed_df)

    # 3. Composite Multi-Factor Risk Scoring
    analyzed_df = calculate_risk_scores(analyzed_df)

    return analyzed_df, eval_metrics


# =========================================================
# MAIN APPLICATION ROUTER
# =========================================================
def main():
    # Initialize SQLite repository
    initialize_database()

    # -----------------------------------------------------
    # SIDEBAR CONTROLS & NAVIGATION
    # -----------------------------------------------------
    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">
                    <div style="width: 32px; height: 32px; border-radius: 8px; background: linear-gradient(135deg, #2563EB, #1D4ED8); display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35); flex-shrink: 0;">
                        <span style="color: #FFFFFF; font-size: 16px; line-height: 1;">⚡</span>
                    </div>
                    <span>PowerGuard AI</span>
                </div>
                <div class="sidebar-brand-subtitle">
                    Enterprise Revenue Protection
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="font-size: 0.76rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #64748B; margin-bottom: 0.5rem;">
                Dataset
            </div>
            """,
            unsafe_allow_html=True,
        )
        uploaded_file = st.file_uploader(
            "Upload Custom Billing CSV",
            type=["csv"],
            help="Upload an optional custom dataset matching the standard schema.",
            key="csv_uploader",
            label_visibility="collapsed",
        )

        # Execute data analysis pipeline
        try:
            if uploaded_file is not None:
                df, metrics = load_and_analyze_data(uploaded_file.getvalue())
                st.success("Uploaded dataset connected.")
            else:
                if not DATASET_PATH.exists():
                    st.error(
                        f"electricity_bill_dataset.csv not found at {DATASET_PATH}. "
                        "Please verify dataset placement."
                    )
                    st.stop()
                df, metrics = load_and_analyze_data()
                st.caption("Default DISCOM dataset active")

        except Exception as err:
            st.error(f"Error initializing data pipeline: {err}")
            st.stop()

        # Sync top high-risk cases to SQLite on first load
        if "db_synced" not in st.session_state:
            sync_cases_from_anomalies(df, top_limit=300)
            log_processing(len(df))
            st.session_state["db_synced"] = True

        st.markdown(
            """
            <div style="font-size: 0.76rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #64748B; margin-top: 1.25rem; margin-bottom: 0.5rem;">
                Navigation
            </div>
            """,
            unsafe_allow_html=True,
        )
        selected_page = st.radio(
            "Navigation",
            [
                "Overview",
                "Consumption Analysis",
                "AI Anomaly Detection",
                "Investigation Center",
                "Energy Balance & Loss Audit",
                "Reports",
                "Settings",
            ],
            index=0,
            key="main_nav_radio",
            label_visibility="collapsed",
        )

    # -----------------------------------------------------
    # PAGE ROUTING
    # -----------------------------------------------------
    if selected_page == "Overview":
        render_overview(df)

    elif selected_page == "Consumption Analysis":
        render_consumption_page(df)

    elif selected_page == "AI Anomaly Detection":
        render_anomaly_page(df)

    elif selected_page == "Investigation Center":
        render_investigation_page(df)

    elif selected_page == "Energy Balance & Loss Audit":
        render_energy_balance_page(df)

    elif selected_page == "Reports":
        render_reports(df)

    elif selected_page == "Settings":
        render_settings(df)


if __name__ == "__main__":
    main()
