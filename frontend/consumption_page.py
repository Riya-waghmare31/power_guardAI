"""Consumption Analytics Page for PowerGuard AI.
Performs in-depth electricity consumption pattern analysis across appliances,
regional utilities, and seasonal cycles using understandable physical units.
"""

import plotly.express as px
import streamlit as st

from backend.analytics import (
    appliance_analysis,
    city_analysis,
    company_analysis,
    monthly_analysis,
)
from frontend.styles import THEME_COLORS, style_plotly_figure


def render_consumption_page(df):
    """Render comprehensive electricity consumption analytics."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Electricity Consumption Analysis</h1>
            <p>Empirical breakdown of household appliance drivers, seasonal demand, and regional billing patterns</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # 1. APPLIANCE LOAD BREAKDOWN & CORRELATION
    # ---------------------------------------------------------
    st.markdown("### Appliance Runtime and Consumption Impact")
    st.caption("How individual home appliances drive monthly energy usage (kWh) and bill amounts.")

    app_df = appliance_analysis(df)
    left_app, right_app = st.columns(2)

    with left_app:
        fig_app_bar = px.bar(
            app_df,
            x="Appliance",
            y="Average Runtime (Hours/Day)",
            color="Consumption Correlation (r)",
            color_continuous_scale=[
                [0.0, THEME_COLORS["teal"]],
                [0.5, THEME_COLORS["blue"]],
                [1.0, THEME_COLORS["navy"]],
            ],
            labels={"Average Runtime (Hours/Day)": "Mean Daily Hours"},
            title="Average Daily Operating Hours per Appliance",
        )
        fig_app_bar.update_traces(
            marker=dict(cornerradius=4),
            hovertemplate="<b>%{x}</b><br>Daily Runtime: %{y:.1f} hours<br>Correlation to Bill: %{marker.color:.2f}<extra></extra>"
        )
        style_plotly_figure(fig_app_bar, height=350)
        st.plotly_chart(fig_app_bar, use_container_width=True, config={"displaylogo": False})

    with right_app:
        fig_corr = px.bar(
            app_df,
            x="Appliance",
            y="Consumption Correlation (r)",
            color="Appliance",
            color_discrete_sequence=[
                THEME_COLORS["blue"],
                THEME_COLORS["teal"],
                THEME_COLORS["navy"],
                THEME_COLORS["amber"],
                "#6366F1",
            ],
            title="Correlation with Total Monthly kWh",
        )
        fig_corr.update_yaxes(range=[0, 0.8], title_text="Pearson Correlation Coefficient (r)")
        fig_corr.update_traces(
            marker=dict(cornerradius=4),
            hovertemplate="<b>%{x}</b><br>Correlation (r): %{y:.3f}<extra></extra>"
        )
        style_plotly_figure(fig_corr, height=350)
        st.plotly_chart(fig_corr, use_container_width=True, config={"displaylogo": False})

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 2. REGIONAL & DISCOM COMPARATIVE ANALYSIS
    # ---------------------------------------------------------
    st.markdown("### Regional Benchmarks: Cities & Power Distribution Companies")

    col_view = st.radio(
        "Group Analysis By:",
        ["City Analysis", "Power Distribution Company (DISCOM)"],
        horizontal=True,
        key="cons_group_toggle",
    )

    if col_view == "City Analysis":
        data = city_analysis(df)
        left_geo, right_geo = st.columns(2)

        with left_geo:
            fig_city_bill = px.bar(
                data,
                x="City",
                y="AverageBill",
                color="AverageBill",
                color_continuous_scale="Blues",
                title="Average Monthly Electricity Bill (₹) by City",
                labels={"AverageBill": "Average Bill (₹)"},
            )
            fig_city_bill.update_layout(xaxis_tickangle=-40)
            fig_city_bill.update_traces(
                hovertemplate="<b>%{x}</b><br>Avg Bill: ₹%{y:,.0f}<extra></extra>"
            )
            style_plotly_figure(fig_city_bill, height=380)
            st.plotly_chart(fig_city_bill, use_container_width=True, config={"displaylogo": False})

        with right_geo:
            fig_city_hours = px.bar(
                data,
                x="City",
                y="AverageHours",
                color="AverageTariff",
                color_continuous_scale=[[0, THEME_COLORS["teal"]], [1, THEME_COLORS["amber"]]],
                title="Average Consumption (kWh) and Tariff Rate",
                labels={"AverageHours": "Avg Usage (kWh)", "AverageTariff": "Tariff (₹/kWh)"},
            )
            fig_city_hours.update_layout(xaxis_tickangle=-40)
            fig_city_hours.update_traces(
                hovertemplate="<b>%{x}</b><br>Avg Usage: %{y:.1f} kWh<br>Avg Tariff: ₹%{marker.color:.2f}/unit<extra></extra>"
            )
            style_plotly_figure(fig_city_hours, height=380)
            st.plotly_chart(fig_city_hours, use_container_width=True, config={"displaylogo": False})

    else:
        comp_data = company_analysis(df).head(15)
        fig_comp = px.bar(
            comp_data,
            x="Company",
            y="TotalBill",
            color="AverageBill",
            color_continuous_scale="Viridis",
            title="Top 15 Utilities by Total Billed Revenue (₹)",
            labels={"TotalBill": "Total Billed Revenue (₹)", "AverageBill": "Avg Bill/Consumer (₹)"},
        )
        fig_comp.update_layout(xaxis_tickangle=-45)
        style_plotly_figure(fig_comp, height=420)
        st.plotly_chart(fig_comp, use_container_width=True, config={"displaylogo": False})

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 3. SEASONALITY & DISTRIBUTION SPREAD
    # ---------------------------------------------------------
    st.markdown("### Monthly Seasonal Variation & Tariff Schedule")
    monthly_df = monthly_analysis(df)

    left_seas, right_seas = st.columns(2)

    with left_seas:
        fig_box = px.line(
            monthly_df,
            x="Month",
            y=["Average", "Maximum", "Minimum"],
            markers=True,
            line_shape="spline",
            title="Monthly Bill Range (Min, Mean, Max) in ₹",
            color_discrete_map={
                "Average": THEME_COLORS["blue"],
                "Maximum": THEME_COLORS["red"],
                "Minimum": THEME_COLORS["teal"],
            },
        )
        fig_box.update_xaxes(tickmode="linear", tick0=1, dtick=1)
        style_plotly_figure(fig_box, height=360)
        st.plotly_chart(fig_box, use_container_width=True, config={"displaylogo": False})

    with right_seas:
        fig_hist = px.histogram(
            df,
            x="ElectricityBill",
            nbins=35,
            color="Risk Level",
            color_discrete_map={
                "LOW": THEME_COLORS["teal"],
                "MODERATE": THEME_COLORS["amber"],
                "HIGH": THEME_COLORS["red"],
            },
            title="Electricity Bill Distribution Across Population",
            labels={"ElectricityBill": "Billed Amount (₹)"},
        )
        style_plotly_figure(fig_hist, height=360)
        st.plotly_chart(fig_hist, use_container_width=True, config={"displaylogo": False})
