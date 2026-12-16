import sqlite3
import os

DB_PATH = os.path.join("D:\\Stock_Price_Tracker\\data", "stock_tracker.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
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
    c.execute("SELECT COUNT(*) FROM watchlist")
    if c.fetchone()[0] == 0:
        defaults = [
            ("RELIANCE.NS", "Reliance Industries Ltd"),
            ("TCS.NS", "Tata Consultancy Services"),
            ("INFY.NS", "Infosys Limited"),
            ("HDFCBANK.NS", "HDFC Bank Limited"),
            ("AAPL", "Apple Inc.")
        ]
        c.executemany("INSERT OR IGNORE INTO watchlist (ticker, company_name) VALUES (?, ?)", defaults)
    conn.commit()
    conn.close()

def get_watchlist():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT id, ticker, company_name FROM watchlist ORDER BY id DESC").fetchall()
    conn.close()
    return rows

def add_to_watchlist(ticker: str, company_name: str):
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("INSERT INTO watchlist (ticker, company_name) VALUES (?, ?)", (ticker.upper(), company_name))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def remove_from_watchlist(ticker: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM watchlist WHERE ticker = ?", (ticker.upper(),))
    conn.commit()
    conn.close()

def add_alert(ticker: str, condition: str, target_price: float):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO price_alerts (ticker, condition, target_price) VALUES (?, ?, ?)",
        (ticker.upper(), condition, target_price)
    )
    conn.commit()
    conn.close()

def get_alerts():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, ticker, condition, target_price, status FROM price_alerts ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows

def delete_alert(alert_id: int):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM price_alerts WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()

def log_alert_trigger(ticker: str, message: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO alert_logs (ticker, message) VALUES (?, ?)", (ticker, message))
    conn.commit()
    conn.close()

def get_alert_logs():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT ticker, message, triggered_at FROM alert_logs ORDER BY id DESC LIMIT 15").fetchall()
    conn.close()
    return rows
