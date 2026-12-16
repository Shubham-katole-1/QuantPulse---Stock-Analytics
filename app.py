import streamlit as st
import pandas as pd
from modules.data_fetcher import fetch_stock_data, fetch_multi_stock_data, get_live_price
from modules.indicators import (
    add_technical_indicators, get_technical_verdict,
    plot_stock_chart, plot_3d_market_trajectory, plot_comparison_chart
)
from modules.database import (
    init_db, get_watchlist, add_to_watchlist, remove_from_watchlist,
    add_alert, get_alerts, delete_alert, log_alert_trigger, get_alert_logs
)

st.set_page_config(
    page_title="QuantPulse Pro | Stock Price Tracker",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()

# Premium Fintech CSS Styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: radial-gradient(circle at 12% 10%, #111927 0%, #090D16 55%, #060911 100%);
}

.block-container {
    padding-top: 1.1rem;
    padding-bottom: 2.5rem;
    max-width: 1420px;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D131F 0%, #090D16 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}

/* Top Hero Banner */
.hero-header {
    background: linear-gradient(135deg, rgba(16, 24, 39, 0.92) 0%, rgba(15, 32, 39, 0.85) 50%, rgba(16, 24, 39, 0.92) 100%);
    border: 1px solid rgba(0, 230, 118, 0.22);
    border-radius: 16px;
    padding: 18px 24px;
    margin-bottom: 14px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.hero-title {
    font-size: 1.55rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FFFFFF 0%, #00E676 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.hero-sub {
    color: #9CA3AF;
    font-size: 0.85rem;
    margin-top: 3px;
}
.live-pill {
    background: rgba(0, 230, 118, 0.12);
    border: 1px solid rgba(0, 230, 118, 0.4);
    color: #00E676;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.5px;
}

/* Live Ticker Strip */
.ticker-strip {
    display: flex;
    gap: 12px;
    overflow-x: auto;
    padding: 10px 14px;
    background: rgba(17, 24, 39, 0.75);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    margin-bottom: 18px;
}
.ticker-chip {
    background: rgba(31, 41, 55, 0.65);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 6px 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    white-space: nowrap;
}

/* Custom Glass KPI Cards */
.kpi-card {
    background: linear-gradient(145deg, rgba(22, 30, 46, 0.9), rgba(13, 19, 31, 0.95));
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.kpi-card:hover {
    transform: translateY(-2px);
    border-color: rgba(0, 230, 118, 0.35);
}
.kpi-label {
    color: #9CA3AF;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}
.kpi-value {
    color: #F9FAFB;
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.32rem;
    font-weight: 700;
    margin-top: 4px;
}
.kpi-delta-pos {
    color: #00E676;
    font-size: 0.78rem;
    font-weight: 600;
    margin-top: 2px;
}
.kpi-delta-neg {
    color: #FF4B4B;
    font-size: 0.78rem;
    font-weight: 600;
    margin-top: 2px;
}

/* Modern Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: rgba(17, 24, 39, 0.7);
    padding: 6px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.07);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 18px;
    color: #9CA3AF;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, rgba(0, 230, 118, 0.18), rgba(56, 189, 248, 0.15)) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(0, 230, 118, 0.35) !important;
}
</style>
""", unsafe_allow_html=True)

# Sidebar Controls
with st.sidebar:
    st.markdown("### ⚡ QuantPulse Terminal")
    st.caption("MCA Data Analytics • Equity Intelligence")
    st.divider()

    st.markdown("**🔍 Asset Selection**")
    popular_tickers = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "TATAMOTORS.NS", "SBIN.NS", "AAPL", "MSFT", "TSLA", "NVDA"]
    selected_preset = st.selectbox("Quick Ticker Watch", ["Custom Symbol"] + popular_tickers)

    if selected_preset == "Custom Symbol":
        ticker_input = st.text_input("Yahoo Finance Ticker", value="RELIANCE.NS", help="NSE: .NS | BSE: .BO | US: AAPL").upper().strip()
    else:
        ticker_input = selected_preset

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        period = st.selectbox("Timeframe", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=2)
    with col_s2:
        chart_type = st.selectbox("Chart Type", ["Candlestick", "Line Area"])

    st.divider()
    st.markdown("**📐 Technical Overlays**")
    show_sma = st.toggle("Simple Moving Avg (SMA)", value=True)
    sma_window = st.slider("SMA Window", 5, 100, 20)

    show_ema = st.toggle("Exponential Moving Avg (EMA)", value=True)
    ema_window = st.slider("EMA Window", 5, 100, 50)

    show_rsi = st.toggle("RSI Momentum (14D)", value=True)

    st.divider()
    if st.button("🔄 Sync Live Market Feed", use_container_width=True, type="primary"):
        st.cache_data.clear()
        st.rerun()

# Top Executive Hero Banner
st.markdown(f"""
<div class="hero-header">
    <div>
        <div class="hero-title">QuantPulse — Live Stock Analytics & Alert Engine</div>
        <div class="hero-sub">Real-Time OHLCV Telemetry • Moving Averages • Momentum Indicators • SQLite Persistence</div>
    </div>
    <div class="live-pill">● LIVE FEED • {ticker_input}</div>
</div>
""", unsafe_allow_html=True)

# Live Market Ticker Strip (Watchlist Quick Pulse)
watchlist_rows = get_watchlist()
if watchlist_rows:
    chips_html = '<div class="ticker-strip">'
    for _, wt, _ in watchlist_rows[:6]:
        lp, _, pct = get_live_price(wt)
        if lp is not None:
            color = "#00E676" if pct >= 0 else "#FF4B4B"
            arrow = "▲" if pct >= 0 else "▼"
            chips_html += f'<div class="ticker-chip"><b>{wt}</b> &nbsp;<span>{lp:,.2f}</span> &nbsp;<span style="color:{color};">{arrow} {abs(pct):.2f}%</span></div>'
    chips_html += '</div>'
    st.markdown(chips_html, unsafe_allow_html=True)

# Active Alerts Banner
alerts = get_alerts()
for alert_id, a_ticker, cond, target, status in alerts:
    curr_p, _, _ = get_live_price(a_ticker)
    if curr_p is not None:
        if cond == "ABOVE" and curr_p >= target:
            msg = f"🚨 ALERT TRIGGERED: {a_ticker} crossed ABOVE {target:,.2f} (Live: {curr_p:,.2f})"
            st.error(msg)
            log_alert_trigger(a_ticker, msg)
        elif cond == "BELOW" and curr_p <= target:
            msg = f"🚨 ALERT TRIGGERED: {a_ticker} dropped BELOW {target:,.2f} (Live: {curr_p:,.2f})"
            st.error(msg)
            log_alert_trigger(a_ticker, msg)

# Main Navigation Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Technical Terminal",
    "🌐 3D Market Trajectory",
    "⚖️ Multi-Stock Comparison",
    "⭐ Watchlist Manager",
    "🔔 Price Alert Engine"
])

# TAB 1: Technical Terminal
with tab1:
    with st.spinner(f"Loading market telemetry for {ticker_input}..."):
        df, info = fetch_stock_data(ticker_input, period=period)

    if df is None or df.empty:
        st.warning(f"No data found for `{ticker_input}`. Use `.NS` for NSE (e.g., `INFY.NS`) or `.BO` for BSE.")
    else:
        company_name = info.get("longName", ticker_input) if info else ticker_input
        currency = info.get("currency", "INR" if ticker_input.endswith((".NS", ".BO")) else "USD")
        curr_sym = "₹" if currency == "INR" else "$"

        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest
        price_diff = latest["Close"] - prev["Close"]
        pct_diff = (price_diff / prev["Close"]) * 100 if prev["Close"] != 0 else 0

        df_ind = add_technical_indicators(df, sma_window=sma_window, ema_window=ema_window)
        volatility = df_ind["Daily_Return_%"].std()
        latest_rsi = df_ind["RSI"].iloc[-1]
        verdict, verdict_color, verdict_reasons = get_technical_verdict(df_ind, sma_window, ema_window)

        # Company Title Bar + Quick Watchlist Action + Signal Badge
        c_head1, c_head2, c_head3 = st.columns([3.5, 1.5, 1.2])
        with c_head1:
            st.markdown(f"### {company_name}")
            st.caption(f"Exchange Currency: **{currency}** • Sector: **{info.get('sector', 'Equity') if info else 'Equity'}**")
        with c_head2:
            st.markdown(f"""
            <div style="background:rgba(17,24,39,0.85); border:1px solid {verdict_color}; border-radius:10px; padding:8px 12px; text-align:center;">
                <div style="font-size:0.7rem; color:#9CA3AF; font-weight:600;">TECHNICAL SIGNAL</div>
                <div style="font-size:0.88rem; color:{verdict_color}; font-weight:800;">{verdict}</div>
            </div>
            """, unsafe_allow_html=True)
        with c_head3:
            st.write("")
            if st.button("⭐ Watchlist +", use_container_width=True):
                if add_to_watchlist(ticker_input, company_name):
                    st.toast(f"{ticker_input} added to Watchlist!", icon="✅")
                else:
                    st.toast(f"{ticker_input} already in Watchlist.", icon="ℹ️")

        # 6 Custom HTML Fintech KPI Cards
        delta_cls = "kpi-delta-pos" if price_diff >= 0 else "kpi-delta-neg"
        delta_arrow = "▲" if price_diff >= 0 else "▼"
        rsi_disp = f"{latest_rsi:.1f}" if pd.notna(latest_rsi) else "N/A"
        vol_disp = f"{volatility:.2f}%" if pd.notna(volatility) else "N/A"

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        with k1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Close Price</div>
                <div class="kpi-value">{curr_sym}{latest['Close']:,.2f}</div>
                <div class="{delta_cls}">{delta_arrow} {abs(price_diff):,.2f} ({pct_diff:+.2f}%)</div>
            </div>""", unsafe_allow_html=True)
        with k2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Day High</div>
                <div class="kpi-value">{curr_sym}{latest['High']:,.2f}</div>
                <div class="kpi-delta-pos">Intraday Peak</div>
            </div>""", unsafe_allow_html=True)
        with k3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Day Low</div>
                <div class="kpi-value">{curr_sym}{latest['Low']:,.2f}</div>
                <div class="kpi-delta-neg">Intraday Floor</div>
            </div>""", unsafe_allow_html=True)
        with k4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Traded Volume</div>
                <div class="kpi-value">{latest['Volume']/1e6:.2f}M</div>
                <div style="color:#38BDF8; font-size:0.78rem; font-weight:600;">{int(latest['Volume']):,} shares</div>
            </div>""", unsafe_allow_html=True)
        with k5:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">RSI (14-Day)</div>
                <div class="kpi-value">{rsi_disp}</div>
                <div style="color:#C084FC; font-size:0.78rem; font-weight:600;">Momentum Index</div>
            </div>""", unsafe_allow_html=True)
        with k6:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Daily Volatility</div>
                <div class="kpi-value">{vol_disp}</div>
                <div style="color:#FBBF24; font-size:0.78rem; font-weight:600;">Std Deviation</div>
            </div>""", unsafe_allow_html=True)

        st.write("")

        # 52-Week Range Slider Bar
        if info and info.get("fiftyTwoWeekLow") and info.get("fiftyTwoWeekHigh"):
            low_52 = float(info["fiftyTwoWeekLow"])
            high_52 = float(info["fiftyTwoWeekHigh"])
            if high_52 > low_52:
                pos = min(max((latest["Close"] - low_52) / (high_52 - low_52), 0.0), 1.0)
                st.caption(f"**52-Week Range Position:** `{curr_sym}{low_52:,.2f}` (52W Low) ━━━━━━━━●━━━━━━━━ `{curr_sym}{high_52:,.2f}` (52W High) • **Signal Basis:** {', '.join(verdict_reasons)}")
                st.progress(pos)

        # Main Interactive Chart
        fig = plot_stock_chart(df_ind, ticker_input, chart_type, show_sma, sma_window, show_ema, ema_window, show_rsi)
        st.plotly_chart(fig, use_container_width=True)

        # Fundamentals & Data Export
        col_f, col_d = st.columns([1.2, 1])
        with col_f:
            if info:
                with st.expander("🏢 Company Fundamentals & Valuation Snapshot", expanded=True):
                    f1, f2, f3 = st.columns(3)
                    mkt_cap = info.get("marketCap")
                    f1.metric("Market Cap", f"{mkt_cap/1e9:,.2f}B" if mkt_cap else "N/A")
                    f2.metric("Trailing P/E", f"{info.get('trailingPE'):.2f}" if info.get("trailingPE") else "N/A")
                    f3.metric("Book Value", f"{curr_sym}{info.get('bookValue'):,.2f}" if info.get("bookValue") else "N/A")
                    if info.get("longBusinessSummary"):
                        st.caption(info["longBusinessSummary"][:420] + "...")
        with col_d:
            with st.expander("📄 Historical OHLCV & Indicators Data", expanded=True):
                display_df = df_ind[["Date", "Open", "High", "Low", "Close", "Volume", "RSI"]].sort_values(by="Date", ascending=False).copy()
                display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
                st.dataframe(display_df.head(8), use_container_width=True, hide_index=True)
                csv_data = df_ind.to_csv(index=False).encode("utf-8")
                st.download_button("⬇️ Export Full CSV Dataset", data=csv_data, file_name=f"{ticker_input}_analytics.csv", mime="text/csv", use_container_width=True)

# TAB 2: 3D Market Visualization
with tab2:
    st.subheader("🌐 Interactive 3D Price–Volume–Momentum Trajectory")
    st.caption("Rotate, zoom, and inspect how Close Price, Traded Volume, and RSI Momentum interact across time.")
    if df is not None and not df.empty:
        fig_3d = plot_3d_market_trajectory(df_ind, ticker_input)
        st.plotly_chart(fig_3d, use_container_width=True)
    else:
        st.info("Select a valid stock symbol in the sidebar to render the 3D trajectory.")

# TAB 3: Multi-Stock Comparison
with tab3:
    st.subheader("⚖️ Multi-Stock Relative Return Comparison")
    comp_tickers = st.multiselect(
        "Select 2 to 5 Tickers to Benchmark",
        options=["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "WIPRO.NS", "SBIN.NS", "AAPL", "MSFT", "NVDA", "TSLA"],
        default=["TCS.NS", "INFY.NS", "RELIANCE.NS"]
    )
    if len(comp_tickers) >= 2:
        comp_df = fetch_multi_stock_data(comp_tickers, period=period)
        if not comp_df.empty:
            st.plotly_chart(plot_comparison_chart(comp_df), use_container_width=True)
            summary_perf = pd.DataFrame({
                "Ticker": comp_df.columns,
                f"Net Return ({period}) %": [round(comp_df[c].dropna().iloc[-1], 2) for c in comp_df.columns]
            }).sort_values(by=f"Net Return ({period}) %", ascending=False)
            st.dataframe(summary_perf, use_container_width=True, hide_index=True)
    else:
        st.info("Select at least 2 stocks to compare.")

# TAB 4: Watchlist Manager
with tab4:
    st.subheader("⭐ SQLite Personal Watchlist")
    c1, c2, c3 = st.columns([2, 3, 1])
    with c1:
        new_w_ticker = st.text_input("Stock Symbol", placeholder="e.g., WIPRO.NS").upper().strip()
    with c2:
        new_w_name = st.text_input("Company Name", placeholder="e.g., Wipro Limited").strip()
    with c3:
        st.write("")
        st.write("")
        if st.button("➕ Add", type="primary", use_container_width=True):
            if new_w_ticker:
                if add_to_watchlist(new_w_ticker, new_w_name if new_w_name else new_w_ticker):
                    st.success(f"{new_w_ticker} added!")
                    st.rerun()
                else:
                    st.warning("Already in watchlist.")

    st.divider()
    watchlist_rows = get_watchlist()
    if watchlist_rows:
        w_data = []
        for _, w_tick, w_comp in watchlist_rows:
            lp, chg, pct = get_live_price(w_tick)
            w_data.append({
                "Ticker": w_tick,
                "Company": w_comp,
                "Live Price": f"{lp:,.2f}" if lp is not None else "N/A",
                "Change": f"{chg:+.2f}" if chg is not None else "N/A",
                "% Change": f"{pct:+.2f}%" if pct is not None else "N/A"
            })
        st.dataframe(pd.DataFrame(w_data), use_container_width=True, hide_index=True)

        col_rm1, col_rm2 = st.columns([3, 1])
        with col_rm1:
            del_tick = st.selectbox("Select ticker to remove", [r[1] for r in watchlist_rows], label_visibility="collapsed")
        with col_rm2:
            if st.button("🗑️ Remove Ticker", use_container_width=True):
                remove_from_watchlist(del_tick)
                st.rerun()

# TAB 5: Price Alert Rules Engine
with tab5:
    st.subheader("🔔 Automated Price Alert Rules Engine")
    ac1, ac2, ac3, ac4 = st.columns([2, 2, 2, 1])
    with ac1:
        alert_ticker = st.text_input("Ticker", value=ticker_input).upper().strip()
    with ac2:
        alert_cond = st.selectbox("Trigger Condition", ["ABOVE", "BELOW"])
    with ac3:
        alert_price = st.number_input("Target Price", min_value=0.01, value=1500.00, step=10.0)
    with ac4:
        st.write("")
        st.write("")
        if st.button("Create Rule", type="primary", use_container_width=True):
            if alert_ticker and alert_price > 0:
                add_alert(alert_ticker, alert_cond, alert_price)
                st.success("Alert rule saved!")
                st.rerun()

    st.divider()
    current_alerts = get_alerts()
    if current_alerts:
        for aid, atick, acond, atarget, astatus in current_alerts:
            live_p, _, _ = get_live_price(atick)
            is_hit = (live_p is not None) and (
                (acond == "ABOVE" and live_p >= atarget) or (acond == "BELOW" and live_p <= atarget)
            )
            col_a, col_b, col_c = st.columns([4, 2, 1])
            with col_a:
                badge = "🔴 TRIGGERED" if is_hit else "🟢 MONITORING"
                st.markdown(f"**{atick}** — Alert when **{acond} {atarget:,.2f}** | Live Price: `{live_p if live_p else 'N/A'}`")
            with col_b:
                st.markdown(f"Status: **{badge}**")
            with col_c:
                if st.button("Delete", key=f"del_alert_{aid}"):
                    delete_alert(aid)
                    st.rerun()
    else:
        st.info("No active alert rules configured.")

    st.divider()
    st.markdown("#### 📜 Alert Trigger Audit Log")
    logs = get_alert_logs()
    if logs:
        st.dataframe(pd.DataFrame(logs, columns=["Ticker", "Trigger Event", "Timestamp"]), use_container_width=True, hide_index=True)
    else:
        st.caption("No alerts triggered yet.")
