"""Energy Balance and Distribution Loss Auditing Page for PowerGuard AI.
Audits substation-to-consumer distribution losses, segregating technical line losses
from commercial theft losses with explicit transparency regarding measured vs simulated telemetry.
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from backend.energy_balance import compute_energy_balance
from frontend.styles import THEME_COLORS, style_plotly_figure


def render_energy_balance_page(df):
    """Render substation energy balance and revenue leakage audit dashboard."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Substation Energy Balance & Loss Auditing</h1>
            <p>Feeder-level energy accounting to separate physical technical losses from non-technical commercial theft</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # 1. SCOPE FILTERS & INPUT CONTROLS (Max 3 Columns)
    # ---------------------------------------------------------
    st.markdown("### 🔌 Select Substation / Feeder Audit Scope")

    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        all_cities = ["ALL CITIES"] + sorted(df["City"].unique())
        selected_city = st.selectbox("Distribution Zone / City:", all_cities, key="eb_city_sel")
        city_arg = None if selected_city == "ALL CITIES" else selected_city

    with sc2:
        all_companies = ["ALL DISCOMs"] + sorted(df["Company"].unique())
        selected_company = st.selectbox("Power Utility (DISCOM):", all_companies, key="eb_comp_sel")
        comp_arg = None if selected_company == "ALL DISCOMs" else selected_company

    with sc3:
        all_months = ["ALL MONTHS"] + [f"Month {m}" for m in sorted(df["Month"].unique())]
        selected_month_str = st.selectbox("Billing Period:", all_months, key="eb_month_sel")
        month_arg = None if selected_month_str == "ALL MONTHS" else int(selected_month_str.split()[1])

    # Feeder telemetry controls
    st.markdown("**Feeder Supply Configuration**")
    f_left, f_right = st.columns(2)
    with f_left:
        sim_benchmark = st.slider(
            "Benchmark AT&C Loss Ratio (%):",
            min_value=5.0,
            max_value=35.0,
            value=16.5,
            step=0.5,
            help="National Aggregate Technical & Commercial (AT&C) loss benchmark range (typically 12-22%).",
            key="eb_loss_slider",
        )
    with f_right:
        tech_loss_pct = st.slider(
            "Inherent Technical Line Loss (%):",
            min_value=3.0,
            max_value=10.0,
            value=6.0,
            step=0.5,
            help="Physical I²R conductor impedance and transformer core losses.",
            key="eb_tech_slider",
        )

    # Compute energy balance
    eb = compute_energy_balance(
        df=df,
        city=city_arg,
        company=comp_arg,
        month=month_arg,
        assumed_loss_pct=sim_benchmark,
        technical_loss_pct=tech_loss_pct,
    )

    if "error" in eb:
        st.warning(eb["error"])
        return

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 2. KEY AUDIT PERFORMANCE METRICS (Clean 4-Card Row)
    # ---------------------------------------------------------
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Feeder Energy Supplied", f"{eb['feeder_input_mwh']:,.1f} MWh")
    m2.metric(
        "Metered Consumer Energy",
        f"{eb['metered_mwh']:,.1f} MWh",
        delta=f"{eb['consumer_count']:,} meters",
        delta_color="off",
    )
    m3.metric(
        "Commercial / Theft Loss",
        f"{eb['commercial_loss_mwh']:,.1f} MWh",
        delta=f"{eb['commercial_loss_pct']:.1f}% loss",
        delta_color="inverse",
    )
    m4.metric(
        "Est. Revenue Leakage",
        f"₹{eb['estimated_revenue_leakage_inr']/1e5:,.2f} Lakh",
        help="Financial value of unmetered/stolen energy at regional tariff rates",
    )

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 3. ENERGY ACCOUNTING BREAKDOWN (2 Columns)
    # ---------------------------------------------------------
    c_left, c_right = st.columns(2)

    with c_left:
        st.markdown("### Feeder Energy Accounting Flow")
        bar_df = {
            "Component": [
                "Billed Consumption",
                "Technical Line Loss",
                "Commercial Theft / Bypass",
            ],
            "Energy (MWh)": [
                eb["metered_mwh"],
                eb["technical_loss_mwh"],
                eb["commercial_loss_mwh"],
            ],
        }
        fig_bar = px.bar(
            bar_df,
            x="Component",
            y="Energy (MWh)",
            color="Component",
            color_discrete_map={
                "Billed Consumption": THEME_COLORS["teal"],
                "Technical Line Loss": THEME_COLORS["amber"],
                "Commercial Theft / Bypass": THEME_COLORS["red"],
            },
            title="Energy Allocation Breakdown",
        )
        fig_bar.update_traces(
            marker=dict(cornerradius=4),
            hovertemplate="<b>%{x}</b><br>%{y:,.1f} MWh<extra></extra>"
        )
        style_plotly_figure(fig_bar, height=350)
        st.plotly_chart(fig_bar, use_container_width=True, config={"displaylogo": False})

    with c_right:
        st.markdown("### Loss Composition Segregation")
        pie_data = {
            "Loss Category": ["Technical Line Impedance", "Commercial / Unmetered Theft"],
            "MWh": [eb["technical_loss_mwh"], eb["commercial_loss_mwh"]],
        }
        fig_pie = px.pie(
            pie_data,
            names="Loss Category",
            values="MWh",
            color="Loss Category",
            color_discrete_map={
                "Technical Line Impedance": THEME_COLORS["amber"],
                "Commercial / Unmetered Theft": THEME_COLORS["red"],
            },
            hole=0.5,
            title="Loss Distribution (Technical vs Commercial)",
        )
        fig_pie.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(line=dict(color="#FFFFFF", width=2)),
        )
        style_plotly_figure(fig_pie, height=350)
        st.plotly_chart(fig_pie, use_container_width=True, config={"displaylogo": False})


