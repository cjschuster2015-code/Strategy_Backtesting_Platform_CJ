import matplotlib.pyplot as plt
import pandas as pd


def plot_price_with_signals(df: pd.DataFrame, strategy_name: str, save_path: str = None):
    """
    Plots price with SMA_20/SMA_50 overlaid, and buy/sell markers based on
    the 'signal' column (where it flips from 0->1 = buy, 1->0 = sell).
    """
    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(df.index, df["close"], label="Close Price", color="black", linewidth=1)
    ax.plot(df.index, df["SMA_20"], label="SMA 20", color="blue", alpha=0.6)
    ax.plot(df.index, df["SMA_50"], label="SMA 50", color="orange", alpha=0.6)

    position_change = df["signal"].diff()
    buy_signals = df[position_change == 1]
    sell_signals = df[position_change == -1]

    ax.scatter(buy_signals.index, buy_signals["close"], marker="^", color="green", s=100, label="Buy", zorder=5)
    ax.scatter(sell_signals.index, sell_signals["close"], marker="v", color="red", s=100, label="Sell", zorder=5)

    ax.set_title(f"{strategy_name} - Price & Signals")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price ($)")
    ax.legend()
    ax.grid(alpha=0.3)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


def plot_equity_curves(results_dict: dict, buy_hold: pd.Series, save_path: str = None):
    """
    Compares portfolio value over time across all strategies vs buy & hold.
    results_dict: {strategy_name: results_dataframe}
    """
    fig, ax = plt.subplots(figsize=(14, 6))

    for name, results in results_dict.items():
        ax.plot(results.index, results["portfolio_value"], label=name)

    ax.plot(buy_hold.index, buy_hold, label="Buy & Hold", color="black", linestyle="--")

    ax.set_title("Equity Curve Comparison")
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio Value ($)")
    ax.legend()
    ax.grid(alpha=0.3)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


def plot_drawdowns(results_dict: dict, save_path: str = None):
    """Compares drawdown (decline from peak) over time across all strategies."""
    fig, ax = plt.subplots(figsize=(14, 6))

    for name, results in results_dict.items():
        cumulative = results["portfolio_value"]
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max
        ax.plot(results.index, drawdown, label=name)

    ax.set_title("Drawdown Comparison")
    ax.set_xlabel("Date")
    ax.set_ylabel("Drawdown (%)")
    ax.legend()
    ax.grid(alpha=0.3)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    from data_connector import get_historical_data
    from indicators import add_all_indicators
    from strategies import trend_following_strategy, mean_reversion_strategy, custom_strategy
    from backtester import Backtester
    import os

    os.makedirs("charts", exist_ok=True)

    ticker = input("Enter a ticker to generate charts for (e.g. AAPL): ").strip().upper()
    data = get_historical_data(ticker)
    data = add_all_indicators(data)

    strategies = {
        "Trend Following": trend_following_strategy,
        "Mean Reversion": mean_reversion_strategy,
        "Custom": custom_strategy,
    }

    results_dict = {}
    buy_hold = None

    for name, strategy_func in strategies.items():
        strat_data = strategy_func(data)
        bt = Backtester(strat_data)
        results = bt.run()
        results_dict[name] = results
        buy_hold = results["buy_hold_value"]

        # Price chart with signals, one per strategy
        safe_name = name.replace(" ", "_")
        plot_price_with_signals(results, name, save_path=f"charts/price_{safe_name}.png")

    plot_equity_curves(results_dict, buy_hold, save_path="charts/equity_curve.png")
    plot_drawdowns(results_dict, save_path="charts/drawdowns.png")

    print("\nAll charts saved to the 'charts' folder.")