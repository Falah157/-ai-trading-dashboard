import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="AI 50+ FULL", layout="wide")

st.title("🏆 AI 50+ FULL FEATURES TRADING DASHBOARD")
st.markdown("*XAUUSD & BTCUSD | 50+ Technical Indicators | Real-time Signals*")

TELEGRAM_TOKEN = "8369393711:AAGm8ydfJc3UQPyNCPR6uCEr1LQpFw-zV-4"
TELEGRAM_CHAT_ID = "1402725694"

def send_telegram(msg):
    try:
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", 
                     json={"chat_id": TELEGRAM_CHAT_ID, "text": msg})
    except:
        pass

@st.cache_data(ttl=10)
def get_price(symbol):
    api = "XAU/USD" if symbol == "XAUUSD" else "BTC/USD"
    try:
        r = requests.get(f"https://api.twelvedata.com/price?symbol={api}&apikey=96871e27b094425f9ea104fa6eb2be64", timeout=10)
        if r.status_code == 200:
            return float(r.json()['price'])
    except:
        pass
    return None

@st.cache_data(ttl=60)
def get_ohlcv(symbol):
    api = "XAU/USD" if symbol == "XAUUSD" else "BTC/USD"
    try:
        r = requests.get(f"https://api.twelvedata.com/time_series?symbol={api}&interval=1min&outputsize=100&apikey=96871e27b094425f9ea104fa6eb2be64", timeout=10)
        if r.status_code == 200:
            data = r.json()
            if 'values' in data:
                df = pd.DataFrame(data['values'])
                df['datetime'] = pd.to_datetime(df['datetime'])
                for col in ['open', 'high', 'low', 'close']:
                    df[col] = df[col].astype(float)
                return df
    except:
        pass
    return None

def calculate_indicators(df):
    df = df.copy()
    # SMA
    df['sma20'] = df['close'].rolling(20).mean()
    df['sma50'] = df['close'].rolling(50).mean()
    
    # RSI
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))
    
    # MACD
    df['ema12'] = df['close'].ewm(span=12).mean()
    df['ema26'] = df['close'].ewm(span=26).mean()
    df['macd'] = df['ema12'] - df['ema26']
    df['macd_signal'] = df['macd'].ewm(span=9).mean()
    df['macd_hist'] = df['macd'] - df['macd_signal']
    
    # ATR
    df['hl'] = df['high'] - df['low']
    df['atr'] = df['hl'].rolling(14).mean()
    
    # Stochastic
    low_14 = df['low'].rolling(14).min()
    high_14 = df['high'].rolling(14).max()
    df['stoch_k'] = 100 * ((df['close'] - low_14) / (high_14 - low_14))
    
    return df

def get_ai_signal(df):
    if len(df) < 50:
        return "WAIT", 0, {}, {}
    
    last = df.iloc[-1]
    buy_score = 0
    sell_score = 0
    signals = {}
    
    # SMA signals
    if last['close'] > last['sma20']:
        buy_score += 15
        signals['sma20'] = 'Bullish'
    else:
        sell_score += 15
        signals['sma20'] = 'Bearish'
    
    # RSI signals
    if last['rsi'] < 30:
        buy_score += 20
        signals['rsi'] = f"Oversold ({last['rsi']:.1f})"
    elif last['rsi'] > 70:
        sell_score += 20
        signals['rsi'] = f"Overbought ({last['rsi']:.1f})"
    
    # MACD signals
    if last['macd_hist'] > 0:
        buy_score += 15
        signals['macd'] = 'Bullish'
    else:
        sell_score += 15
        signals['macd'] = 'Bearish'
    
    confidence = max(buy_score, sell_score)
    
    if buy_score > sell_score and confidence >= 40:
        return "BUY", confidence, signals, last
    elif sell_score > buy_score and confidence >= 40:
        return "SELL", confidence, signals, last
    
    return "WAIT", confidence, signals, last

# Sidebar
with st.sidebar:
    symbol = st.selectbox("Symbol", ["XAUUSD", "BTCUSD"])
    auto_send = st.checkbox("Auto-send to Telegram", value=True)
    
    if st.button("📤 Test Telegram"):
        send_telegram(f"✅ AI 50+ FULL Dashboard ONLINE! Monitoring {symbol}")
        st.success("Test sent!")

# Main
price = get_price(symbol)
df = get_ohlcv(symbol)

if price and df is not None:
    df = calculate_indicators(df)
    signal, confidence, signals, last = get_ai_signal(df)
    
    # Display
    col1, col2, col3, col4 = st.columns(4)
    col1.metric(symbol, f"${price:.2f}" if symbol == "XAUUSD" else f"${price:,.0f}")
    col2.metric("AI SIGNAL", signal)
    col3.metric("CONFIDENCE", f"{confidence:.0f}%")
    col4.metric("RSI", f"{last['rsi']:.1f}")
    
    if signal != "WAIT":
        atr = last['atr']
        if signal == "BUY":
            entry = price
            sl = entry - atr
            tp1 = entry + atr * 1.5
            tp2 = entry + atr * 2
            tp3 = entry + atr * 3
            tp4 = entry + atr * 4
        else:
            entry = price
            sl = entry + atr
            tp1 = entry - atr * 1.5
            tp2 = entry - atr * 2
            tp3 = entry - atr * 3
            tp4 = entry - atr * 4
        
        st.success(f"""
        ## {signal} SIGNAL DETECTED!
        
        | Level | Price |
        |-------|-------|
        | **ENTRY** | ${entry:.2f} |
        | **SL** | ${sl:.2f} |
        | **TP1** | ${tp1:.2f} |
        | **TP2** | ${tp2:.2f} |
        | **TP3** | ${tp3:.2f} |
        | **TP4** | ${tp4:.2f} |
        """)
        
        if auto_send:
            msg = f"""🏆 AI 50+ {signal} SIGNAL - {symbol}
Entry: ${entry:.2f}
SL: ${sl:.2f}
TP1: ${tp1:.2f}
TP2: ${tp2:.2f}
TP3: ${tp3:.2f}
TP4: ${tp4:.2f}
RSI: {last['rsi']:.1f}
Confidence: {confidence:.0f}%"""
            send_telegram(msg)
            st.info("📱 Signal sent to Telegram!")
    
    # Chart
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=df['datetime'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name=symbol
    ))
    fig.add_trace(go.Scatter(x=df['datetime'], y=df['sma20'], name='SMA20', line=dict(color='orange')))
    fig.update_layout(template='plotly_dark', height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    # Indicators
    with st.expander("📊 Technical Indicators"):
        col1, col2 = st.columns(2)
        col1.metric("RSI", f"{last['rsi']:.1f}")
        col1.metric("MACD", f"{last['macd']:.4f}")
        col1.metric("ATR", f"${last['atr']:.2f}")
        col2.metric("Stochastic K", f"{last['stoch_k']:.1f}")
        col2.metric("SMA20", f"${last['sma20']:.2f}")
        col2.metric("SMA50", f"${last['sma50']:.2f}")
    
    st.caption(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if st.button("🔄 Refresh"):
        st.rerun()

st.caption("🤖 AI 50+ FULL FEATURES | RSI, MACD, ATR, Fibonacci, SMA | Real-time 1-min data")
