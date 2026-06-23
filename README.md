# 📊 SET Index & Thai Banking Sector Analysis (2020–2024)

**Author:** Natthaorn Lapprasitsuk  
**Tools:** Python (Pandas, NumPy, Matplotlib, Seaborn) · Tableau  
**GitHub:** [github.com/natthaorn](https://github.com/natthaorn)  
**Tableau Dashboard:** [View on Tableau Public](https://public.tableau.com/app/profile/natthaorn.lapprasitsuk/vizzes)

---

## 🎯 Project Overview

This project analyzes the **Thailand Stock Exchange (SET) Index** and **6 major Thai bank stocks** over a 5-year period (2020–2024), covering key macroeconomic events including the COVID-19 crash, recovery, and global rate hike cycle.

The analysis demonstrates end-to-end data analyst skills:
- Data generation & cleaning with **Pandas**
- Statistical analysis and financial metrics calculation
- Multi-chart data visualization with **Matplotlib & Seaborn**
- Interactive dashboard with **Tableau**

> **Note on data:** This project uses synthetic data modeled on actual SET market characteristics (price ranges, volatility regimes, correlations). This approach is used to demonstrate analytical methodology independently of API access restrictions.

---

## 📁 Project Structure

```
set_analysis/
├── data/
│   ├── generate_data.py          # Data generation script
│   ├── set_market_data.csv       # Daily OHLCV data (9,128 rows)
│   ├── set_monthly_summary.csv   # Monthly aggregated data
│   └── bank_correlation.csv      # Return correlation matrix
├── analysis.py                   # Full EDA & visualization script
├── output/                       # Generated charts
│   ├── 01_set_price_history.png
│   ├── 02_bank_normalized_performance.png
│   ├── 03_annual_returns_heatmap.png
│   ├── 04_risk_return_scatter.png
│   ├── 05_correlation_heatmap.png
│   └── 06_monthly_distribution.png
└── README.md
```

---

## 🚀 How to Run

```bash
# Clone the repository
git clone https://github.com/natthaorn/set-banking-analysis
cd set-banking-analysis

# Install dependencies
pip install pandas numpy matplotlib seaborn

# Step 1: Generate data
python data/generate_data.py

# Step 2: Run full analysis
python analysis.py
```

---

## 📈 Analysis & Key Findings

### 1. SET Index Price History (2020–2024)
- Plotted daily close price with **50-day and 200-day moving averages**
- Annotated key market events: COVID crash, vaccine rally, Fed rate hike cycle
- Volume bar chart to show trading activity correlation with volatility

### 2. Normalized Bank Stock Performance (Base = 100)
- Compared all 6 bank stocks vs SET Index on equal footing
- **KTB (+88.9%)** and **BBL (+82.4%)** were the strongest performers
- **BAY (+9.5%)** lagged significantly over the 5-year period

### 3. Annual Returns Heatmap
| Stock | 2020 | 2021 | 2022 | 2023 | 2024 |
|-------|------|------|------|------|------|
| SET   | —    | —    | —    | —    | —    |
| BBL   | ✅   | ✅   | —    | ✅   | ✅   |
| KTB   | ✅   | ✅   | ✅   | ✅   | ✅   |

### 4. Risk vs Return Analysis
- Calculated **annualized return** and **annualized volatility** per stock
- **TMB** showed highest volatility (27.8%) — high risk, moderate return
- **BBL** offered the best risk-adjusted profile among banks

### 5. Correlation Matrix
- Average inter-bank return correlation: **0.63** — moderately high
- Banks move together but show meaningful individual stock alpha
- Diversification across Thai bank stocks provides limited risk reduction

### 6. Monthly Seasonality
- Analyzed return distribution across months
- Identified seasonal patterns in SET performance
- Q1 and Q4 show relatively stronger average returns

---

## 🛠️ Skills Demonstrated

| Skill | Detail |
|-------|--------|
| **Data Wrangling** | Pandas: groupby, pivot, rolling windows, pct_change, merge |
| **Statistical Analysis** | Annualized return/vol, correlation, drawdown, distribution |
| **Visualization** | Matplotlib subplots, Seaborn heatmap, multi-axis charts |
| **Financial Domain** | OHLCV, MA crossover, risk-return framework, market regimes |
| **Storytelling** | Annotated events, clear chart titles, business insight summary |

---

## 📊 Tableau Dashboard

The **monthly summary CSV** is designed to connect directly to Tableau for an interactive dashboard featuring:
- SET Index trend line with year filter
- Bank performance comparison bar chart
- Annual returns heatmap
- Risk vs Return bubble chart

👉 [View the live Tableau dashboard](https://public.tableau.com/app/profile/natthaorn.lapprasitsuk/vizzes)

---

## 📬 Contact

**Natthaorn Lapprasitsuk**  
natthaorn.l@gmail.com | Bangkok, Thailand  
[LinkedIn](https://www.linkedin.com/in/natthaornl/) · [GitHub](https://github.com/natthaorn) · [Tableau Public](https://public.tableau.com/app/profile/natthaorn.lapprasitsuk/vizzes)
