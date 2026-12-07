"""Explainable Anomaly Detection Page for PowerGuard AI.
Provides transparent actual vs expected consumption diagnostics,
interpretable alerts with actionable next steps, and 1-click case escalation.
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from backend.database import get_case_by_record_id, update_case
from frontend.styles import THEME_COLORS, style_plotly_figure

SUMMARY_COLUMNS = [
    "Record ID",
    "City",
    "Month",
    "MonthlyHours",
    "ExpectedHours",
    "DeviationPct",
    "ElectricityBill",
    "Risk Score",
    "Risk Level",
]


def render_anomaly_page(df):
    """Render explainable AI anomaly detection dashboard."""
    st.markdown(
        """
        <div class="page-header">
            <h1>AI Anomaly Detection & Diagnostic Engine</h1>
            <p>Multidimensional Isolation Forest paired with physical appliance baseline residuals</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # 1. ACTUAL VS EXPECTED CONSUMPTION SCATTER PLOT
    # ---------------------------------------------------------
    st.markdown("### Actual Consumption vs. Expected Appliance Baseline")
    st.caption(
        "Meters falling significantly below the 45° diagonal exhibit potential meter tampering or shunt bypass. "
        "Meters far above the diagonal represent severe over-consumption spikes or electrical faults."
    )

    # Sample a representative subset for ultra-fast, smooth rendering if dataframe is large
    plot_sample = df.sample(n=min(3000, len(df)), random_state=42)

    fig_scatter = px.scatter(
        plot_sample,
        x="ExpectedHours",
        y="MonthlyHours",
        color="Risk Level",
        color_discrete_map={
            "LOW": THEME_COLORS["teal"],
            "MODERATE": THEME_COLORS["amber"],
            "HIGH": THEME_COLORS["red"],
        },
        hover_data=["Record ID", "City", "DeviationPct", "ElectricityBill"],
        labels={
            "ExpectedHours": "Expected Baseline Usage (kWh)",
            "MonthlyHours": "Actual Metered Usage (kWh)",
            "DeviationPct": "Deviation (%)",
        },
        opacity=0.75,
    )

    # Add 45-degree parity line
    max_val = max(plot_sample["ExpectedHours"].max(), plot_sample["MonthlyHours"].max())
    fig_scatter.add_trace(
        go.Scatter(
            x=[0, max_val],
            y=[0, max_val],
            mode="lines",
            name="Normal 1:1 Parity",
            line=dict(color=THEME_COLORS["text_secondary"], dash="dot", width=1.5),
            hoverinfo="skip",
        )
    )

    style_plotly_figure(fig_scatter, height=400)
    st.plotly_chart(fig_scatter, use_container_width=True, config={"displaylogo": False})

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 2. FILTERED ANOMALY EXPLORATION (Clean 3-Column Filter)
    # ---------------------------------------------------------
    st.markdown("### 🔎 Prioritized Meter Queue")
    st.caption("Filter and audit anomalous consumption records.")

    f1, f2, f3 = st.columns(3)
    with f1:
        sel_risks = st.multiselect(
            "Filter by Risk Level",
            ["HIGH", "MODERATE", "LOW"],
            default=["HIGH", "MODERATE"],
            key="ano_filter_risk",
        )
    with f2:
        sel_cities = st.multiselect(
            "Filter by City",
            sorted(df["City"].unique()),
            default=[],
            key="ano_filter_city",
        )
    with f3:
        min_risk_val = st.slider(
            "Minimum Risk Score",
            min_value=0.0,
            max_value=100.0,
            value=40.0,
            step=5.0,
            key="ano_filter_score",
        )

    # Apply filters
    filtered_df = df[df["Risk Score"] >= min_risk_val]
    if sel_risks:
        filtered_df = filtered_df[filtered_df["Risk Level"].isin(sel_risks)]
    if sel_cities:
        filtered_df = filtered_df[filtered_df["City"].isin(sel_cities)]

    st.write(f"Showing **{len(filtered_df):,}** matching meters (sorted by risk score):")

    # Clean, concise table: only essential 7-8 columns displayed
    table_view = (
        filtered_df.sort_values("Risk Score", ascending=False)[SUMMARY_COLUMNS]
        .head(200)
        .copy()
    )

    st.dataframe(
        table_view,
        use_container_width=True,
        hide_index=True,
        column_config={
            "MonthlyHours": st.column_config.NumberColumn("Actual (kWh)", format="%.1f"),
            "ExpectedHours": st.column_config.NumberColumn("Expected (kWh)", format="%.1f"),
            "DeviationPct": st.column_config.NumberColumn("Deviation %", format="%+.1f%%"),
            "ElectricityBill": st.column_config.NumberColumn("Bill (₹)", format="₹%.0f"),
            "Risk Score": st.column_config.ProgressColumn(
                "Risk Score", min_value=0, max_value=100, format="%.1f"
            ),
        },
    )

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 3. INTERACTIVE METER DIAGNOSTIC & INVESTIGATION ESCALATION
    # ---------------------------------------------------------
    if not filtered_df.empty:
        st.markdown("### 📄 Explainable Meter Diagnostic & Field Action Dossier")
        
        top_candidates = (
            filtered_df.sort_values("Risk Score", ascending=False)["Record ID"]
            .head(100)
            .tolist()
        )

        selected_id = st.selectbox(
            "Select Meter to Inspect Details & Investigation Reasons:",
            top_candidates,
            key="ano_select_inspect",
        )

        record = filtered_df[filtered_df["Record ID"] == selected_id].iloc[0]

        # Single-column structured explanation box
        st.markdown(
            f"""
            <div class="pg-card" style="border-left: 5px solid {THEME_COLORS['red'] if record['Risk Level'] == 'HIGH' else THEME_COLORS['amber']};">
                <div class="pg-card-title">
                    <span>Meter Dossier: <b>{record['Record ID']}</b> ({record['City']} — {record['Company']})</span>
                    <span class="badge {'badge-high' if record['Risk Level'] == 'HIGH' else 'badge-mod'}">
                        {record['Risk Level']} RISK ({record['Risk Score']:.1f}/100)
                    </span>
                </div>
                <div style="font-size: 0.95rem; margin-bottom: 12px; line-height: 1.6;">
                    <b>Diagnostic Anomaly Classification:</b> {record.get('anomaly_category', 'Unusual Consumption')}<br>
                    <b>Specific Evidence Supporting Flag:</b><br>
                    <span style="color: {THEME_COLORS['text_main']};">{record['anomaly_reason']}</span>
                </div>
                <div style="background-color: #F8FAFC; border: 1px dashed {THEME_COLORS['border']}; border-radius: 8px; padding: 12px; margin-top: 10px;">
                    <b style="color: {THEME_COLORS['navy']};">Recommended Next Investigation Step:</b><br>
                    <span style="color: {THEME_COLORS['blue']}; font-weight: 500;">{record['recommended_action']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Technical Telemetry Metrics in clean 4-card row
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Actual Billed Usage", f"{record['MonthlyHours']:.1f} kWh")
        m2.metric("Expected Baseline", f"{record['ExpectedHours']:.1f} kWh")
        m3.metric(
            "Consumption Deviation",
            f"{record['DeviationPct']:+.1f}%",
            delta=f"{record['ResidualHours']:+.1f} kWh",
            delta_color="inverse",
        )
        m4.metric("Actual Bill Amount", f"₹{record['ElectricityBill']:,.2f}")

        # Appliance Load Context in 2-column comparison
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown("**Connected Household Appliances Load Profile**")
            app_info = {
                "Air Conditioners": f"{int(record['AirConditioner'])} unit(s)",
                "Ceiling Fans": f"{record['Fan']:.0f} hrs/day",
                "Television": f"{record['Television']:.0f} hrs/day",
                "Refrigerator": f"{record['Refrigerator']:.0f} hrs/day",
                "Computer Monitor": f"{record['Monitor']:.0f} hrs/day",
            }
            st.table(app_info)

        with c_right:
            st.markdown("**Direct Action: Escalate to Investigation Center**")
            st.write(
                "Submit this suspicious meter into the persistent SQLite investigation queue "
                "for field dispatch and revenue protection tracking."
            )

            esc_priority = st.selectbox(
                "Assign Priority Level:",
                ["P1 - URGENT", "P2 - HIGH", "P3 - MEDIUM"],
                index=0 if record["Risk Level"] == "HIGH" else 1,
                key="esc_prio_select",
            )
            esc_officer = st.text_input(
                "Assign Field Officer / Squad:",
                value="Squad Alpha - Meter Audit Team",
                key="esc_officer_input",
            )
            esc_notes = st.text_area(
                "Officer Audit Instructions / Notes:",
                value=f"Dispatched for {record.get('anomaly_category', 'Anomaly Audit')}. Check physical tamper seals.",
                key="esc_notes_input",
            )

            if st.button("🚨 Escalate & Save Case to Database", key="btn_escalate"):
                update_case(
                    record_id=record["Record ID"],
                    status="FIELD INSPECTION SCHEDULED",
                    assigned_officer=esc_officer,
                    officer_notes=esc_notes,
                    priority=esc_priority,
                )
                st.success(
                    f"Case for {record['Record ID']} escalated and persisted successfully to SQLite! "
                    "View active status in Investigation Center."
                )
