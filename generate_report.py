import pandas as pd
from data_connector import get_historical_data
from indicators import add_all_indicators
from strategies import trend_following_strategy, mean_reversion_strategy, custom_strategy
from backtester import Backtester
from metrics import calculate_metrics

TICKER = "AAPL"  # change if you want a different ticker for your final submission

data = get_historical_data(TICKER)
data = add_all_indicators(data)

strategies = {
    "Trend Following": trend_following_strategy,
    "Mean Reversion": mean_reversion_strategy,
    "Custom": custom_strategy,
}

rows = []

# Buy & Hold row first
first_strat_data = trend_following_strategy(data)
bt = Backtester(first_strat_data)
results = bt.run()
buy_hold_return = (results["buy_hold_value"].iloc[-1] / 100_000) - 1
rows.append({"Strategy": "Buy & Hold", "Total Return": f"{buy_hold_return:.2%}", "Sharpe": "-", "Sortino": "-", "Max Drawdown": "-"})

for name, strategy_func in strategies.items():
    strat_data = strategy_func(data)
    bt = Backtester(strat_data)
    results = bt.run()
    m = calculate_metrics(results)
    rows.append({
        "Strategy": name,
        "Total Return": f"{m['Total Return']:.2%}",
        "Sharpe": f"{m['Sharpe Ratio']:.2f}",
        "Sortino": f"{m['Sortino Ratio']:.2f}",
        "Max Drawdown": f"{m['Max Drawdown']:.2%}",
    })

table = pd.DataFrame(rows)
print(f"\nResults for {TICKER}:\n")
print(table.to_string(index=False))

table.to_csv("performance_comparison.csv", index=False)
print("\nSaved to performance_comparison.csv")