"""Supervised Consumption Baseline Modeling for PowerGuard AI.

Estimates expected monthly electricity consumption (kWh / operating hours)
based on appliance ownership, runtime hours, and seasonal month.
Provides honest evaluation metrics (MAE, RMSE, R²) using train/test splits.
"""

from typing import Tuple, Dict, Any
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

BASELINE_FEATURES = [
    "Fan",
    "Refrigerator",
    "AirConditioner",
    "Television",
    "Monitor",
    "Month",
]


class ConsumptionBaselineModel:
    """Trains a regularized baseline model to estimate expected consumption."""

    def __init__(self, alpha: float = 1.0, random_state: int = 42):
        self.model = Ridge(alpha=alpha, random_state=random_state)
        self.features = BASELINE_FEATURES
        self.metrics: Dict[str, Any] = {}
        self.coefficients: Dict[str, float] = {}
        self.intercept: float = 0.0
        self.is_trained: bool = False

    def train_and_evaluate(
        self, df: pd.DataFrame, test_size: float = 0.2
    ) -> Dict[str, Any]:
        """Fit model on training split and compute honest generalization metrics on holdout test set."""
        X = df[self.features].copy()
        y = df["MonthlyHours"].copy()

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )

        self.model.fit(X_train, y_train)

        # Train metrics
        train_preds = self.model.predict(X_train)
        train_mae = mean_absolute_error(y_train, train_preds)
        train_rmse = float(np.sqrt(mean_squared_error(y_train, train_preds)))
        train_r2 = r2_score(y_train, train_preds)

        # Test metrics (honest evaluation on unseen records)
        test_preds = self.model.predict(X_test)
        test_mae = mean_absolute_error(y_test, test_preds)
        test_rmse = float(np.sqrt(mean_squared_error(y_test, test_preds)))
        test_r2 = r2_score(y_test, test_preds)

        self.intercept = float(self.model.intercept_)
        self.coefficients = {
            col: float(coef) for col, coef in zip(self.features, self.model.coef_)
        }

        self.metrics = {
            "test_mae": round(test_mae, 2),
            "test_rmse": round(test_rmse, 2),
            "test_r2": round(test_r2, 4),
            "train_mae": round(train_mae, 2),
            "train_rmse": round(train_rmse, 2),
            "train_r2": round(train_r2, 4),
            "test_records": len(X_test),
            "train_records": len(X_train),
            "coefficients": self.coefficients,
            "intercept": round(self.intercept, 2),
        }

        # Re-fit on full data for maximum prediction stability across dataset
        self.model.fit(X, y)
        self.is_trained = True

        return self.metrics

    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        """Predict expected hours and compute residuals and deviations."""
        if not self.is_trained:
            self.train_and_evaluate(df)

        result = df.copy()
        X = result[self.features]
        predicted_hours = np.maximum(50.0, self.model.predict(X))  # Physical lower bound

        result["ExpectedHours"] = np.round(predicted_hours, 1)
        result["ExpectedBill"] = np.round(result["ExpectedHours"] * result["TariffRate"], 2)
        result["ResidualHours"] = np.round(result["MonthlyHours"] - result["ExpectedHours"], 1)
        
        # Percentage deviation relative to expected
        safe_expected = np.where(result["ExpectedHours"] > 0, result["ExpectedHours"], 1.0)
        result["DeviationPct"] = np.round(
            ((result["MonthlyHours"] - result["ExpectedHours"]) / safe_expected) * 100.0, 1
        )

        return result


def fit_consumption_baseline(
    df: pd.DataFrame,
) -> Tuple[pd.DataFrame, ConsumptionBaselineModel, Dict[str, Any]]:
    """Convenience helper to fit baseline model and attach expected consumption fields."""
    model = ConsumptionBaselineModel()
    metrics = model.train_and_evaluate(df)
    analyzed_df = model.predict(df)
    return analyzed_df, model, metrics
