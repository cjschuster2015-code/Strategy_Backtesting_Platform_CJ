import pandas as pd
import numpy as np


class Backtester:
    """
    A reusable backtesting engine.
    Takes a DataFrame with a 'signal' column (1 = hold long, 0 = hold cash)
    and simulates trading it with a starting capital, long-only, no leverage.
    """

    def __init__(self, data: pd.DataFrame, initial_capital: float = 100_000):
        self.data = data.copy()
        self.initial_capital = initial_capital
        self.results = None

    def run(self, signal_column: str = "signal") -> pd.DataFrame:
        """
        Simulates the strategy day by day.

        IMPORTANT: we use the signal from the PREVIOUS day to decide today's position.
        This avoids "look-ahead bias" — in real life you can't trade on a signal
        until the day AFTER you know about it, since the signal is based on that
        day's closing price.
        """
        df = self.data.copy()

        # Shift signal forward by 1 day: today's position is based on yesterday's signal
        df["position"] = df[signal_column].shift(1).fillna(0)

        # Daily return of just holding the stock
        df["market_return"] = df["close"].pct_change()

        # Strategy return = market return * whether we were in the position that day
        df["strategy_return"] = df["market_return"] * df["position"]

        # Track portfolio value over time
        df["portfolio_value"] = self.initial_capital * (1 + df["strategy_return"]).cumprod()

        # Track buy & hold for comparison
        df["buy_hold_value"] = self.initial_capital * (1 + df["market_return"]).cumprod()

        # Log trades: a trade happens whenever position changes
        df["trade"] = df["position"].diff().fillna(0)

        self.results = df
        return df

    def get_trades(self) -> pd.DataFrame:
        """Returns just the rows where a trade (entry or exit) occurred."""
        if self.results is None:
            raise ValueError("Run the backtest first with .run()")
        trades = self.results[self.results["trade"] != 0]
        return trades[["close", "position", "trade"]]