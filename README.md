\# Technical Indicators \& Strategy Backtesting Platform



A backtesting platform built with Alpaca's Historical Market Data API to evaluate multiple algorithmic trading strategies on a risk-adjusted basis.



\## Overview



This project downloads 5 years of daily OHLCV data, computes technical indicators, implements three trading strategies, backtests them with a reusable engine, and compares performance using risk-adjusted metrics.



\## Project Structure



\- `data\_connector.py` — Fetches historical OHLCV data from Alpaca

\- `indicators.py` — Implements 8 technical indicators (SMA, EMA, MACD, ADX, RSI, Bollinger Bands, ATR, OBV)

\- `strategies.py` — Implements 3 trading strategies (Trend Following, Mean Reversion, Custom)

\- `backtester.py` — Reusable backtesting engine (long-only, no leverage, $100,000 starting capital)

\- `metrics.py` — Calculates performance metrics (Total Return, CAGR, Volatility, Sharpe, Sortino, Max Drawdown, Win Rate)

\- `charts.py` — Generates price/signal charts, equity curve comparison, and drawdown comparison

\- `generate\_report.py` — Runs the full pipeline and outputs the final comparison table



\## Setup



1\. Clone this repository

2\. Create a virtual environment: `py -m venv venv`

3\. Activate it: `.\\venv\\Scripts\\Activate`

4\. Install dependencies: `py -m pip install -r requirements.txt`

5\. Create a `.env` file in the project root with your own Alpaca API keys:



ALPACA\_API\_KEY=your\_key\_here

ALPACA\_SECRET\_KEY=your\_secret\_key



\## Usage



Run any module standalone to test it, or run the full pipeline:



```powershell

py generate\_report.py

```



\## Strategies



\*\*Trend Following:\*\* Buys when MACD > Signal line and ADX > 25 (strong trend). Sells when MACD < Signal line.



\*\*Mean Reversion:\*\* Buys when RSI < 30 and price is below the lower Bollinger Band. Sells when RSI > 70 and price is above the upper Bollinger Band.



\*\*Custom:\*\* Buys when RSI > 50, price is above SMA\_50, and OBV is rising over the past 5 days (combining momentum, trend, and volume categories). Sells when RSI < 45 or price drops below SMA\_50.



\## Results (AAPL, 5-Year Backtest)



| Strategy | Total Return | Sharpe | Sortino | Max Drawdown |

|---|---|---|---|---|

| Buy \& Hold | 107.28% | - | - | - |

| Trend Following | 68.73% | 0.74 | 0.65 | -16.41% |

| Mean Reversion | 33.65% | 0.37 | 0.40 | -30.22% |

| Custom | 81.52% | 0.87 | 0.93 | -16.68% |



See `final\_report.pdf` for full discussion of results.



\## AI Assistance Disclosure



This project was completed with assistance from Claude (Anthropic). AI assistance was used to help design the backtesting engine architecture, explain the mathematical formulas behind each technical indicator, and debug syntax/logic errors during development. The goal throughout was to understand how each component works, not to copy solutions without comprehension — each script was tested and verified independently before moving to the next. All strategy logic, indicator selection, and results interpretation were reviewed and understood by the student.

