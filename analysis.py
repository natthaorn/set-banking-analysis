"""
SET Index & Thai Banking Sector — Exploratory Data Analysis
Author: Natthaorn Lapprasitsuk
Tools: Python (Pandas, NumPy, Matplotlib, Seaborn)
Data: Synthetic data modeled on SET market characteristics 2020–2024
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')

# ── STYLE ──────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'figure.dpi': 150,
})
PALETTE = ['#2E7D82', '#E65100', '#1565C0', '#558B2F', '#6A1B9A', '#AD1457']
TEAL = '#2E7D82'

# ── LOAD DATA ──────────────────────────────────────────────────────────────────
df = pd.read_csv('data/set_market_data.csv', parse_dates=['Date'])
monthly = pd.read_csv('data/set_monthly_summary.csv')
corr = pd.read_csv('data/bank_correlation.csv', index_col=0)

set_df = df[df['Symbol'] == 'SET'].copy()
banks_df = df[df['Symbol'] != 'SET'].copy()
bank_symbols = banks_df['Symbol'].unique().tolist()

print("=" * 60)
print("SET INDEX & THAI BANKING SECTOR ANALYSIS (2020–2024)")
print("=" * 60)
print(f"\nDataset: {len(df):,} daily records | {df['Symbol'].nunique()} instruments")
print(f"Period : {df['Date'].min().date()} → {df['Date'].max().date()}")

# ── SECTION 1: DESCRIPTIVE STATISTICS ─────────────────────────────────────────
print("\n── 1. Descriptive Statistics ──────────────────────────────")
stats = df.groupby('Symbol').agg(
    Start_Price=('Close', 'first'),
    End_Price=('Close', 'last'),
    Min_Price=('Close', 'min'),
    Max_Price=('Close', 'max'),
    Mean_Price=('Close', 'mean'),
    Avg_Daily_Return=('Daily_Return', lambda x: x.mean() * 100),
    Annualized_Vol=('Daily_Return', lambda x: x.std() * np.sqrt(252) * 100),
    Trading_Days=('Close', 'count'),
).round(2)
stats['Total_Return_%'] = ((stats['End_Price'] - stats['Start_Price']) / stats['Start_Price'] * 100).round(2)
print(stats[['Start_Price', 'End_Price', 'Total_Return_%', 'Avg_Daily_Return', 'Annualized_Vol']].to_string())

# ── CHART 1: SET INDEX PRICE HISTORY ──────────────────────────────────────────
fig, axes = plt.subplots(2, 1, figsize=(14, 9), gridspec_kw={'height_ratios': [3, 1]})
fig.suptitle('SET Index — Price History & Volume (2020–2024)', fontsize=16, fontweight='bold', y=0.98)

ax1, ax2 = axes

ax1.plot(set_df['Date'], set_df['Close'], color=TEAL, linewidth=1.5, label='SET Close')
ax1.plot(set_df['Date'], set_df['MA50'],  color='#E65100', linewidth=1, linestyle='--', alpha=0.8, label='MA50')
ax1.plot(set_df['Date'], set_df['MA200'], color='#1565C0', linewidth=1, linestyle='--', alpha=0.8, label='MA200')

# Annotate key events
events = [
    ('2020-03-15', 'COVID\nCrash', 'red'),
    ('2020-11-01', 'Vaccine\nNews', 'green'),
    ('2022-01-01', 'Fed Rate\nHikes Begin', 'orange'),
]
for date_str, label, color in events:
    date = pd.to_datetime(date_str)
    price = set_df[set_df['Date'] >= date]['Close'].iloc[0]
    ax1.annotate(label, xy=(date, price), xytext=(20, 30),
                textcoords='offset points', fontsize=8, color=color,
                arrowprops=dict(arrowstyle='->', color=color, lw=1.2))

ax1.set_ylabel('Index Level', fontsize=11)
ax1.legend(loc='upper right', fontsize=9)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))

ax2.bar(set_df['Date'], set_df['Volume'] / 1e9, color=TEAL, alpha=0.5, width=1)
ax2.set_ylabel('Volume (B THB)', fontsize=10)
ax2.set_xlabel('Date', fontsize=10)
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}B'))

plt.tight_layout()
plt.savefig('output/01_set_price_history.png', bbox_inches='tight', dpi=150)
plt.close()
print("\n✅ Chart 1 saved: SET Index Price History")

# ── CHART 2: BANK STOCKS NORMALIZED PERFORMANCE ───────────────────────────────
fig, ax = plt.subplots(figsize=(14, 7))
ax.set_title('Thai Bank Stocks — Normalized Performance vs SET Index (Base=100, Jan 2020)', 
             fontsize=14, fontweight='bold', pad=15)

# Plot SET first (thicker, background)
set_norm = set_df.set_index('Date')['Close'] / set_df['Close'].iloc[0] * 100
ax.plot(set_norm.index, set_norm.values, color='black', linewidth=2.5, 
        label='SET Index', zorder=5, alpha=0.6)

for i, symbol in enumerate(bank_symbols):
    bdf = banks_df[banks_df['Symbol'] == symbol].set_index('Date')
    norm = bdf['Close'] / bdf['Close'].iloc[0] * 100
    name = bdf['Name'].iloc[0]
    ax.plot(norm.index, norm.values, color=PALETTE[i], linewidth=1.5,
            label=f'{symbol} — {name}', alpha=0.85)

ax.axhline(100, color='gray', linestyle=':', linewidth=1, alpha=0.5)
ax.set_ylabel('Normalized Price (Base = 100)', fontsize=11)
ax.set_xlabel('Date', fontsize=10)
ax.legend(loc='upper left', fontsize=9, framealpha=0.9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}'))

plt.tight_layout()
plt.savefig('output/02_bank_normalized_performance.png', bbox_inches='tight', dpi=150)
plt.close()
print("✅ Chart 2 saved: Normalized Bank Performance")

# ── CHART 3: ANNUAL RETURNS HEATMAP ───────────────────────────────────────────
annual = df.groupby(['Symbol', 'Year']).apply(
    lambda x: (x['Close'].iloc[-1] / x['Close'].iloc[0] - 1) * 100
).round(1).reset_index(name='Annual_Return')

pivot_annual = annual.pivot(index='Symbol', columns='Year', values='Annual_Return')
order = ['SET', 'BBL', 'KBANK', 'SCB', 'KTB', 'BAY', 'TMB']
pivot_annual = pivot_annual.reindex(order)

fig, ax = plt.subplots(figsize=(11, 5))
ax.set_title('Annual Returns by Stock & Year (%)', fontsize=14, fontweight='bold', pad=15)
sns.heatmap(pivot_annual, annot=True, fmt='.1f', center=0,
            cmap='RdYlGn', linewidths=0.5, linecolor='white',
            annot_kws={'size': 11, 'weight': 'bold'},
            cbar_kws={'label': 'Annual Return (%)', 'shrink': 0.8},
            ax=ax)
ax.set_xlabel('Year', fontsize=11)
ax.set_ylabel('')
ax.tick_params(axis='y', rotation=0)

plt.tight_layout()
plt.savefig('output/03_annual_returns_heatmap.png', bbox_inches='tight', dpi=150)
plt.close()
print("✅ Chart 3 saved: Annual Returns Heatmap")

# ── CHART 4: RISK VS RETURN SCATTER ───────────────────────────────────────────
risk_return = df.groupby('Symbol').agg(
    Ann_Return=('Daily_Return', lambda x: x.mean() * 252 * 100),
    Ann_Vol=('Daily_Return', lambda x: x.std() * np.sqrt(252) * 100),
).round(2)

fig, ax = plt.subplots(figsize=(9, 7))
ax.set_title('Risk vs Return — Thai Banking Sector (2020–2024)', fontsize=14, fontweight='bold', pad=15)

colors_map = dict(zip(['SET'] + bank_symbols, ['black'] + PALETTE))
for symbol, row in risk_return.iterrows():
    color = colors_map.get(symbol, TEAL)
    size = 250 if symbol == 'SET' else 180
    marker = '*' if symbol == 'SET' else 'o'
    ax.scatter(row['Ann_Vol'], row['Ann_Return'], s=size, color=color, 
               marker=marker, zorder=5, edgecolors='white', linewidth=1.5)
    ax.annotate(symbol, (row['Ann_Vol'], row['Ann_Return']),
                textcoords='offset points', xytext=(8, 5), fontsize=11, fontweight='bold', color=color)

ax.axhline(0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
ax.set_xlabel('Annualized Volatility (%)', fontsize=12)
ax.set_ylabel('Annualized Return (%)', fontsize=12)

# Quadrant labels
ax.text(0.03, 0.97, 'Low Risk\nHigh Return', transform=ax.transAxes,
        fontsize=8, va='top', color='green', alpha=0.5)
ax.text(0.75, 0.03, 'High Risk\nLow Return', transform=ax.transAxes,
        fontsize=8, va='bottom', color='red', alpha=0.5)

plt.tight_layout()
plt.savefig('output/04_risk_return_scatter.png', bbox_inches='tight', dpi=150)
plt.close()
print("✅ Chart 4 saved: Risk vs Return Scatter")

# ── CHART 5: CORRELATION HEATMAP ──────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 7))
ax.set_title('Bank Stock Return Correlations (2020–2024)', fontsize=14, fontweight='bold', pad=15)

mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
sns.heatmap(corr, annot=True, fmt='.2f', cmap='Blues',
            vmin=0, vmax=1, linewidths=0.5, linecolor='white',
            annot_kws={'size': 12},
            cbar_kws={'label': 'Pearson Correlation', 'shrink': 0.8},
            ax=ax)
ax.tick_params(axis='both', rotation=0)

plt.tight_layout()
plt.savefig('output/05_correlation_heatmap.png', bbox_inches='tight', dpi=150)
plt.close()
print("✅ Chart 5 saved: Correlation Heatmap")

# ── CHART 6: MONTHLY RETURN DISTRIBUTION ──────────────────────────────────────
monthly_set = monthly[monthly['Symbol'] == 'SET'].copy()

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('SET Index — Monthly Return Distribution & Seasonality (2020–2024)',
             fontsize=14, fontweight='bold')

# Histogram
ax = axes[0]
returns = monthly_set['Monthly_Return'].dropna()
ax.hist(returns, bins=25, color=TEAL, edgecolor='white', alpha=0.85)
ax.axvline(returns.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {returns.mean():.1f}%')
ax.axvline(0, color='black', linestyle=':', linewidth=1)
ax.set_xlabel('Monthly Return (%)', fontsize=11)
ax.set_ylabel('Frequency', fontsize=11)
ax.set_title('Monthly Return Distribution', fontsize=12)
ax.legend(fontsize=10)

# Seasonality boxplot
ax2 = axes[1]
month_order = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
monthly_set['Month_Name'] = pd.Categorical(monthly_set['Month_Name'], categories=month_order, ordered=True)
monthly_set_sorted = monthly_set.sort_values('Month_Name')

monthly_set_sorted.boxplot(column='Monthly_Return', by='Month_Name', ax=ax2,
                            boxprops=dict(color=TEAL),
                            medianprops=dict(color='red', linewidth=2),
                            whiskerprops=dict(color=TEAL),
                            capprops=dict(color=TEAL))
ax2.axhline(0, color='gray', linestyle='--', linewidth=1, alpha=0.7)
ax2.set_title('Monthly Seasonality', fontsize=12)
ax2.set_xlabel('Month', fontsize=11)
ax2.set_ylabel('Monthly Return (%)', fontsize=11)
plt.sca(ax2)
plt.xticks(rotation=45, fontsize=9)
fig.suptitle('SET Index — Monthly Return Distribution & Seasonality (2020–2024)',
             fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('output/06_monthly_distribution.png', bbox_inches='tight', dpi=150)
plt.close()
print("✅ Chart 6 saved: Monthly Distribution & Seasonality")

# ── SECTION 2: KEY FINDINGS ───────────────────────────────────────────────────
print("\n── 2. Key Findings ─────────────────────────────────────────")

best_stock = stats['Total_Return_%'].idxmax()
worst_stock = stats['Total_Return_%'].idxmin()
most_volatile = stats['Annualized_Vol'].idxmax()

print(f"Best performer  (2020–2024): {best_stock} ({stats.loc[best_stock, 'Total_Return_%']:+.1f}%)")
print(f"Worst performer (2020–2024): {worst_stock} ({stats.loc[worst_stock, 'Total_Return_%']:+.1f}%)")
print(f"Most volatile stock        : {most_volatile} ({stats.loc[most_volatile, 'Annualized_Vol']:.1f}% ann. vol)")

set_max_dd = set_df['Close'].min() / set_df['Close'].iloc[0] - 1
print(f"SET max drawdown (from start): {set_max_dd:.1%}")

avg_corr = corr.values[np.triu_indices_from(corr.values, k=1)].mean()
print(f"Average inter-bank correlation: {avg_corr:.2f}")

print("\n✅ Analysis complete! All charts saved to output/")
print("📊 Ready to import into Tableau for dashboard creation")
