"""Executive Overview Dashboard Page for PowerGuard AI.
Follows strict layout constraints:
- 4 top-level KPIs in a clean row with colored accent indicators
- Max 2 columns for comparative visualizations
- Professional navy, blue, teal, amber, red palette
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from backend.analytics import city_analysis, monthly_analysis, overall_summary
from frontend.styles import THEME_COLORS, style_plotly_figure


def render_overview(df):
    """Render high-level executive electricity consumption and risk overview."""
    summary = overall_summary(df)

    # Top Live Status Indicator
    st.markdown(
        """
        <div class="live-status-bar">
            <div class="live-dot"></div>
            <span>LIVE GRID TELEMETRY &bull; 45,345 SMART METERS STREAMING &bull; REVENUE PROTECTION ONLINE</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="page-header">
            <h1>Executive Overview</h1>
            <p>Smart Electricity Monitoring & Revenue Protection Intelligence System</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # 1. TOP 4 KEY PERFORMANCE INDICATORS (Strict 4-Card Layout)
    # ---------------------------------------------------------
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    with kpi1:
        st.metric(
            label="Meters Monitored",
            value=f"{summary['total_records']:,}",
            help="Total active smart electricity consumer meters in dataset",
        )

    with kpi2:
        st.metric(
            label="Average Monthly Bill",
            value=f"₹{summary['average_bill']:,.0f}",
            delta=f"{summary['average_hours']:.1f} kWh / mo",
            delta_color="off",
            help="Average consumer bill and monthly energy consumption",
        )

    with kpi3:
        st.metric(
            label="High-Risk Anomalies",
            value=f"{summary['high_risk']:,}",
            delta=f"{summary['moderate_risk']:,} under review",
            delta_color="inverse",
            help="Meters exhibiting severe consumption collapse or bypass signatures",
        )

    with kpi4:
        st.metric(
            label="Est. Unmetered Exposure",
            value=f"₹{summary['estimated_unmetered_loss']/1e5:,.1f} Lakh",
            help="Estimated utility revenue gap from anomalous under-recorded consumption",
        )

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 2. MONTHLY CONSUMPTION & BASELINE TREND
    # ---------------------------------------------------------
    st.markdown("### Monthly Electricity Consumption vs. Baseline Expectation")
    st.caption("Tracking actual billed units (kWh) alongside machine-learned appliance load expectations.")

    monthly = monthly_analysis(df)
    fig_monthly = go.Figure()

    # Actual Consumption Line with Spline curve & Soft Area Fill
    fig_monthly.add_trace(
        go.Scatter(
            x=monthly["Month"],
            y=monthly["AverageHours"],
            mode="lines+markers",
            name="Actual Billed (kWh)",
            line=dict(color=THEME_COLORS["blue"], width=3, shape="spline"),
            marker=dict(size=7, color=THEME_COLORS["navy"], symbol="circle"),
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.06)",
            hovertemplate="<b>Month %{x}</b><br>Actual Metered: %{y:.1f} kWh<extra></extra>",
        )
    )

    # Expected Baseline Line (if available) with Smooth Spline
    if "AverageExpectedHours" in monthly.columns:
        fig_monthly.add_trace(
            go.Scatter(
                x=monthly["Month"],
                y=monthly["AverageExpectedHours"],
                mode="lines",
                name="Appliance Expected Baseline (kWh)",
                line=dict(color=THEME_COLORS["teal"], width=2.5, dash="dash", shape="spline"),
                hovertemplate="<b>Month %{x}</b><br>Expected Baseline: %{y:.1f} kWh<extra></extra>",
            )
        )

    fig_monthly.update_xaxes(
        title_text="Billing Cycle Month",
        tickmode="linear",
        tick0=1,
        dtick=1,
    )
    fig_monthly.update_yaxes(title_text="Average Consumption (kWh)")
    style_plotly_figure(fig_monthly, height=360)
    st.plotly_chart(fig_monthly, use_container_width=True, config={"displaylogo": False})

    # ---------------------------------------------------------
    # 3. TWO-COLUMN COMPARATIVE ANALYSIS (Risk & Geography)
    # ---------------------------------------------------------
    left_col, right_col = st.columns(2)

    with left_col:
        st.markdown("### Anomaly Risk Distribution")
        risk_counts = (
            df["Risk Level"]
            .value_counts()
            .reindex(["LOW", "MODERATE", "HIGH"], fill_value=0)
            .reset_index()
        )
        risk_counts.columns = ["Risk Level", "Count"]

        fig_risk = px.pie(
            risk_counts,
            names="Risk Level",
            values="Count",
            color="Risk Level",
            color_discrete_map={
                "LOW": THEME_COLORS["teal"],
                "MODERATE": THEME_COLORS["amber"],
                "HIGH": THEME_COLORS["red"],
            },
            hole=0.60,
        )
        fig_risk.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(line=dict(color="#FFFFFF", width=2)),
            hovertemplate="<b>%{label} Risk</b><br>Meters: %{value:,} (%{percent})<extra></extra>",
        )
        style_plotly_figure(fig_risk, height=340)
        st.plotly_chart(fig_risk, use_container_width=True, config={"displaylogo": False})

    with right_col:
        st.markdown("### Top Cities by Average Electricity Bill")
        cities = city_analysis(df).head(8)

        fig_city = px.bar(
            cities,
            x="City",
            y="AverageBill",
            color="AverageRisk",
            color_continuous_scale=[
                [0.0, THEME_COLORS["teal"]],
                [0.5, THEME_COLORS["amber"]],
                [1.0, THEME_COLORS["red"]],
            ],
            labels={"AverageBill": "Avg Bill (₹)", "AverageRisk": "Risk Index"},
        )
        fig_city.update_layout(coloraxis_colorbar=dict(title="Risk Index", thickness=12))
        fig_city.update_traces(
            marker=dict(cornerradius=4),
            hovertemplate="<b>%{x}</b><br>Average Bill: ₹%{y:,.0f}<br>Risk Index: %{marker.color:.1f}/100<extra></extra>",
        )
        style_plotly_figure(fig_city, height=340)
        st.plotly_chart(fig_city, use_container_width=True, config={"displaylogo": False})
