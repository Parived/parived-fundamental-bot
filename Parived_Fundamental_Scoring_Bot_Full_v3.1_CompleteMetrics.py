import requests
import pandas as pd
import json
import time
import random
from datetime import datetime
import os

# ========================================
# CONFIGURATION
# ========================================
CACHE_FILE = "stock_cache_full.json"
NIFTY_FILE = "nifty500.csv"
OUTPUT_FILE = "Top_Rated_Stocks_CompleteMetrics.xlsx"

# ========================================
# LOAD CACHE
# ========================================
if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        cache = json.load(f)
else:
    cache = {}

# ========================================
# LOAD SYMBOLS (ONLY SYMBOL COLUMN)
# ========================================
df = pd.read_csv(NIFTY_FILE)
symbols = df.iloc[:, 0].dropna().astype(str).tolist()
print(f"📊 NIFTY 500 मधून {len(symbols)} symbols लोड झाले!\n")

# ========================================
# FAIR VALUE FORMULA (Graham)
# ========================================
def fair_value_calc(eps, growth, pe):
    try:
        eps, growth, pe = float(eps), float(growth), float(pe)
        return round(eps * (8.5 + 2 * growth) * 4.4 / 6.0, 2)
    except:
        return None

# ========================================
# DATA FETCH FUNCTION
# ========================================
def fetch_data(symbol):
    try:
        url = f"https://www.screener.in/company/{symbol}/"
        html = requests.get(url, timeout=20)
        html.raise_for_status()
        tables = pd.read_html(html.text)

        data = {}
        # Try to find financial ratios table
        for t in tables:
            if "Parameter" in t.columns or "Mar 2024" in t.columns:
                df = t
                break
        else:
            df = tables[0]

        df.columns = [c if isinstance(c, str) else str(c) for c in df.columns]
        df = df.astype(str)

        def find_value(key):
            mask = df.apply(lambda row: row.astype(str).str.contains(key, case=False, na=False)).any(axis=1)
            if mask.any():
                val = df[mask].iloc[0, -1]
                return str(val).replace(',', '')
            return None

        # Extract metrics
        data["Revenue Growth %"] = find_value("Sales growth")
        data["EPS Growth %"] = find_value("Profit growth")
        data["P/E Ratio"] = find_value("P/E")
        data["P/B Ratio"] = find_value("P/B")
        data["CMP / BV"] = find_value("Price to book value")
        data["CMP / Sales"] = find_value("Price to sales")
        data["EV / EBITDA"] = find_value("EV / EBITDA")
        data["PEG"] = find_value("PEG")
        data["ROE"] = find_value("ROE")
        data["ROCE"] = find_value("ROCE")
        data["Net Profit Margin"] = find_value("Net profit margin")
        data["Current Ratio"] = find_value("Current ratio")
        data["Asset Turnover Ratio"] = find_value("Asset turnover")
        data["Debt/Equity"] = find_value("Debt to equity")
        data["Interest Coverage Ratio"] = find_value("Interest coverage ratio")

        # Fair Value
        data["Fair Value"] = fair_value_calc(
            data.get("EPS Growth %") or 10,
            data.get("ROE") or 10,
            data.get("P/E Ratio") or 15
        )

        # Scoring Logic
        score = 0
        if data["ROE"] and float(data["ROE"]) > 15: score += 15
        if data["ROCE"] and float(data["ROCE"]) > 15: score += 15
        if data["Debt/Equity"] and float(data["Debt/Equity"]) < 0.5: score += 10
        if data["P/E Ratio"] and float(data["P/E Ratio"]) < 25: score += 10
        if data["Current Ratio"] and float(data["Current Ratio"]) > 1: score += 10
        if data["Net Profit Margin"] and float(data["Net Profit Margin"]) > 10: score += 10
        if data["Revenue Growth %"] and float(data["Revenue Growth %"]) > 8: score += 10
        if data["EPS Growth %"] and float(data["EPS Growth %"]) > 8: score += 10

        data["Total Score"] = score
        data["Rating"] = "⭐⭐⭐⭐⭐" if score >= 70 else ("⭐⭐⭐" if score >= 50 else "⭐⭐")
        data["Updated On"] = str(datetime.now().date())

        return data

    except Exception as e:
        print(f"⚠️ {symbol}: Error fetching ({e})")
        return None

# ========================================
# MAIN LOOP
# ========================================
results = []
for i, symbol in enumerate(symbols, 1):
    print(f"{i}/{len(symbols)} ⏳ {symbol} डेटा घेत आहे...")

    if symbol in cache and (time.time() - cache[symbol].get("timestamp", 0) < 60 * 60 * 24):
        data = cache[symbol]
        print(f"📦 {symbol}: Cache मधून डेटा वापरला ✅")
    else:
        data = fetch_data(symbol)
        if data:
            data["timestamp"] = time.time()
            cache[symbol] = data
            print(f"✅ {symbol}: डेटा अपडेट झाला!")
        else:
            print(f"⚠️ {symbol}: डेटा मिळाला नाही.")
        time.sleep(random.uniform(5, 10))

    if data:
        data["Symbol"] = symbol
        results.append(data)

# ========================================
# SAVE CACHE & EXPORT EXCEL
# ========================================
with open(CACHE_FILE, "w", encoding="utf-8") as f:
    json.dump(cache, f, indent=4, ensure_ascii=False)

df_out = pd.DataFrame(results)
df_out.to_excel(OUTPUT_FILE, index=False)

print(f"\n📁 Excel तयार: {OUTPUT_FILE}")
print("🎯 सर्व डेटा पूर्ण ✅")
