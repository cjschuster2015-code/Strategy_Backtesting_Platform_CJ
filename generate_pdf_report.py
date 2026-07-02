from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch

doc = SimpleDocTemplate("final_report.pdf", pagesize=letter)
styles = getSampleStyleSheet()
story = []

# Title
story.append(Paragraph("Technical Indicators & Strategy Backtesting Report", styles["Title"]))
story.append(Spacer(1, 12))
story.append(Paragraph("Ticker: AAPL | Backtest Period: 5 Years | Initial Capital: $100,000", styles["Normal"]))
story.append(Spacer(1, 24))

# Strategy Descriptions
story.append(Paragraph("Strategy Descriptions", styles["Heading1"]))

story.append(Paragraph("Trend Following", styles["Heading2"]))
story.append(Paragraph(
    "Buys when MACD crosses above its signal line while ADX is above 25, indicating a strong trend. "
    "Sells when MACD crosses below its signal line.", styles["Normal"]))
story.append(Spacer(1, 12))

story.append(Paragraph("Mean Reversion", styles["Heading2"]))
story.append(Paragraph(
    "Buys when RSI drops below 30 and price falls below the lower Bollinger Band, signaling an oversold "
    "condition. Sells when RSI rises above 70 and price rises above the upper Bollinger Band.", styles["Normal"]))
story.append(Spacer(1, 12))

story.append(Paragraph("Custom Strategy", styles["Heading2"]))
story.append(Paragraph(
    "Combines momentum (RSI), trend (SMA_50), and volume (OBV) categories. Buys when RSI is above 50, "
    "price is above the 50-day SMA, and OBV has risen over the past 5 days. Sells when RSI drops below "
    "45 or price falls below the 50-day SMA.", styles["Normal"]))
story.append(Spacer(1, 24))

# Performance Comparison Table
story.append(Paragraph("Performance Comparison", styles["Heading1"]))

table_data = [
    ["Strategy", "Total Return", "Sharpe", "Sortino", "Max Drawdown"],
    ["Buy & Hold", "107.28%", "-", "-", "-"],
    ["Trend Following", "68.73%", "0.74", "0.65", "-16.41%"],
    ["Mean Reversion", "33.65%", "0.37", "0.40", "-30.22%"],
    ["Custom", "81.52%", "0.87", "0.93", "-16.68%"],
]

t = Table(table_data, hAlign="LEFT")
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#333333")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story.append(t)
story.append(Spacer(1, 24))

# Discussion
story.append(Paragraph("Discussion of Results", styles["Heading1"]))

discussion_text = """
Over the 5-year backtest period on AAPL, Buy & Hold produced the highest raw return (107.28%), 
outperforming all three active strategies. This is a common outcome during a strong bull market, 
as simply staying invested captures the full upside while active strategies inherently sit in cash 
during some portion of the time.
<br/><br/>
On a risk-adjusted basis, the Custom strategy performed best among the three active strategies, with 
the highest Sharpe Ratio (0.87) and Sortino Ratio (0.93), while keeping a max drawdown (-16.68%) nearly 
identical to Trend Following's (-16.41%). This indicates Custom delivered the most return per unit of 
risk taken, by combining trend, momentum, and volume confirmation to filter out weaker signals.
<br/><br/>
Trend Following ranked second on risk-adjusted metrics (Sharpe 0.74), with a similar drawdown profile 
to Custom but lower absolute return, suggesting its ADX filter kept it out of some profitable but 
noisier moves.
<br/><br/>
Mean Reversion was the weakest performer across every metric, including the worst drawdown (-30.22%). 
This aligns with expectations: mean reversion strategies are designed for range-bound or choppy markets, 
and in a persistent uptrend, buying dips based on RSI/Bollinger Band signals can mean repeatedly buying 
into a stock that keeps falling before a genuine reversal occurs.
<br/><br/>
<b>Conclusion:</b> On a risk-adjusted basis, the Custom strategy performed best among the three active 
strategies tested, though none beat passive Buy & Hold on raw return during this particular bull-market 
period. This highlights that risk-adjusted outperformance and outright outperformance are different 
questions, and the answer depends heavily on the market regime being tested.
"""
story.append(Paragraph(discussion_text, styles["Normal"]))
story.append(PageBreak())

# Charts
story.append(Paragraph("Charts", styles["Heading1"]))
story.append(Spacer(1, 12))

chart_files = [
    ("charts/equity_curve.png", "Equity Curve Comparison"),
    ("charts/drawdowns.png", "Drawdown Comparison"),
    ("charts/price_Trend_Following.png", "Trend Following - Price & Signals"),
    ("charts/price_Mean_Reversion.png", "Mean Reversion - Price & Signals"),
    ("charts/price_Custom.png", "Custom Strategy - Price & Signals"),
]

for path, caption in chart_files:
    story.append(Paragraph(caption, styles["Heading2"]))
    story.append(Image(path, width=6.5 * inch, height=2.8 * inch))
    story.append(Spacer(1, 16))

doc.build(story)
print("Report saved as final_report.pdf")