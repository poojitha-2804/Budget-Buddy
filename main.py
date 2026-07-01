import numpy as np
import pandas as pd
from budget_buddy import BudgetBuddy

def run_simulation():
    buddy = BudgetBuddy()

    # 1. Test Text Categorization
    sample_descriptions = [
        'Starbucks Coffee', 'Walmart grocery shop', 'Netflix Premium Plan',
        'Uber Trip To Work', 'Electricity Grid Bill', 'McDonalds Burger Combo',
        'Target groceries', 'Spotify Music Subscription', 'Shell Gas Station'
    ]
    sample_categories = [
        'Food/Coffee', 'Groceries', 'Subscriptions',
        'Transport', 'Utilities', 'Food/Coffee',
        'Groceries', 'Subscriptions', 'Transport'
    ]
    
    # Matching method name: train_categorizer
    buddy.train_categorizer(sample_descriptions, sample_categories)
    
    test_item = "Dunkin Donuts Latte"
    predicted = buddy.predict_category(test_item)
    print(f"🔍 Description: '{test_item}' -> Classified as: **{predicted}**\n")

    # 2. Test Spending Forecasting
    np.random.seed(42)
    dates = pd.date_range(start='2025-01-01', end='2025-12-31', freq='ME') # Monthly data points
    amounts = np.random.uniform(1500, 2500, size=len(dates))
    transaction_df = pd.DataFrame({'date': dates, 'amount': amounts})
    
    # Matching method name: train_forecast
    buddy.train_forecast(transaction_df, value_col='amount')
    
    # Matching method name: forecast_next
    next_month_pred = buddy.forecast_next(periods=1)
    print(f"🔮 Predicted spending for next month: ${next_month_pred[0]}")
    
    # 3. Test Smart Budget Recommendation
    # Matching method name: recommend_budget
    recommended_budget = buddy.recommend_budget(list(amounts), safety_margin=0.15)
    print(f"💡 Recommended Budget safely tailored for next month: ${recommended_budget}")

if __name__ == '__main__':
    run_simulation()