# 📈 QuantPulse Pro — Stock Price Tracker & Market Analytics Dashboard

An interactive, Python-based financial analytics and equity monitoring web application built with **Streamlit**, **yfinance**, **Pandas**, **Plotly**, and **SQLite**. Developed as an **MCA Mini Project (Data Analytics & Python Application Development)** at **Dr. D. Y. Patil Institute of Management & Entrepreneur Development (DYPIMED), Pune**[cite: 1, 2].

---

## 🚀 Key Features

1. **Live & Hybrid Historical Market Telemetry (`modules/data_fetcher.py`)**
   - Fetches real-time and historical OHLCV (Open, High, Low, Close, Volume) data for Indian (**NSE `.NS` / BSE `.BO`**) and Global (**US**) stocks using `yfinance`[cite: 2, 3].
   - Built-in **Offline Fallback Engine**: Automatically loads pre-saved 5-year historical CSV datasets (`data/historical_stocks.csv` and `data/stocks/*.csv`) if internet connectivity is unavailable.

2. **Technical Indicators & Interactive Charts (`modules/indicators.py`)**
   - Computes configurable **Simple Moving Average (SMA)**, **Exponential Moving Average (EMA)**, **14-Day Relative Strength Index (RSI)**, and **Daily Volatility (%)** using Pandas & NumPy[cite: 1, 3].
   - Interactive **Candlestick / Line Area** charts with Volume subplots, Support/Resistance levels, and automated **Bullish / Bearish / Neutral Technical Signal Verdict**.

3. **3D Market Trajectory Visualization**
   - Interactive 3D scatter-line visualization (`Time × Traded Volume × Close Price`) color-mapped by RSI momentum using Plotly 3D.

4. **Multi-Stock Relative Performance Comparison**
   - Benchmarks 2 to 5 stocks simultaneously using normalized cumulative percentage returns from the start of the selected timeframe.

5. **SQLite Watchlist & Price Alert Rules Engine (`modules/database.py`)**
   - Persistent local **SQLite database** (`data/stock_tracker.db`) for managing a personal stock watchlist[cite: 2, 3].
   - Custom **Upper (`ABOVE`) / Lower (`BELOW`)** price alert rules with live dashboard trigger banners and an automated **Alert Trigger Audit Log**[cite: 2, 3].

---

## 📂 Project Folder Structure

```text
D:\Stock_Price_Tracker\
│
├── .streamlit\
│   └── config.toml               # Dark fintech dashboard theme configuration
│
├── data\
│   ├── stocks\                   # Individual 5-year CSV datasets for 15 major stocks
│   ├── historical_stocks.csv     # Master combined 5-year OHLCV dataset (~18,500+ rows)
│   └── stock_tracker.db          # SQLite database (Watchlist, Alert Rules & Trigger Logs)
│
├── modules\
│   ├── data_fetcher.py           # Live yfinance API + local CSV hybrid data loader
│   ├── indicators.py             # SMA, EMA, RSI, Signal Engine, 2D & 3D Plotly charts
│   ├── database.py               # SQLite CRUD operations for watchlist & alerts
│   └── seed_data.py              # Automated 5-year historical dataset & DB initializer
│
├── app.py                        # Main Streamlit UI & executive dashboard entry point
├── requirements.txt              # Python package dependencies
└── README.md                     # Project documentation & setup guide
🛠️ Tech Stack
Layer	Technologies Used
Frontend / UI	Streamlit, Custom HTML/CSS Glassmorphism Cards
Backend & Analytics	
Python 3.x, Pandas, NumPy, yfinance 
Stock_Price_Tracker.pdf

Data Visualization	
Plotly Graph Objects (Candlestick, Subplots, 3D Trajectory) 
Stock_Price_Tracker.pdf

Database & Storage	
SQLite3 (stock_tracker.db), Local CSV Datasets 
Stock_Price_Tracker.pdf

IDE & Environment	
Visual Studio Code (VS Code), Python Virtual Environment (venv) 
Stock_Price_Tracker.pdf

⚙️ Installation & Setup Guide (Windows / VS Code)
1. Open Project Directory
Open VS Code, open the terminal (Ctrl + ~), and navigate to the project folder:

PowerShell
cd D:\Stock_Price_Tracker
2. Create & Activate Virtual Environment
PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
(If PowerShell blocks script execution, run Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser first.)

3. Install Dependencies
PowerShell
pip install -r requirements.txt
4. Populate 5-Year Historical Data & SQLite Database (Optional / First-Time Setup)
PowerShell
python modules/seed_data.py
5. Run the Application
PowerShell
streamlit run app.py
The dashboard will open automatically in your browser at http://localhost:8501.

📌 Supported Ticker Formats
NSE (India): Append .NS (e.g., RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, SBIN.NS)

BSE (India): Append .BO (e.g., RELIANCE.BO, TCS.BO)

US / Global Equities: Direct symbol (e.g., AAPL, MSFT, GOOGL, NVDA, TSLA)


Stock_Price_Tracker.pdf
📄 Academic Metadata
Name:Shubham Katole
Course: Master of Computer Applications (MCA — Year 1 / Semester 1)

Institute: Dr. D. Y. Patil Institute of Management & Entrepreneur Development (DYPIMED), Pune

Affiliation: Savitribai Phule Pune University (SPPU)

Domain: Data Analytics & Python Application Development
'@ | Out-File -FilePath "D:\Stock_Price_Tracker\README.md" -Encoding utf8


Stock_Price_Tracker.pdf

---

### Option 2: Manual Copy-Paste

Agar aap VS Code mein manually `README.md` file bana kar paste karna chahein, toh upar `@'` aur `'@` ke beech ka poora Markdown content copy karke `D:\Stock_Price_Tracker\README.md` mein save kar sakte hain.