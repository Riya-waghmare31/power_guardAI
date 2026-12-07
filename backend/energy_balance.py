"""Energy Balance and Distribution Loss Auditing for PowerGuard AI.

Implements feeder-to-consumer energy accounting:
E_supplied = E_metered + E_technical_loss + E_commercial_loss (theft / bypass)

Explicitly distinguishes measured consumer billings from simulated or user-specified
feeder / substation input readings to ensure intellectual integrity.
"""

from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


def compute_energy_balance(
    df: pd.DataFrame,
    city: Optional[str] = None,
    company: Optional[str] = None,
    month: Optional[int] = None,
    feeder_input_mwh: Optional[float] = None,
    assumed_loss_pct: float = 16.5,
    technical_loss_pct: float = 6.0,
) -> Dict[str, Any]:
    """Calculate substation/feeder energy balance against aggregated consumer metered readings.
    
    Parameters:
        df: Consumer dataset
        city: Optional filter by City
        company: Optional filter by Distribution Company
        month: Optional filter by Month
        feeder_input_mwh: Measured/simulated energy supplied at substation (MWh). If None, calculated from assumed_loss_pct.
        assumed_loss_pct: Benchmark Aggregate Technical & Commercial (AT&C) loss % (national benchmark ~15-20%)
        technical_loss_pct: Inherent physical impedance & transformer loss % (typically 5-7%)
    """
    filtered = df.copy()
    if city:
        filtered = filtered[filtered["City"] == city]
    if company:
        filtered = filtered[filtered["Company"] == company]
    if month:
        filtered = filtered[filtered["Month"] == month]

    consumer_count = len(filtered)
    if consumer_count == 0:
        return {
            "error": "No consumer records found for the selected filter combination.",
            "consumer_count": 0,
        }

    # Total metered energy from genuine dataset measurements (converted kWh to MWh)
    metered_kwh = float(filtered["MonthlyHours"].sum())
    metered_mwh = metered_kwh / 1000.0
    avg_tariff = float(filtered["TariffRate"].mean())

    is_simulated_feeder = False
    if feeder_input_mwh is None or feeder_input_mwh <= 0:
        # Simulate baseline feeder supply based on standard DISCOM transmission benchmark
        feeder_input_mwh = metered_mwh / (1.0 - (assumed_loss_pct / 100.0))
        is_simulated_feeder = True

    total_loss_mwh = max(0.0, feeder_input_mwh - metered_mwh)
    total_loss_pct = (total_loss_mwh / feeder_input_mwh) * 100.0 if feeder_input_mwh > 0 else 0.0

    # Segregate technical (physical resistance) vs non-technical (theft/bypass/tampering) losses
    technical_loss_mwh = feeder_input_mwh * (technical_loss_pct / 100.0)
    commercial_loss_mwh = max(0.0, total_loss_mwh - technical_loss_mwh)
    commercial_loss_pct = (commercial_loss_mwh / feeder_input_mwh) * 100.0 if feeder_input_mwh > 0 else 0.0

    # Financial revenue loss calculation in INR
    commercial_loss_kwh = commercial_loss_mwh * 1000.0
    revenue_loss_inr = commercial_loss_kwh * avg_tariff

    return {
        "consumer_count": consumer_count,
        "metered_mwh": round(metered_mwh, 2),
        "feeder_input_mwh": round(feeder_input_mwh, 2),
        "total_loss_mwh": round(total_loss_mwh, 2),
        "total_loss_pct": round(total_loss_pct, 2),
        "technical_loss_mwh": round(technical_loss_mwh, 2),
        "technical_loss_pct": round(technical_loss_pct, 2),
        "commercial_loss_mwh": round(commercial_loss_mwh, 2),
        "commercial_loss_pct": round(commercial_loss_pct, 2),
        "average_tariff": round(avg_tariff, 2),
        "estimated_revenue_leakage_inr": round(revenue_loss_inr, 2),
        "is_simulated_feeder": is_simulated_feeder,
        "disclaimer": (
            "Auditing Disclosure: Consumer metered consumption is aggregated directly from actual dataset measurements. "
            "Because the source dataset lacks measured feeder/transformer telemetry, feeder input is simulated using "
            "utility benchmarks or configured by the operator."
        ),
    }
