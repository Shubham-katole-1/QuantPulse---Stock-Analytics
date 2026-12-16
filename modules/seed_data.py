import os
import sqlite3
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

DATA_DIR = r"D:\Stock_Price_Tracker\data"
STOCKS_DIR = os.path.join(DATA_DIR, "stocks")
CSV_PATH = os.path.join(DATA_DIR, "historical_stocks.csv")
DB_PATH = os.path.join(DATA_DIR, "stock_tracker.db")

STOCK_MASTER = [
    ("RELIANCE.NS", "Reliance Industries Ltd", "Energy & Telecom", "INR"),
    ("TCS.NS", "Tata Consultancy Services", "IT Services", "INR"),
    ("INFY.NS", "Infosys Limited", "IT Services", "INR"),
    ("HDFCBANK.NS", "HDFC Bank Limited", "Banking & Finance", "INR"),
    ("ICICIBANK.NS", "ICICI Bank Limited", "Banking & Finance", "INR"),
    ("SBIN.NS", "State Bank of India", "Banking & Finance", "INR"),
    ("TATAMOTORS.NS", "Tata Motors Limited", "Automobile", "INR"),
    ("WIPRO.NS", "Wipro Limited", "IT Services", "INR"),
    ("BHARTIARTL.NS", "Bharti Airtel Limited", "Telecom", "INR"),
    ("ITC.NS", "ITC Limited", "FMCG", "INR"),
    ("AAPL", "Apple Inc.", "Technology", "USD"),
    ("MSFT", "Microsoft Corporation", "Technology", "USD"),
    ("GOOGL", "Alphabet Inc.", "Technology", "USD"),
    ("NVDA", "NVIDIA Corporation", "Semiconductors", "USD"),
    ("TSLA", "Tesla Inc.", "Automotive & Clean Energy", "USD"),
]

def build_full_historical_data(period="5y"):
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(STOCKS_DIR, exist_ok=True)

    master_frames = []

    for ticker, company, sector, currency in STOCK_MASTER:
        print(f"Fetching 5-year historical data for {ticker}...")
        df = pd.DataFrame()
        try:
            hist = yf.Ticker(ticker).history(period=period, interval="1d")
            if hist is not None and not hist.empty:
                hist.reset_index(inplace=True)
                date_col = "Datetime" if "Datetime" in hist.columns else "Date"
                hist[date_col] = pd.to_datetime(hist[date_col]).dt.tz_localize(None)
                hist.rename(columns={date_col: "Date"}, inplace=True)
                df = hist[["Date", "Open", "High", "Low", "Close", "Volume"]].copy()
        except Exception as e:
            print(f"Warning for {ticker}: {e}")

        if not df.empty:
            df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
            for col in ["Open", "High", "Low", "Close"]:
                df[col] = df[col].round(2)
            df["Volume"] = df["Volume"].fillna(0).astype(int)
            df.insert(1, "Ticker", ticker)
            df.insert(2, "Company", company)
            df.insert(3, "Sector", sector)
            df.insert(4, "Currency", currency)

            # Save individual stock CSV in D:\Stock_Price_Tracker\data\stocks\
            safe_name = ticker.replace(".", "_") + ".csv"
            df.to_csv(os.path.join(STOCKS_DIR, safe_name), index=False)
            master_frames.append(df)

    if master_frames:
        full_df = pd.concat(master_frames, ignore_index=True)
        full_df.to_csv(CSV_PATH, index=False)
        print(f"\nSaved {len(full_df):,} total historical rows across {len(master_frames)} stocks to {CSV_PATH}")

    # Populate SQLite Watchlist & Alerts
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT UNIQUE NOT NULL,
            company_name TEXT,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS price_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            condition TEXT NOT NULL,
            target_price REAL NOT NULL,
            status TEXT DEFAULT 'ACTIVE',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS alert_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            message TEXT NOT NULL,
            triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    for ticker, company, _, _ in STOCK_MASTER:
        c.execute("INSERT OR IGNORE INTO watchlist (ticker, company_name) VALUES (?, ?)", (ticker, company))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    build_full_historical_data("5y")
