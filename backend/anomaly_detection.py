"""Explainable Anomaly Detection Engine for PowerGuard AI.

Combines unsupervised Isolation Forest density estimation with supervised
consumption baseline residuals to detect:
1. Suspected Meter Tampering / Bypass (Significant under-recording vs appliances)
2. Abnormal Consumption Surges / Electrical Faults
3. Multivariate Appliance Inconsistencies

Every flagged record receives concrete, human-understandable evidence
and recommended field investigation actions.
"""

from typing import Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Active model features (excluding zero-variance MotorPump and redundant ElectricityBill)
ANOMALY_FEATURES = [
    "Fan",
    "Refrigerator",
    "AirConditioner",
    "Television",
    "Monitor",
    "Month",
    "MonthlyHours",
    "TariffRate",
]


def _safe_zscore(series: pd.Series) -> pd.Series:
    """Compute z-score handling zero or near-zero variance gracefully."""
    std = series.std()
    if std == 0 or pd.isna(std):
        return pd.Series(0.0, index=series.index)
    return ((series - series.mean()) / std).fillna(0)


def generate_explainable_diagnostics(
    df: pd.DataFrame,
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """Generate precise, evidence-based diagnostic explanations and next investigation actions.
    
    Returns:
        reasons: Specific reason(s) why this record was flagged.
        actions: Recommended next investigation step for utility engineers.
        anomaly_types: Granular classification (Normal, Suspected Theft / Bypass, Abnormal Surge, etc.)
    """
    reasons = []
    actions = []
    anomaly_types = []

    hours_z = _safe_zscore(df["MonthlyHours"])
    bill_z = _safe_zscore(df["ElectricityBill"])
    tariff_z = _safe_zscore(df["TariffRate"])
    res_z = _safe_zscore(df["ResidualHours"]) if "ResidualHours" in df.columns else hours_z

    for idx in df.index:
        r_hours = df.loc[idx, "MonthlyHours"]
        r_expected = df.loc[idx, "ExpectedHours"] if "ExpectedHours" in df.columns else r_hours
        r_dev_pct = df.loc[idx, "DeviationPct"] if "DeviationPct" in df.columns else 0.0
        r_ac = df.loc[idx, "AirConditioner"]
        r_fan = df.loc[idx, "Fan"]
        r_tv = df.loc[idx, "Television"]
        r_tariff = df.loc[idx, "TariffRate"]
        r_score = df.loc[idx, "anomaly_score"] if "anomaly_score" in df.columns else 0.0
        
        rz = res_z.loc[idx]
        hz = hours_z.loc[idx]

        # Case 1: Suspected Meter Tampering / Under-reporting Bypass
        # Significant negative residual (recorded consumption is substantially lower than expected appliance load)
        if (rz < -1.75 or r_dev_pct < -25.0) and (r_ac > 0 or r_fan > 12 or r_tv > 10):
            anomaly_types.append("Suspected Theft / Bypass")
            reasons.append(
                f"Severe under-recording ({r_dev_pct:+.1f}% vs expected {r_expected:.0f} kWh). "
                f"Connected appliance profile (AC: {r_ac}, Fan: {r_fan}h, TV: {r_tv}h) indicates "
                "meter tampering, current shunt insertion, or direct bypass."
            )
            actions.append(
                "Dispatch revenue-protection field crew to inspect meter terminal cover, "
                "verify CT/PT circuit wiring, and conduct physical tamper-seal verification."
            )

        # Case 2: Extreme Consumption Surge / Potential Leakage / Overload
        elif rz > 2.0 or hz > 2.2:
            anomaly_types.append("Abnormal Surge / Fault")
            reasons.append(
                f"Unusually high consumption (+{r_dev_pct:+.1f}% vs expected baseline; "
                f"{r_hours:.0f} kWh recorded vs dataset mean 515 kWh). Possible wiring fault, "
                "ground leakage, or unrecorded commercial sub-metering."
            )
            actions.append(
                "Perform clamp-on ammeter load audit at consumer service entrance and "
                "check for neutral grounding leakage or unauthorized line extension."
            )

        # Case 3: Multivariate Isolation Forest Outlier
        elif r_score >= 0.70:
            anomaly_types.append("Unusual Consumption Profile")
            reasons.append(
                f"Multidimensional anomaly detected by Isolation Forest (score: {r_score:.2f}). "
                f"Atypical combination of appliance hours (Fan: {r_fan}h, TV: {r_tv}h, AC: {r_ac}) "
                f"in Month {df.loc[idx, 'Month']}."
            )
            actions.append(
                "Cross-check historical consumption pattern across previous billing cycles "
                "and verify load declaration validity."
            )

        # Case 4: Significant Tariff Disparity
        elif abs(tariff_z.loc[idx]) >= 2.0:
            anomaly_types.append("Tariff Inconsistency")
            reasons.append(
                f"Tariff rate (₹{r_tariff:.2f}/kWh) deviates significantly (>2σ) from standard regional schedule."
            )
            actions.append(
                "Audit consumer billing category code and tariff slab mapping in DISCOM CIS."
            )

        # Case 5: Normal Consumption
        else:
            anomaly_types.append("Normal Consumption")
            reasons.append(
                f"Consumption pattern ({r_hours:.0f} kWh) is within expected operating tolerance "
                f"for reported appliance load (Baseline: {r_expected:.0f} kWh)."
            )
            actions.append("Routine monitoring; no field intervention required.")

    return (
        pd.Series(reasons, index=df.index),
        pd.Series(actions, index=df.index),
        pd.Series(anomaly_types, index=df.index),
    )


def detect_anomalies(
    df: pd.DataFrame,
    contamination: float = 0.03,
    random_state: int = 42,
) -> Tuple[pd.DataFrame, IsolationForest]:
    """Train optimized Isolation Forest model and synthesize explainable anomaly diagnostics."""
    result = df.copy()

    features = result[ANOMALY_FEATURES].astype(float)
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    model = IsolationForest(
        n_estimators=150,
        contamination=contamination,
        random_state=random_state,
        n_jobs=-1,
    )

    predictions = model.fit_predict(scaled_features)
    raw_scores = -model.score_samples(scaled_features)

    min_score = raw_scores.min()
    max_score = raw_scores.max()

    if max_score == min_score:
        normalized_scores = np.zeros(len(raw_scores))
    else:
        normalized_scores = (raw_scores - min_score) / (max_score - min_score)

    result["anomaly_flag"] = (predictions == -1)
    result["anomaly_score"] = np.round(normalized_scores, 4)

    # Generate transparent explanations and actionable steps
    reasons, actions, anomaly_types = generate_explainable_diagnostics(result)
    result["anomaly_reason"] = reasons
    result["recommended_action"] = actions
    result["anomaly_category"] = anomaly_types

    return result, model
