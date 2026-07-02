import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pandas as pd
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame

# Load API keys from .env
load_dotenv()
API_KEY = os.getenv("ALPACA_API_KEY")
SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")


def get_historical_data(ticker: str, years: int = 5) -> pd.DataFrame:
    """
    Fetch daily OHLCV data for a given ticker going back `years` years.
    Returns a pandas DataFrame indexed by date.
    """
    client = StockHistoricalDataClient(API_KEY, SECRET_KEY)

    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)

    request_params = StockBarsRequest(
        symbol_or_symbols=ticker,
        timeframe=TimeFrame.Day,
        start=start_date,
        end=end_date,
    )

    bars = client.get_stock_bars(request_params)
    df = bars.df  # multi-index DataFrame: (symbol, timestamp)

    # Drop the symbol level of the index so we just have a clean date-indexed DataFrame
    df = df.reset_index(level=0, drop=True)

    return df


if __name__ == "__main__":
    # Quick standalone test
    ticker = input("Enter a ticker (e.g. AAPL): ").strip().upper()
    data = get_historical_data(ticker)
    print(f"\nRetrieved {len(data)} rows for {ticker}")
    print(data.head())
    print(data.tail())