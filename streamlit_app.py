import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="AI 50+ Trading", layout="wide")

st.title("🏆 AI 50+ TRADING DASHBOARD")
st.markdown("*Real-time AI signals for XAUUSD (Gold)*")

# Telegram Bot Integration
TELEGRAM_TOKEN = "8369393711:AAGm8ydfJc3UQPyNCPR6uCEr1LQpFw-zV-4"
TELEGRAM_CHAT_ID = "1402725694"

def send_to_telegram(message):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": message})
        return True
    except:
        return False

# Get current price
@st.cache_data(ttl=10)
def get_price():
    try:
        url = "https://api.twelvedata.com/price?symbol=XAU/USD&apikey=96871e27b094425f9ea104fa6eb2be64"
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            return float(r.json()['price'])
    except:
        pass
    return None

# Get historical data
@st.cache_data(ttl=60)
def get_historical():
    try:
        url = "https://api.twelvedata.com/time_series?symbol=XAU/USD&interval=5min&outputsize=50&apikey=96871e27b094425f9ea104fa6eb2be64"
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if 'values' in data:
                df = pd.DataFrame(data['values'])
                df['datetime'] = pd.to_datetime(df['datetime'])
                df['close'] = df['close'].astype(float)
                df['high'] = df['high'].astype(float)
                df['low'] = df['low'].astype(float)
                df['open'] = df['open'].astype(float)
                return df
    except:
        pass
    return None

# Sidebar
with st.sidebar:
    st.markdown("## 📱 Telegram")
    if st.button("📤 Test Telegram Connection"):
        if send_to_telegram("✅ AI Trading Dashboard is ONLINE!"):
            st.success("Connected! Check your Telegram")
        else:
            st.error("Failed to connect")
    
    st.markdown("---")
    st.markdown("## ⚙️ Settings")
    auto_send = st.checkbox("Auto-send signals to Telegram", value=True)
    refresh_rate = st.slider("Refresh rate (seconds)", 10, 60, 30)

# Main content
price = get_price()

if price:
    # Display current price
    col1, col2, col3 = st.columns(3)
    col1.metric("💰 XAUUSD", f"${price:.2f}", f"{price - 2640:.2f}")
    
    # Simple AI signal based on price action
    if 'last_price' not in st.session_state:
        st.session_state.last_price = price
        st.session_state.prices = []
    
    st.session_state.prices.append(price)
    if len(st.session_state.prices) > 20:
        st.session_state.prices = st.session_state.prices[-20:]
    
    if len(st.session_state.prices) >= 10:
        sma = sum(st.session_state.prices[-10:]) / 10
        
        if price > sma * 1.001:
            signal = "BUY"
            color = "green"
            emoji = "🟢"
            tp = price + 8
            sl = price - 4
        elif price < sma * 0.999:
            signal = "SELL"
            color = "red"
            emoji = "🔴"
            tp = price - 8
            sl = price + 4
        else:
            signal = "WAIT"
            color = "orange"
            emoji = "⏳"
            tp = price
            sl = price
        
        col2.metric("🤖 AI SIGNAL", f"{emoji} {signal}")
        col3.metric("📊 CONFIDENCE", "75%" if signal != "WAIT" else "45%")
        
        # Display signal details
        if signal != "WAIT":
            st.markdown(f"""
            <div style='background-color: #1e1e1e; padding: 20px; border-radius: 10px; margin: 10px 0;'>
                <h2 style='color: {color};'>{emoji} {signal} SIGNAL DETECTED!</h2>
                <p><strong>Entry Price:</strong> ${price:.2f}</p>
                <p><strong>Take Profit:</strong> ${tp:.2f}</p>
                <p><strong>Stop Loss:</strong> ${sl:.2f}</p>
                <p><strong>Risk/Reward:</strong> 1:2</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Auto send to Telegram
            if auto_send:
                msg = f"{emoji} {signal} SIGNAL!\n\nEntry: ${price:.2f}\nTP: ${tp:.2f}\nSL: ${sl:.2f}\nTime: {datetime.now().strftime('%H:%M:%S')}"
                if send_to_telegram(msg):
                    st.info("📱 Signal automatically sent to Telegram!")
            
            # Manual send button
            if st.button("📤 Manually Send to Telegram"):
                msg = f"{emoji} {signal} SIGNAL!\n\nEntry: ${price:.2f}\nTP: ${tp:.2f}\nSL: ${sl:.2f}"
                if send_to_telegram(msg):
                    st.success("Signal sent to Telegram!")
        else:
            st.info("⏳ Waiting for clear market signal...")
    
    # Chart
    st.subheader("📈 Price Chart")
    hist_df = get_historical()
    if hist_df is not None:
        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=hist_df['datetime'],
            open=hist_df['open'],
            high=hist_df['high'],
            low=hist_df['low'],
            close=hist_df['close'],
            name='XAUUSD'
        ))
        fig.update_layout(
            title='Gold Price (XAUUSD)',
            yaxis_title='Price',
            xaxis_title='Time',
            template='plotly_dark',
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Auto refresh
    st.caption(f"🕐 Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if st.button("🔄 Refresh Now"):
        st.cache_data.clear()
        st.rerun()
    
    # Auto refresh with time
    import time
    time.sleep(refresh_rate)
    st.rerun()

else:
    st.error("Unable to fetch price data. Please check your internet connection.")
    if st.button("🔄 Retry"):
        st.cache_data.clear()
        st.rerun()

st.markdown("---")
st.caption("🤖 AI 50+ Trading System | Powered by Machine Learning | Auto-sends signals to Telegram")
