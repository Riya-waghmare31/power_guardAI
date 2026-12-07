"""Multi-Factor Risk Scoring Engine for PowerGuard AI.

Calculates an explainable risk score (0 to 100) combining:
1. Baseline Consumption Deviation (under-consumption & severe surges)
2. Isolation Forest Density Anomaly Score
3. Appliance-to-Consumption Disparity
4. Financial Revenue Exposure

Categorizes records into actionable risk tiers and investigation priorities.
"""

import numpy as np
import pandas as pd


def _normalized_deviation(series: pd.Series) -> pd.Series:
    """Normalize deviations into [0, 1] scale capped at 3 standard deviations."""
    std = series.std()
    if std == 0 or pd.isna(std):
        return pd.Series(0.0, index=series.index)
    z = ((series - series.mean()) / std).abs()
    return (z.clip(0, 3.5) / 3.5).fillna(0)


def calculate_risk_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate transparent multi-factor risk score and tiers."""
    result = df.copy()

    # Factor 1: Consumption Deviation from Baseline (Weight: 40%)
    if "ResidualHours" in result.columns and "ExpectedHours" in result.columns:
        # Severe negative deviation (actual << expected) is the primary theft indicator
        dev_pct = result["DeviationPct"]
        neg_dev_penalty = np.where(dev_pct < 0, np.abs(dev_pct) / 60.0, dev_pct / 100.0)
        deviation_score = pd.Series(neg_dev_penalty, index=result.index).clip(0.0, 1.0)
    else:
        deviation_score = _normalized_deviation(result["MonthlyHours"])

    # Factor 2: Isolation Forest Anomaly Score (Weight: 35%)
    if "anomaly_score" in result.columns:
        if_score = result["anomaly_score"].clip(0.0, 1.0)
    else:
        if_score = pd.Series(0.0, index=result.index)

    # Factor 3: Appliance Load Disparity (Weight: 15%)
    # Checks if consumer has heavy appliances (AC, high Fan) but very low total billed hours
    appliance_load = (
        result["AirConditioner"] * 2.5
        + (result["Fan"] / 24.0)
        + (result["Television"] / 24.0)
        + (result["Refrigerator"] / 24.0)
    )
    load_ratio = appliance_load / (result["MonthlyHours"] / 100.0).replace(0, 1)
    appliance_disparity_score = _normalized_deviation(load_ratio)

    # Factor 4: Financial Revenue Exposure (Weight: 10%)
    # Higher absolute bill or larger unbilled gap presents higher utility financial exposure
    bill_exposure_score = _normalized_deviation(result["ElectricityBill"])

    # Combined 0 to 100 composite risk score
    raw_risk = (
        deviation_score * 40.0
        + if_score * 35.0
        + appliance_disparity_score * 15.0
        + bill_exposure_score * 10.0
    )

    result["Risk Score"] = np.round(raw_risk.clip(0.0, 100.0), 2)

    # Categorize into Risk Tiers
    result["Risk Level"] = pd.cut(
        result["Risk Score"],
        bins=[-np.inf, 39.999, 69.999, np.inf],
        labels=["LOW", "MODERATE", "HIGH"],
    ).astype(str)

    # Operational Investigation Priority
    result["Priority"] = np.select(
        [
            result["Risk Score"] >= 75.0,
            result["Risk Score"] >= 60.0,
            result["Risk Score"] >= 40.0,
        ],
        ["P1 - URGENT", "P2 - HIGH", "P3 - MEDIUM"],
        default="P4 - ROUTINE",
    )

    # Status column for dashboard tables
    result["Audit Status"] = np.select(
        [
            result["Risk Level"] == "HIGH",
            result["Risk Level"] == "MODERATE",
        ],
        ["FLAGGED FOR FIELD AUDIT", "ADMINISTRATIVE REVIEW"],
        default="NORMAL CONSUMPTION",
    )

    return result
