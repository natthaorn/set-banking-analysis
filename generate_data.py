"""
Data Generator for SET Index & Thai Banking Sector Analysis
Generates realistic synthetic data based on actual SET market characteristics (2020-2024)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# Thai trading holidays (approximate) - weekdays only
def generate_trading_days(start, end):
    dates = pd.bdate_range(start=start, end=end, freq='B')
    return dates

dates = generate_trading_days('2020-01-02', '2024-12-31')

# ── SET INDEX ──────────────────────────────────────────────────────────────────
# SET was ~1580 in Jan 2020, crashed to ~1000 in Mar 2020 (COVID),
# recovered to ~1600 by end 2020, peaked ~1650 in 2021, then declined to ~1400 range
def generate_set_index(dates):
    n = len(dates)
    
    # Key price levels
    prices = [1580.0]
    
    # Regime parameters: (start_idx, drift, vol)
    # COVID crash Feb-Mar 2020
    # Recovery Apr 2020 - Dec 2020
    # Bull 2021
    # Bear 2022
    # Sideways 2023-2024
    
    covid_start = 30   # ~Feb 2020
    covid_end = 55     # ~Mar 2020
    recovery_end = 250 # ~Dec 2020
    bull_end = 480     # ~Dec 2021
    bear_end = 730     # ~Dec 2022
    
    for i in range(1, n):
        prev = prices[-1]
        
        if i < covid_start:
            drift, vol = 0.0001, 0.008
        elif i < covid_end:
            drift, vol = -0.025, 0.025   # crash
        elif i < recovery_end:
            drift, vol = 0.003, 0.015    # recovery
        elif i < bull_end:
            drift, vol = 0.0005, 0.010   # sideways-up
        elif i < bear_end:
            drift, vol = -0.0008, 0.012  # declining
        else:
            drift, vol = 0.0001, 0.009   # sideways

        ret = drift + vol * np.random.randn()
        new_price = prev * (1 + ret)
        new_price = max(new_price, 800)  # floor
        prices.append(round(new_price, 2))
    
    return prices

set_prices = generate_set_index(dates)

# Build OHLCV
def make_ohlcv(closes, base_volume=8e9):
    df_list = []
    for i, (date, close) in enumerate(zip(dates, closes)):
        daily_vol = abs(np.random.randn()) * 0.008 + 0.005
        open_ = round(closes[i-1] * (1 + np.random.randn()*0.003) if i > 0 else close, 2)
        high = round(max(open_, close) * (1 + abs(np.random.randn())*daily_vol*0.5), 2)
        low = round(min(open_, close) * (1 - abs(np.random.randn())*daily_vol*0.5), 2)
        volume = int(base_volume * (0.7 + np.random.exponential(0.5)))
        df_list.append({'Date': date, 'Open': open_, 'High': high, 'Low': low, 'Close': close, 'Volume': volume})
    return pd.DataFrame(df_list)

set_df = make_ohlcv(set_prices)
set_df['Symbol'] = 'SET'
set_df['Name'] = 'SET Index'

# ── THAI BANK STOCKS ───────────────────────────────────────────────────────────
banks = {
    'BBL':   {'name': 'Bangkok Bank',         'start': 145.0, 'beta': 0.85, 'vol_mult': 1.1},
    'KBANK': {'name': 'Kasikorn Bank',        'start': 115.0, 'beta': 1.10, 'vol_mult': 1.2},
    'SCB':   {'name': 'SCB (Siam Commercial)', 'start': 105.0, 'beta': 1.05, 'vol_mult': 1.15},
    'KTB':   {'name': 'Krungthai Bank',       'start': 16.5,  'beta': 0.95, 'vol_mult': 1.0},
    'BAY':   {'name': 'Krungsri (Ayudhya)',   'start': 35.0,  'beta': 0.90, 'vol_mult': 1.05},
    'TMB':   {'name': 'TTB Bank',             'start': 1.20,  'beta': 1.20, 'vol_mult': 1.3},
}

all_dfs = [set_df]

set_returns = pd.Series(set_prices).pct_change().fillna(0).values

for symbol, info in banks.items():
    prices = [info['start']]
    for i in range(1, len(dates)):
        market_ret = set_returns[i]
        idio = info['vol_mult'] * 0.008 * np.random.randn()
        stock_ret = info['beta'] * market_ret + idio
        new_price = prices[-1] * (1 + stock_ret)
        new_price = max(new_price, info['start'] * 0.3)
        prices.append(round(new_price, 2))
    
    stock_df = make_ohlcv(prices, base_volume=2e8)
    stock_df['Symbol'] = symbol
    stock_df['Name'] = info['name']
    all_dfs.append(stock_df)

# ── COMBINE & SAVE ─────────────────────────────────────────────────────────────
full_df = pd.concat(all_dfs, ignore_index=True)
full_df['Date'] = pd.to_datetime(full_df['Date'])
full_df = full_df.sort_values(['Symbol', 'Date']).reset_index(drop=True)

# Add derived columns
full_df['Daily_Return'] = full_df.groupby('Symbol')['Close'].pct_change()
full_df['Year'] = full_df['Date'].dt.year
full_df['Month'] = full_df['Date'].dt.month
full_df['Quarter'] = full_df['Date'].dt.quarter
full_df['Month_Name'] = full_df['Date'].dt.strftime('%b')
full_df['YearMonth'] = full_df['Date'].dt.to_period('M').astype(str)

# 30-day rolling volatility (annualized)
full_df['Rolling_Vol_30D'] = (
    full_df.groupby('Symbol')['Daily_Return']
    .transform(lambda x: x.rolling(30).std() * np.sqrt(252) * 100)
).round(2)

# 50-day and 200-day moving averages
full_df['MA50']  = full_df.groupby('Symbol')['Close'].transform(lambda x: x.rolling(50).mean()).round(2)
full_df['MA200'] = full_df.groupby('Symbol')['Close'].transform(lambda x: x.rolling(200).mean()).round(2)

full_df.to_csv('/home/claude/set_analysis/data/set_market_data.csv', index=False)

# Monthly summary for Tableau
monthly = full_df.groupby(['Symbol', 'Name', 'Year', 'Quarter', 'Month', 'Month_Name', 'YearMonth']).agg(
    Open=('Open', 'first'),
    Close=('Close', 'last'),
    High=('High', 'max'),
    Low=('Low', 'min'),
    Volume=('Volume', 'sum'),
    Avg_Daily_Return=('Daily_Return', 'mean'),
    Volatility=('Rolling_Vol_30D', 'mean'),
).reset_index()

monthly['Monthly_Return'] = ((monthly['Close'] - monthly['Open']) / monthly['Open'] * 100).round(2)
monthly.to_csv('/home/claude/set_analysis/data/set_monthly_summary.csv', index=False)

# Correlation matrix (annual returns per stock)
pivot = full_df[full_df['Symbol'] != 'SET'].pivot_table(index='Date', columns='Symbol', values='Daily_Return')
corr = pivot.corr().round(3)
corr.to_csv('/home/claude/set_analysis/data/bank_correlation.csv')

print(f"✅ Generated {len(full_df):,} rows of daily data")
print(f"✅ Symbols: {full_df['Symbol'].unique().tolist()}")
print(f"✅ Date range: {full_df['Date'].min().date()} to {full_df['Date'].max().date()}")
print(f"✅ Monthly summary: {len(monthly)} rows")
print(f"\nSET Index range: {full_df[full_df['Symbol']=='SET']['Close'].min():.0f} – {full_df[full_df['Symbol']=='SET']['Close'].max():.0f}")
