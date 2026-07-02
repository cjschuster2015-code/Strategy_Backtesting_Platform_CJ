import pandas as pd


def trend_following_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trend Following Strategy.

    Buy when:
      - MACD > MACD signal line (bullish momentum)
      - ADX > 25 (trend is strong, not choppy)
    Sell when:
      - MACD < MACD signal line

    Requires columns: MACD, MACD_signal, ADX (from indicators.py)
    """
    df = df.copy()

    buy_condition = (df["MACD"] > df["MACD_signal"]) & (df["ADX"] > 25)
    sell_condition = df["MACD"] < df["MACD_signal"]

    # Start with no position
    df["signal"] = 0

    # We build the signal as a "state machine": once we buy, stay in
    # until a sell condition triggers. This avoids flickering in and out
    # of a position every single day.
    position = 0
    signals = []
    for i in range(len(df)):
        if buy_condition.iloc[i]:
            position = 1
        elif sell_condition.iloc[i]:
            position = 0
        signals.append(position)

    df["signal"] = signals
    return df

def mean_reversion_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """
    Mean Reversion Strategy.

    Buy when:
      - RSI < 30 (oversold)
      - Price below lower Bollinger Band
    Sell when:
      - RSI > 70 (overbought)
      - Price above upper Bollinger Band

    Requires columns: RSI, BB_lower, BB_upper (from indicators.py)
    """
    df = df.copy()

    buy_condition = (df["RSI"] < 30) & (df["close"] < df["BB_lower"])
    sell_condition = (df["RSI"] > 70) & (df["close"] > df["BB_upper"])

    position = 0
    signals = []
    for i in range(len(df)):
        if buy_condition.iloc[i]:
            position = 1
        elif sell_condition.iloc[i]:
            position = 0
        signals.append(position)

    df["signal"] = signals
    return df


def custom_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """
    Custom Strategy: combines momentum, trend, and volume.

    Buy when:
      - RSI > 50 (positive momentum, but not necessarily overbought)
      - Price above SMA_50 (confirms uptrend)
      - OBV is rising over the last 5 days (volume supports the move)
    Sell when:
      - RSI < 45 (momentum fading)
      - OR price drops below SMA_50 (trend broken)

    Requires columns: RSI, SMA_50, OBV
    """
    df = df.copy()

    obv_rising = df["OBV"] > df["OBV"].shift(5)

    buy_condition = (df["RSI"] > 50) & (df["close"] > df["SMA_50"]) & obv_rising
    sell_condition = (df["RSI"] < 45) | (df["close"] < df["SMA_50"])

    position = 0
    signals = []
    for i in range(len(df)):
        if buy_condition.iloc[i]:
            position = 1
        elif sell_condition.iloc[i]:
            position = 0
        signals.append(position)

    df["signal"] = signals
    return df

if __name__ == "__main__":
    from data_connector import get_historical_data
    from indicators import add_all_indicators
    from backtester import Backtester

    ticker = input("Enter a ticker to test strategies on (e.g. AAPL): ").strip().upper()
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

        final_value = results["portfolio_value"].iloc[-1]
        num_trades = len(bt.get_trades())

        print(f"\n{name}:")
        print(f"  Final portfolio value: ${final_value:,.2f}")
        print(f"  Number of trades: {num_trades}")

    buy_hold_final = results["buy_hold_value"].iloc[-1]
    print(f"\nBuy & Hold final value: ${buy_hold_final:,.2f}")