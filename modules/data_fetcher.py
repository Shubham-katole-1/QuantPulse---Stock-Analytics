import os
import yfinance as yf
import pandas as pd
import streamlit as st
from modules.seed_data import CSV_PATH, STOCKS_DIR, build_full_historical_data

PERIOD_DAYS = {"1mo": 22, "3mo": 65, "6mo": 130, "1y": 252, "2y": 504, "5y": 1260}

def _load_saved_csv(ticker: str, period: str = "6mo"):
    safe_file = os.path.join(STOCKS_DIR, ticker.upper().replace(".", "_") + ".csv")
    if os.path.exists(safe_file):
        sub = pd.read_csv(safe_file)
    elif os.path.exists(CSV_PATH):
        df_all = pd.read_csv(CSV_PATH)
        sub = df_all[df_all["Ticker"] == ticker.upper()].copy()
    else:
        return None, None

    if sub.empty:
        return None, None

    sub["Date"] = pd.to_datetime(sub["Date"])
    sub = sub.sort_values("Date").tail(PERIOD_DAYS.get(period, 130)).reset_index(drop=True)
    meta = sub.iloc[-1]
    info = {
        "longName": meta["Company"],
        "sector": meta["Sector"],
        "industry": meta["Sector"],
        "currency": meta["Currency"],
        "fiftyTwoWeekLow": float(sub.tail(252)["Low"].min()),
        "fiftyTwoWeekHigh": float(sub.tail(252)["High"].max()),
        "marketCap": None,
        "trailingPE": None,
        "bookValue": None,
        "longBusinessSummary": f"{meta['Company']} ({ticker.upper()}) — Historical OHLCV dataset stored in D:\\Stock_Price_Tracker\\data."
    }
    return sub[["Date", "Open", "High", "Low", "Close", "Volume"]], info

@st.cache_data(ttl=300)
def fetch_stock_data(ticker: str, period: str = "6mo", interval: str = "1d"):
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period, interval=interval)
        if df is not None and not df.empty:
            df.reset_index(inplace=True)
            date_col = "Datetime" if "Datetime" in df.columns else "Date"
            df[date_col] = pd.to_datetime(df[date_col]).dt.tz_localize(None)
            df.rename(columns={date_col: "Date"}, inplace=True)
            info = stock.info
            return df, info
    except Exception:
        pass
    return _load_saved_csv(ticker, period)

@st.cache_data(ttl=300)
def fetch_multi_stock_data(tickers: list, period: str = "6mo"):
    combined = pd.DataFrame()
    for t in tickers:
        df, _ = fetch_stock_data(t, period=period)
        if df is not None and not df.empty:
            temp = df.set_index("Date")
            combined[t] = ((temp["Close"] - temp["Close"].iloc[0]) / temp["Close"].iloc[0]) * 100
    return combined

def get_live_price(ticker: str):
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="2d")
        if len(hist) >= 2:
            prev_close = float(hist["Close"].iloc[-2])
            curr_price = float(hist["Close"].iloc[-1])
            change = curr_price - prev_close
            pct_change = (change / prev_close) * 100
            return round(curr_price, 2), round(change, 2), round(pct_change, 2)
    except Exception:
        pass
    df, _ = _load_saved_csv(ticker, "1mo")
    if df is not None and len(df) >= 2:
        prev_close = float(df["Close"].iloc[-2])
        curr_price = float(df["Close"].iloc[-1])
        change = curr_price - prev_close
        pct_change = (change / prev_close) * 100
        return round(curr_price, 2), round(change, 2), round(pct_change, 2)
    return None, None, None
