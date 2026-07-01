import numpy as np
import pandas as pd
from typing import List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline

class BudgetBuddy:
    """Simple budget assistant: category classifier + basic forecasting."""

    def __init__(self):
        self.cat_pipe = None
        self.forecast_model = None
        self._history_len = 0

    def train_categorizer(self, descriptions: List[str], categories: List[str]):
        if len(descriptions) != len(categories):
            raise ValueError("descriptions and categories must be same length")
        self.cat_pipe = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), analyzer='char_wb'), LogisticRegression(max_iter=200))
        self.cat_pipe.fit(descriptions, categories)
        print("🎉 AI Categorizer trained successfully!")

    def predict_category(self, description: str) -> str:
        if self.cat_pipe is None:
            raise RuntimeError("Categorizer not trained")
        return self.cat_pipe.predict([description])[0]

    def train_forecast(self, df: pd.DataFrame, value_col: str = 'amount'):
        df = df.sort_values('date').reset_index(drop=True)
        self._history_len = len(df)
        
        X = np.arange(self._history_len).reshape(-1, 1)
        y = df[value_col].values
        self.forecast_model = LinearRegression()
        self.forecast_model.fit(X, y)
        print(f"📈 Forecasting model trained on {self._history_len} data points.")

    def forecast_next(self, periods: int = 1) -> List[float]:
        if self.forecast_model is None:
            raise RuntimeError("Forecast model not trained")
        start = self._history_len
        future_indices = np.arange(start, start + periods).reshape(-1, 1)
        preds = self.forecast_model.predict(future_indices)
        return [round(float(p), 2) for p in preds]

    def recommend_budget(self, monthly_history: List[float], safety_margin: float = 0.1) -> float:
        if not monthly_history:
            return 0.0
        recent_avg = float(np.mean(monthly_history[-6:]))
        return round(recent_avg * (1 + safety_margin), 2)