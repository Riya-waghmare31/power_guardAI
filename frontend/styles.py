"""Professional UI Styling and CSS tokens for PowerGuard AI.
Strictly adheres to the specified design palette:
- Deep Navy: #0F172A
- Primary Blue: #2563EB
- Teal: #0D9488 / #14B8A6
- Amber: #F59E0B
- Red: #E11D48
- Light Background: #F8FAFC
- Main Text: #1E293B
- Secondary Text: #64748B
"""

import streamlit as st

THEME_COLORS = {
    "navy": "#0F172A",
    "blue": "#2563EB",
    "teal": "#0D9488",
    "amber": "#F59E0B",
    "red": "#E11D48",
    "bg_light": "#F8FAFC",
    "text_main": "#1E293B",
    "text_secondary": "#64748B",
    "border": "#E2E8F0",
    "card_bg": "#FFFFFF",
}


def apply_theme_css():
    """Inject polished, accessible CSS rules matching the designated design system."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        /* App Background */
        .stApp {{
            background-color: {THEME_COLORS['bg_light']};
            color: {THEME_COLORS['text_main']};
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            -webkit-font-smoothing: antialiased;
        }}

        [data-testid="stAppViewContainer"] {{
            background-color: {THEME_COLORS['bg_light']};
        }}

        .block-container {{
            max-width: 1400px;
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
        }}

        /* Sidebar Styling */
        [data-testid="stSidebar"] {{
            background-color: #FFFFFF;
            border-right: 1px solid {THEME_COLORS['border']};
        }}

        .sidebar-brand {{
            padding: 0.5rem 0 1.25rem 0;
            border-bottom: 1px solid {THEME_COLORS['border']};
            margin-bottom: 1.25rem;
        }}

        .sidebar-brand-title {{
            font-size: 1.25rem;
            font-weight: 800;
            color: {THEME_COLORS['navy']};
            letter-spacing: -0.02em;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .sidebar-brand-subtitle {{
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: {THEME_COLORS['text_secondary']};
            margin-top: 5px;
            padding-left: 2px;
        }}

        /* Sidebar Navigation Container */
        [data-testid="stSidebar"] div[data-testid="stRadio"] > div[role="radiogroup"] {{
            gap: 4px;
            padding: 0;
        }}

        /* Completely remove circular radio buttons and any indicator dots */
        [data-testid="stSidebar"] div[data-testid="stRadio"] input[type="radio"] {{
            display: none !important;
        }}

        [data-testid="stSidebar"] div[data-testid="stRadio"] label > div:first-of-type {{
            display: none !important;
        }}

        /* Redesign Sidebar Navigation Items as Clean Enterprise Tabs */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label {{
            display: flex !important;
            align-items: center !important;
            width: 100% !important;
            padding: 9px 12px !important;
            border-radius: 8px !important;
            margin: 2px 0 !important;
            cursor: pointer !important;
            background-color: transparent !important;
            border-left: 3px solid transparent !important;
            box-sizing: border-box !important;
            transition: background-color 180ms ease, color 180ms ease, transform 180ms ease, border-left-color 180ms ease !important;
        }}

        /* Sidebar Navigation Typography */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label p {{
            font-size: 0.90rem !important;
            font-weight: 500 !important;
            color: {THEME_COLORS['text_main']} !important;
            margin: 0 !important;
            line-height: 1.4 !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
            transition: color 180ms ease !important;
        }}

        /* Consistent Line Icons via SVG before each navigation item */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label::before {{
            content: "";
            display: inline-block;
            width: 17px;
            height: 17px;
            margin-right: 10px;
            background-repeat: no-repeat;
            background-position: center;
            background-size: contain;
            flex-shrink: 0;
            opacity: 0.72;
            transition: filter 180ms ease, opacity 180ms ease;
        }}

        /* 1. Overview icon */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-of-type(1)::before {{
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='3' width='7' height='7' rx='1'/%3E%3Crect x='14' y='3' width='7' height='7' rx='1'/%3E%3Crect x='14' y='14' width='7' height='7' rx='1'/%3E%3Crect x='3' y='14' width='7' height='7' rx='1'/%3E%3C/svg%3E");
        }}

        /* 2. Consumption Analysis icon */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-of-type(2)::before {{
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='22 12 18 12 15 21 9 3 6 12 2 12'/%3E%3C/svg%3E");
        }}

        /* 3. AI Anomaly Detection icon */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-of-type(3)::before {{
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z'/%3E%3Cline x1='12' y1='8' x2='12' y2='12'/%3E%3Cline x1='12' y1='16' x2='12.01' y2='16'/%3E%3C/svg%3E");
        }}

        /* 4. Investigation Center icon */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-of-type(4)::before {{
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='11' cy='11' r='8'/%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'/%3E%3C/svg%3E");
        }}

        /* 5. Energy Balance & Loss Audit icon */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-of-type(5)::before {{
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M16 16l3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1zM2 16l3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1z'/%3E%3Cpath d='M7 21h10M12 3v18M3 7h18'/%3E%3C/svg%3E");
        }}

        /* 6. Reports icon */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-of-type(6)::before {{
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'/%3E%3Cpolyline points='14 2 14 8 20 8'/%3E%3Cline x1='16' y1='13' x2='8' y2='13'/%3E%3Cline x1='16' y1='17' x2='8' y2='17'/%3E%3C/svg%3E");
        }}

        /* 7. Settings icon */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-of-type(7)::before {{
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='3'/%3E%3Cpath d='M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z'/%3E%3C/svg%3E");
        }}

        /* Sidebar Navigation Hover Animation (4px rightward shift) */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:hover {{
            background-color: #F1F5F9 !important;
            transform: translateX(4px) !important;
        }}

        [data-testid="stSidebar"] div[data-testid="stRadio"] label:hover p {{
            color: {THEME_COLORS['blue']} !important;
        }}

        [data-testid="stSidebar"] div[data-testid="stRadio"] label:hover::before {{
            filter: invert(34%) sepia(85%) saturate(1915%) hue-rotate(209deg) brightness(97%) contrast(93%);
            opacity: 1;
        }}

        /* Active Navigation Item Highlight (Subtle Light-Blue Background + Blue Left Accent) */
        [data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) {{
            background-color: #EFF6FF !important;
            border-left: 3px solid {THEME_COLORS['blue']} !important;
        }}

        [data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) p {{
            color: #1D4ED8 !important;
            font-weight: 600 !important;
        }}

        [data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked)::before {{
            filter: invert(34%) sepia(85%) saturate(1915%) hue-rotate(209deg) brightness(97%) contrast(93%);
            opacity: 1;
        }}

        /* Live Status Badge / Pill in Header */
        .live-status-bar {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
            background: #FFFFFF;
            border: 1px solid rgba(226, 232, 240, 0.95);
            border-radius: 9999px;
            padding: 6px 14px;
            font-size: 0.78rem;
            font-weight: 600;
            color: #475569;
            letter-spacing: 0.04em;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            margin-bottom: 1.25rem;
        }}

        .live-dot {{
            width: 8px;
            height: 8px;
            background-color: #10B981;
            border-radius: 50%;
            box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
            animation: pulseDot 2s infinite;
        }}

        @keyframes pulseDot {{
            0% {{
                box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
            }}
            70% {{
                box-shadow: 0 0 0 6px rgba(16, 185, 129, 0);
            }}
            100% {{
                box-shadow: 0 0 0 0 rgba(16, 185, 129, 0);
            }}
        }}

        /* Sidebar File Uploader */
        [data-testid="stSidebar"] [data-testid="stFileUploader"] {{
            padding: 0;
            margin-top: 0.25rem;
        }}

        [data-testid="stSidebar"] [data-testid="stFileUploader"] > section {{
            padding: 12px 10px;
            border-radius: 8px;
            border: 1px dashed {THEME_COLORS['border']};
            background-color: #F8FAFC;
        }}

        /* Main Page Header */
        .page-header {{
            margin-bottom: 1.5rem;
        }}

        .page-header h1 {{
            font-size: 1.85rem;
            font-weight: 800;
            color: {THEME_COLORS['navy']};
            letter-spacing: -0.03em;
            margin-bottom: 0.35rem;
        }}

        .page-header p {{
            font-size: 0.95rem;
            color: {THEME_COLORS['text_secondary']};
            margin-bottom: 0;
            line-height: 1.5;
        }}

        /* Executive SaaS KPI Metric Cards with Colored Top Accent Strips */
        div[data-testid="stMetric"] {{
            position: relative;
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 20px 22px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03), 0 2px 6px rgba(15, 23, 42, 0.02);
            transition: transform 200ms cubic-bezier(0.16, 1, 0.3, 1), box-shadow 200ms cubic-bezier(0.16, 1, 0.3, 1), border-color 200ms ease;
            overflow: hidden;
        }}

        div[data-testid="stMetric"]::before {{
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3.5px;
            background: #2563EB;
        }}

        /* Individual Accent Colors for Top 4 KPI Metrics */
        [data-testid="stHorizontalBlock"] > div:nth-child(1) div[data-testid="stMetric"]::before {{
            background: linear-gradient(90deg, #2563EB, #3B82F6);
        }}

        [data-testid="stHorizontalBlock"] > div:nth-child(2) div[data-testid="stMetric"]::before {{
            background: linear-gradient(90deg, #0D9488, #14B8A6);
        }}

        [data-testid="stHorizontalBlock"] > div:nth-child(3) div[data-testid="stMetric"]::before {{
            background: linear-gradient(90deg, #E11D48, #F43F5E);
        }}

        [data-testid="stHorizontalBlock"] > div:nth-child(4) div[data-testid="stMetric"]::before {{
            background: linear-gradient(90deg, #F59E0B, #FBBF24);
        }}

        div[data-testid="stMetric"]:hover {{
            box-shadow: 0 10px 25px -4px rgba(15, 23, 42, 0.08), 0 4px 6px -2px rgba(15, 23, 42, 0.04);
            transform: translateY(-3px);
            border-color: #CBD5E1;
        }}

        div[data-testid="stMetricLabel"] {{
            color: #64748B;
            font-size: 0.80rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 4px;
        }}

        div[data-testid="stMetricValue"] {{
            color: #0F172A;
            font-size: 1.85rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            font-variant-numeric: tabular-nums;
        }}

        /* White Content Cards with Delicate Borders & Smooth Hover Lift */
        .pg-card {{
            background-color: #FFFFFF;
            border: 1px solid rgba(226, 232, 240, 0.9);
            border-radius: 12px;
            padding: 22px;
            margin-bottom: 1.25rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03), 0 2px 6px rgba(15, 23, 42, 0.02);
            transition: transform 200ms cubic-bezier(0.16, 1, 0.3, 1), box-shadow 200ms cubic-bezier(0.16, 1, 0.3, 1), border-color 200ms ease;
        }}

        .pg-card:hover {{
            box-shadow: 0 8px 20px -3px rgba(15, 23, 42, 0.07);
            transform: translateY(-2px);
            border-color: #CBD5E1;
        }}

        .pg-card-title {{
            font-size: 1.05rem;
            font-weight: 700;
            color: {THEME_COLORS['navy']};
            margin-bottom: 0.75rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}

        /* Pill-Style Badges */
        .badge {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: 9999px;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.03em;
        }}

        .badge-high {{
            background-color: #FFF1F2;
            color: #E11D48;
            border: 1px solid #FECDD3;
        }}

        .badge-mod {{
            background-color: #FFFBEB;
            color: #D97706;
            border: 1px solid #FDE68A;
        }}

        .badge-low {{
            background-color: #F0FDF4;
            color: #0D9488;
            border: 1px solid #99F6E4;
        }}

        .badge-blue {{
            background-color: #EFF6FF;
            color: #2563EB;
            border: 1px solid #BFDBFE;
        }}

        /* Buttons with Gradient Fill & Smooth Focus Effects */
        .stButton > button {{
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
            color: #FFFFFF;
            font-weight: 600;
            border-radius: 8px;
            border: 1px solid #1D4ED8;
            padding: 0.50rem 1.15rem;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
            transition: all 180ms cubic-bezier(0.16, 1, 0.3, 1);
        }}

        .stButton > button:hover {{
            background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%);
            border-color: #1E40AF;
            color: #FFFFFF;
            transform: translateY(-1.5px);
            box-shadow: 0 6px 16px rgba(37, 99, 235, 0.28);
        }}

        .stButton > button:focus-visible {{
            outline: 2px solid {THEME_COLORS['blue']};
            outline-offset: 2px;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.25);
        }}

        /* Tables & DataFrames with Soft Rounded Border */
        .stDataFrame {{
            border: 1px solid rgba(226, 232, 240, 0.9);
            border-radius: 10px;
            background-color: #FFFFFF;
            overflow: hidden;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.02);
        }}

        /* Section Headings */
        h2, h3, h4 {{
            color: {THEME_COLORS['navy']};
            font-weight: 700;
            letter-spacing: -0.025em;
        }}

        /* Clean dividers */
        hr {{
            border: 0;
            height: 1px;
            background-color: #E2E8F0;
            margin: 1.5rem 0;
        }}

        /* Accessibility: Respect Reduced Motion Preferences */
        @media (prefers-reduced-motion: reduce) {{
            [data-testid="stSidebar"] div[data-testid="stRadio"] label,
            div[data-testid="stMetric"],
            .pg-card,
            .stButton > button,
            .live-dot {{
                transition: none !important;
                transform: none !important;
                animation: none !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_figure(fig, height=380, title=None):
    """Apply consistent, accessible Plotly styling matching the light theme palette."""
    layout_update = dict(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=15, r=15, t=48 if title else 25, b=25),
        font=dict(
            family="Inter, -apple-system, BlinkMacSystemFont, sans-serif",
            color=THEME_COLORS["text_main"],
            size=12,
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0.95)",
            bordercolor="rgba(226, 232, 240, 0.8)",
            borderwidth=1,
            font=dict(size=11),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_color="#FFFFFF",
            font_family="Inter, -apple-system, sans-serif",
            font_size=12,
            bordercolor="rgba(255,255,255,0.15)",
        ),
    )

    if title:
        layout_update["title"] = dict(
            text=f"<b>{title}</b>",
            font=dict(size=14, color=THEME_COLORS["navy"], family="Inter"),
            x=0.01,
            xanchor="left",
        )

    fig.update_layout(**layout_update)
    fig.update_xaxes(
        showgrid=False,
        linecolor="#E2E8F0",
        tickfont=dict(color=THEME_COLORS["text_secondary"], size=11),
    )
    fig.update_yaxes(
        gridcolor="#F8FAFC",
        zeroline=False,
        tickfont=dict(color=THEME_COLORS["text_secondary"], size=11),
    )
    return fig
