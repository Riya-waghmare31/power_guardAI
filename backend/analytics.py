"""Consumption analytics and statistical aggregation for PowerGuard AI."""

import pandas as pd
import numpy as np


def overall_summary(df: pd.DataFrame) -> dict:
    """Return high-level summary KPIs for the executive dashboard."""
    total_records = len(df)
    avg_bill = float(df["ElectricityBill"].mean()) if total_records > 0 else 0.0
    avg_hours = float(df["MonthlyHours"].mean()) if total_records > 0 else 0.0
    avg_tariff = float(df["TariffRate"].mean()) if total_records > 0 else 0.0
    total_revenue = float(df["ElectricityBill"].sum()) if total_records > 0 else 0.0
    total_kwh = float(df["MonthlyHours"].sum()) if total_records > 0 else 0.0

    high_risk_count = int((df["Risk Level"] == "HIGH").sum()) if "Risk Level" in df.columns else 0
    moderate_risk_count = int((df["Risk Level"] == "MODERATE").sum()) if "Risk Level" in df.columns else 0
    avg_risk = float(df["Risk Score"].mean()) if "Risk Score" in df.columns else 0.0

    # Potential unmetered revenue gap from negative residuals
    if "ResidualHours" in df.columns and "TariffRate" in df.columns:
        neg_residuals = df[df["ResidualHours"] < 0]
        unmetered_loss_est = float((neg_residuals["ResidualHours"].abs() * neg_residuals["TariffRate"]).sum())
    else:
        unmetered_loss_est = 0.0

    return {
        "total_records": total_records,
        "average_bill": avg_bill,
        "average_hours": avg_hours,
        "average_tariff": avg_tariff,
        "total_revenue": total_revenue,
        "total_energy_kwh": total_kwh,
        "high_risk": high_risk_count,
        "moderate_risk": moderate_risk_count,
        "average_risk": avg_risk,
        "estimated_unmetered_loss": unmetered_loss_est,
    }


def monthly_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate consumption and financial metrics across billing months."""
    agg_dict = {
        "ElectricityBill": ["mean", "max", "min", "sum"],
        "MonthlyHours": ["mean", "sum"],
    }
    if "Risk Score" in df.columns:
        agg_dict["Risk Score"] = ["mean"]
    if "ExpectedHours" in df.columns:
        agg_dict["ExpectedHours"] = ["mean"]

    monthly = df.groupby("Month").agg(agg_dict)
    
    # Flatten column MultiIndex
    monthly.columns = ["_".join(col).strip() for col in monthly.columns.values]
    monthly = monthly.reset_index().sort_values("Month")

    monthly = monthly.rename(
        columns={
            "ElectricityBill_mean": "Average",
            "ElectricityBill_max": "Maximum",
            "ElectricityBill_min": "Minimum",
            "ElectricityBill_sum": "TotalBill",
            "MonthlyHours_mean": "AverageHours",
            "MonthlyHours_sum": "TotalHours",
            "Risk Score_mean": "AverageRisk",
            "ExpectedHours_mean": "AverageExpectedHours",
        }
    )
    monthly["Records"] = df.groupby("Month").size().values
    return monthly


def city_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate consumption and risk profiles by City."""
    agg_dict = {
        "ElectricityBill": ["count", "mean", "sum"],
        "MonthlyHours": ["mean", "sum"],
        "TariffRate": ["mean"],
    }
    if "Risk Score" in df.columns:
        agg_dict["Risk Score"] = ["mean"]
    if "DeviationPct" in df.columns:
        agg_dict["DeviationPct"] = ["mean"]

    city_df = df.groupby("City").agg(agg_dict)
    city_df.columns = ["_".join(c).strip() for c in city_df.columns.values]
    city_df = city_df.reset_index()

    city_df = city_df.rename(
        columns={
            "ElectricityBill_count": "Records",
            "ElectricityBill_mean": "AverageBill",
            "ElectricityBill_sum": "TotalBill",
            "MonthlyHours_mean": "AverageHours",
            "MonthlyHours_sum": "TotalHours",
            "TariffRate_mean": "AverageTariff",
            "Risk Score_mean": "AverageRisk",
            "DeviationPct_mean": "AverageDeviationPct",
        }
    ).sort_values("AverageBill", ascending=False)

    return city_df


def company_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate metrics by Power Distribution Company (DISCOM)."""
    agg_dict = {
        "ElectricityBill": ["count", "mean", "sum"],
        "MonthlyHours": ["mean", "sum"],
        "TariffRate": ["mean"],
    }
    if "Risk Score" in df.columns:
        agg_dict["Risk Score"] = ["mean"]

    comp_df = df.groupby("Company").agg(agg_dict)
    comp_df.columns = ["_".join(c).strip() for c in comp_df.columns.values]
    comp_df = comp_df.reset_index()

    comp_df = comp_df.rename(
        columns={
            "ElectricityBill_count": "Records",
            "ElectricityBill_mean": "AverageBill",
            "ElectricityBill_sum": "TotalBill",
            "MonthlyHours_mean": "AverageHours",
            "MonthlyHours_sum": "TotalHours",
            "TariffRate_mean": "AverageTariff",
            "Risk Score_mean": "AverageRisk",
        }
    ).sort_values("TotalBill", ascending=False)

    return comp_df


def appliance_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Evaluate appliance runtime hours and their correlation to consumption and billing."""
    appliances = [
        "Fan",
        "Refrigerator",
        "AirConditioner",
        "Television",
        "Monitor",
    ]

    records = []
    for app in appliances:
        if app in df.columns:
            avg_usage = float(df[app].mean())
            max_usage = float(df[app].max())
            bill_corr = float(df[app].corr(df["ElectricityBill"]))
            hours_corr = float(df[app].corr(df["MonthlyHours"]))
            records.append({
                "Appliance": app,
                "Average Runtime (Hours/Day)": round(avg_usage, 2),
                "Max Recorded (Hours/Day)": round(max_usage, 2),
                "Consumption Correlation (r)": round(hours_corr, 3),
                "Bill Correlation (r)": round(bill_corr, 3),
            })

    return pd.DataFrame(records)


def highest_risk_records(df: pd.DataFrame, limit: int = 100) -> pd.DataFrame:
    """Return top prioritized suspicious records for auditing."""
    sort_col = "Risk Score" if "Risk Score" in df.columns else "ElectricityBill"
    return df.sort_values(sort_col, ascending=False).head(limit)


def bill_statistics(df: pd.DataFrame) -> dict:
    return df["ElectricityBill"].describe().to_dict()


def hours_statistics(df: pd.DataFrame) -> dict:
    return df["MonthlyHours"].describe().to_dict()


def tariff_statistics(df: pd.DataFrame) -> dict:
    return df["TariffRate"].describe().to_dict()
