import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def add_technical_indicators(df: pd.DataFrame, sma_window: int = 20, ema_window: int = 50, rsi_window: int = 14) -> pd.DataFrame:
    df = df.copy()
    df[f"SMA_{sma_window}"] = df["Close"].rolling(window=sma_window).mean()
    df[f"EMA_{ema_window}"] = df["Close"].ewm(span=ema_window, adjust=False).mean()

    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=rsi_window - 1, min_periods=rsi_window).mean()
    avg_loss = loss.ewm(com=rsi_window - 1, min_periods=rsi_window).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    df["Daily_Return_%"] = df["Close"].pct_change() * 100
    df["Rolling_Vol_%"] = df["Daily_Return_%"].rolling(window=10).std().fillna(0)
    return df

def get_technical_verdict(df: pd.DataFrame, sma_w: int, ema_w: int):
    latest = df.iloc[-1]
    close = latest["Close"]
    sma_val = latest.get(f"SMA_{sma_w}", np.nan)
    ema_val = latest.get(f"EMA_{ema_w}", np.nan)
    rsi_val = latest.get("RSI", np.nan)

    score = 0
    reasons = []
    if pd.notna(sma_val):
        if close > sma_val:
            score += 1
            reasons.append(f"Price above SMA({sma_w})")
        else:
            score -= 1
            reasons.append(f"Price below SMA({sma_w})")
    if pd.notna(ema_val):
        if close > ema_val:
            score += 1
            reasons.append(f"Price above EMA({ema_w})")
        else:
            score -= 1
            reasons.append(f"Price below EMA({ema_w})")
    if pd.notna(rsi_val):
        if rsi_val > 70:
            score -= 1
            reasons.append(f"RSI Overbought ({rsi_val:.1f})")
        elif rsi_val < 30:
            score += 1
            reasons.append(f"RSI Oversold ({rsi_val:.1f})")
        else:
            reasons.append(f"RSI Neutral ({rsi_val:.1f})")

    if score >= 2:
        return "STRONG BULLISH", "#00E676", reasons
    elif score == 1:
        return "MODERATELY BULLISH", "#00D4AA", reasons
    elif score == 0:
        return "NEUTRAL / CONSOLIDATING", "#F59E0B", reasons
    elif score == -1:
        return "MODERATELY BEARISH", "#FB7185", reasons
    else:
        return "STRONG BEARISH", "#FF4B4B", reasons

def plot_stock_chart(df: pd.DataFrame, ticker: str, chart_type: str, show_sma: bool, sma_w: int, show_ema: bool, ema_w: int, show_rsi: bool = True):
    rows = 3 if show_rsi else 2
    row_heights = [0.58, 0.21, 0.21] if show_rsi else [0.74, 0.26]

    fig = make_subplots(
        rows=rows, cols=1, shared_xaxes=True,
        vertical_spacing=0.04, row_heights=row_heights
    )

    if chart_type == "Candlestick":
        fig.add_trace(
            go.Candlestick(
                x=df["Date"], open=df["Open"], high=df["High"],
                low=df["Low"], close=df["Close"], name="OHLC",
                increasing_line_color="#00E676", increasing_fillcolor="rgba(0,230,118,0.8)",
                decreasing_line_color="#FF4B4B", decreasing_fillcolor="rgba(255,75,75,0.8)"
            ), row=1, col=1
        )
    else:
        fig.add_trace(
            go.Scatter(
                x=df["Date"], y=df["Close"], mode="lines",
                name="Close Price", line=dict(color="#00E676", width=2.8),
                fill="tozeroy", fillcolor="rgba(0, 230, 118, 0.10)"
            ), row=1, col=1
        )

    if show_sma and f"SMA_{sma_w}" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["Date"], y=df[f"SMA_{sma_w}"], mode="lines",
                name=f"SMA ({sma_w})", line=dict(color="#FBBF24", width=2)
            ), row=1, col=1
        )

    if show_ema and f"EMA_{ema_w}" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["Date"], y=df[f"EMA_{ema_w}"], mode="lines",
                name=f"EMA ({ema_w})", line=dict(color="#38BDF8", width=2, dash="dot")
            ), row=1, col=1
        )

    period_high = df["High"].max()
    period_low = df["Low"].min()
    fig.add_hline(y=period_high, line_dash="dash", line_color="rgba(0,230,118,0.45)", annotation_text=f"Resistance: {period_high:,.2f}", row=1, col=1)
    fig.add_hline(y=period_low, line_dash="dash", line_color="rgba(255,75,75,0.45)", annotation_text=f"Support: {period_low:,.2f}", row=1, col=1)

    colors = ["rgba(0,230,118,0.75)" if c >= o else "rgba(255,75,75,0.75)" for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(
        go.Bar(x=df["Date"], y=df["Volume"], name="Volume", marker_color=colors),
        row=2, col=1
    )
    fig.update_yaxes(title_text="Volume", gridcolor="rgba(255,255,255,0.05)", row=2, col=1)

    if show_rsi and "RSI" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["Date"], y=df["RSI"], mode="lines",
                name="RSI (14)", line=dict(color="#C084FC", width=2)
            ), row=3, col=1
        )
        fig.add_hrect(y0=70, y1=100, fillcolor="rgba(255,75,75,0.08)", line_width=0, row=3, col=1)
        fig.add_hrect(y0=0, y1=30, fillcolor="rgba(0,230,118,0.08)", line_width=0, row=3, col=1)
        fig.add_hline(y=70, line_dash="dot", line_color="#FF4B4B", row=3, col=1)
        fig.add_hline(y=30, line_dash="dot", line_color="#00E676", row=3, col=1)
        fig.update_yaxes(title_text="RSI", range=[0, 100], gridcolor="rgba(255,255,255,0.05)", row=3, col=1)

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,24,39,0.55)",
        font=dict(color="#E5E7EB", family="Inter, sans-serif"),
        xaxis_rangeslider_visible=False,
        height=650 if show_rsi else 530,
        margin=dict(l=15, r=15, t=35, b=15),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, bgcolor="rgba(0,0,0,0)"),
        hovermode="x unified"
    )
    fig.update_yaxes(title_text="Price", gridcolor="rgba(255,255,255,0.06)", row=1, col=1)
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.04)")
    return fig

def plot_3d_market_trajectory(df: pd.DataFrame, ticker: str):
    fig = go.Figure(data=[
        go.Scatter3d(
            x=df["Date"],
            y=df["Volume"] / 1e6,
            z=df["Close"],
            mode="lines+markers",
            marker=dict(
                size=4.5,
                color=df["RSI"].fillna(50),
                colorscale="Viridis",
                colorbar=dict(title="RSI"),
                opacity=0.9
            ),
            line=dict(color="#00E676", width=4),
            text=[f"Date: {d.strftime('%Y-%m-%d')}<br>Close: {c:,.2f}<br>Vol: {v/1e6:.2f}M"
                  for d, c, v in zip(df["Date"], df["Close"], df["Volume"])],
            hoverinfo="text"
        )
    ])
    fig.update_layout(
        title=f"{ticker.upper()} — 3D Market Trajectory (Time × Volume × Close Price)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E5E7EB"),
        height=580,
        margin=dict(l=0, r=0, t=45, b=0),
        scene=dict(
            xaxis=dict(title="Timeline", backgroundcolor="rgba(17,24,39,0.7)", gridcolor="rgba(255,255,255,0.08)"),
            yaxis=dict(title="Volume (Millions)", backgroundcolor="rgba(17,24,39,0.7)", gridcolor="rgba(255,255,255,0.08)"),
            zaxis=dict(title="Close Price", backgroundcolor="rgba(17,24,39,0.7)", gridcolor="rgba(255,255,255,0.08)"),
        )
    )
    return fig

def plot_comparison_chart(comp_df: pd.DataFrame):
    fig = go.Figure()
    palette = ["#00E676", "#38BDF8", "#FBBF24", "#C084FC", "#FB7185"]
    for idx, col in enumerate(comp_df.columns):
        fig.add_trace(
            go.Scatter(
                x=comp_df.index, y=comp_df[col], mode="lines",
                name=col, line=dict(width=2.6, color=palette[idx % len(palette)])
            )
        )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.25)")
    fig.update_layout(
        title="Multi-Stock Relative Performance (% Return from Period Start)",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,24,39,0.55)",
        font=dict(color="#E5E7EB"),
        height=500,
        margin=dict(l=15, r=15, t=45, b=15),
        yaxis_title="Cumulative Return (%)",
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.04)"),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    return fig
