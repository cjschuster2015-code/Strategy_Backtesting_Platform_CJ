import pandas as pd
import numpy as np


def add_sma(df: pd.DataFrame, period: int = 20, column: str = "close") -> pd.DataFrame:
    """Simple Moving Average — average price over the last `period` days."""
    df[f"SMA_{period}"] = df[column].rolling(window=period).mean()
    return df


def add_ema(df: pd.DataFrame, period: int = 20, column: str = "close") -> pd.DataFrame:
    """Exponential Moving Average — like SMA but weights recent prices more heavily."""
    df[f"EMA_{period}"] = df[column].ewm(span=period, adjust=False).mean()
    return df


def add_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9, column: str = "close") -> pd.DataFrame:
    """
    MACD (Moving Average Convergence Divergence) — trend/momentum indicator.
    MACD line = fast EMA - slow EMA
    Signal line = EMA of the MACD line
    """
    ema_fast = df[column].ewm(span=fast, adjust=False).mean()
    ema_slow = df[column].ewm(span=slow, adjust=False).mean()
    df["MACD"] = ema_fast - ema_slow
    df["MACD_signal"] = df["MACD"].ewm(span=signal, adjust=False).mean()
    df["MACD_hist"] = df["MACD"] - df["MACD_signal"]
    return df


def add_adx(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """
    ADX (Average Directional Index) — measures trend STRENGTH (not direction).
    Higher ADX = stronger trend, regardless of up or down.
    """
    high = df["high"]
    low = df["low"]
    close = df["close"]

    plus_dm = high.diff()
    minus_dm = -low.diff()
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    plus_dm[(plus_dm - minus_dm) < 0] = 0
    minus_dm[(minus_dm - plus_dm) < 0] = 0

    tr1 = high - low
    tr2 = (high - close.shift()).abs()
    tr3 = (low - close.shift()).abs()
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    atr = true_range.rolling(window=period).mean()
    plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)

    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di)
    df["ADX"] = dx.rolling(window=period).mean()
    return df


def add_rsi(df: pd.DataFrame, period: int = 14, column: str = "close") -> pd.DataFrame:
    """
    RSI (Relative Strength Index) — momentum oscillator, 0-100.
    Above 70 = overbought, below 30 = oversold.
    """
    delta = df[column].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    return df


def add_bollinger_bands(df: pd.DataFrame, period: int = 20, num_std: float = 2, column: str = "close") -> pd.DataFrame:
    """
    Bollinger Bands — a moving average with bands `num_std` standard deviations above/below.
    Price near the upper band = relatively expensive; near lower band = relatively cheap.
    """
    sma = df[column].rolling(window=period).mean()
    std = df[column].rolling(window=period).std()
    df["BB_middle"] = sma
    df["BB_upper"] = sma + (num_std * std)
    df["BB_lower"] = sma - (num_std * std)
    return df


def add_atr(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """ATR (Average True Range) — measures volatility, regardless of direction."""
    high = df["high"]
    low = df["low"]
    close = df["close"]

    tr1 = high - low
    tr2 = (high - close.shift()).abs()
    tr3 = (low - close.shift()).abs()
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    df["ATR"] = true_range.rolling(window=period).mean()
    return df


def add_obv(df: pd.DataFrame) -> pd.DataFrame:
    """
    OBV (On-Balance Volume) — running total of volume, added on up days and subtracted on down days.
    Confirms whether volume supports a price trend.
    """
    direction = np.sign(df["close"].diff()).fillna(0)
    df["OBV"] = (direction * df["volume"]).cumsum()
    return df


def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Convenience function: runs all indicators above and returns the enriched DataFrame."""
    df = add_sma(df, 20)
    df = add_sma(df, 50)
    df = add_ema(df, 20)
    df = add_macd(df)
    df = add_adx(df)
    df = add_rsi(df)
    df = add_bollinger_bands(df)
    df = add_atr(df)
    df = add_obv(df)
    return df


if __name__ == "__main__":
    from data_connector import get_historical_data

    ticker = input("Enter a ticker to test indicators on (e.g. AAPL): ").strip().upper()
    data = get_historical_data(ticker)
    data = add_all_indicators(data)

    print(f"\nColumns now in the DataFrame:\n{list(data.columns)}")
    print(f"\nLast 5 rows:\n{data.tail()}")