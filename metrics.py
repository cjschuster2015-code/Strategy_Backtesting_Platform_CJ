import pandas as pd
import numpy as np


def calculate_metrics(results: pd.DataFrame, initial_capital: float = 100_000, risk_free_rate: float = 0.0) -> dict:
    """
    Calculates performance metrics from a backtest results DataFrame
    (the output of Backtester.run()).
    """
    returns = results["strategy_return"].dropna()
    final_value = results["portfolio_value"].iloc[-1]

    # Total Return: overall % gain/loss
    total_return = (final_value / initial_capital) - 1

    # CAGR: Compound Annual Growth Rate — "if this grew steadily every year, what rate would that be?"
    num_days = len(results)
    num_years = num_days / 252  # ~252 trading days per year
    cagr = (final_value / initial_capital) ** (1 / num_years) - 1 if num_years > 0 else np.nan

    # Volatility: how much daily returns bounce around, annualized
    volatility = returns.std() * np.sqrt(252)

    # Sharpe Ratio: return per unit of total risk (volatility)
    mean_daily_excess_return = returns.mean() - (risk_free_rate / 252)
    sharpe_ratio = (mean_daily_excess_return / returns.std()) * np.sqrt(252) if returns.std() > 0 else np.nan

    # Sortino Ratio: like Sharpe, but only penalizes DOWNSIDE volatility (not all volatility)
    downside_returns = returns[returns < 0]
    downside_std = downside_returns.std()
    sortino_ratio = (mean_daily_excess_return / downside_std) * np.sqrt(252) if downside_std > 0 else np.nan

    # Maximum Drawdown: the worst peak-to-trough decline in portfolio value
    cumulative = results["portfolio_value"]
    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()

    # Win Rate: % of days with a positive strategy return, out of days actually in a position
    active_returns = returns[returns != 0]
    win_rate = (active_returns > 0).sum() / len(active_returns) if len(active_returns) > 0 else np.nan

    return {
        "Total Return": total_return,
        "CAGR": cagr,
        "Volatility": volatility,
        "Sharpe Ratio": sharpe_ratio,
        "Sortino Ratio": sortino_ratio,
        "Max Drawdown": max_drawdown,
        "Win Rate": win_rate,
    }


def format_metrics(metrics: dict) -> str:
    """Pretty-prints a metrics dict as percentages/ratios for display."""
    lines = []
    for key, value in metrics.items():
        if key in ("Sharpe Ratio", "Sortino Ratio"):
            lines.append(f"{key}: {value:.2f}")
        else:
            lines.append(f"{key}: {value:.2%}")
    return "\n".join(lines)


if __name__ == "__main__":
    from data_connector import get_historical_data
    from indicators import add_all_indicators
    from strategies import trend_following_strategy, mean_reversion_strategy, custom_strategy
    from backtester import Backtester

    ticker = input("Enter a ticker to test metrics on (e.g. AAPL): ").strip().upper()
    data = get_historical_data(ticker)
    data = add_all_indicators(data)

    strategies = {
        "Trend Following": trend_following_strategy,
        "Mean Reversion": mean_reversion_strategy,
        "Custom": custom_strategy,
    }

    for name, strategy_func in strategies.items():
        strat_data = strategy_func(data)
        bt = Backtester(strat_data)
        results = bt.run()
        metrics = calculate_metrics(results)

        print(f"\n{name}:")
        print(format_metrics(metrics))