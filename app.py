# app.py (Updated for FastAPI)
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import requests  # <--- Ab hum Request bhejenge
import time

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Crypto AI Forecaster", page_icon="📈", layout="wide")

st.markdown("""
<style>
    .metric-card { background-color: #1E1E1E; padding: 20px; border-radius: 10px; border: 1px solid #333; }
</style>
""", unsafe_allow_html=True)

st.title("⚡ Bitcoin AI Forecaster (Microservice Architecture)")

# --- Sidebar ---
refresh_rate = st.sidebar.slider("Refresh Rate", 30, 300, 60)
st.sidebar.success("Connected to FastAPI Backend 🟢")

# --- Main Logic ---
def get_api_data():
    try:
        # 1. Prediction lao
        pred_response = requests.get(f"{API_URL}/predict")
        pred_data = pred_response.json()
        
        # 2. Graph Data lao
        hist_response = requests.get(f"{API_URL}/history")
        hist_data = hist_response.json()['data']
        df = pd.DataFrame(hist_data)
        
        return pred_data, df
        
    except Exception as e:
        st.error(f"Cannot connect to API. Is 'src/api.py' running? Error: {e}")
        return None, None

# --- UI Render ---
data, df = get_api_data()

if data and df is not None:
    price = data['current_price']
    signal = data['prediction']
    conf = data['confidence_score']
    
    # Top Metrics
    c1, c2 = st.columns(2)
    c1.metric("💰 Live Price", f"${price:,.2f}")
    
    color = "green" if signal == "UP" else "red"
    c2.markdown(f"""
    <div class="metric-card">
        <h3 style="color: {color}; margin:0;">{signal}</h3>
        <p>Confidence: {conf}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Chart
    # --- Chart Section (Updated) ---
    st.markdown("---")
    
    # Bug Fix: Check karo column ka naam 'Date' hai ya 'Datetime'
    date_col = 'Date'
    if 'Datetime' in df.columns:
        date_col = 'Datetime'
    elif 'index' in df.columns:
        date_col = 'index'
    
    # Ab Graph banao sahi column name ke sath
    fig = go.Figure(data=[go.Candlestick(
        x=df[date_col],  # <--- Yahan humne variable use kiya
        open=df['Open'], 
        high=df['High'],
        low=df['Low'], 
        close=df['Close']
    )])
    
    fig.update_layout(template="plotly_dark", height=500, title="Live Market Data via API")
    st.plotly_chart(fig, use_container_width=True)

# app.py mein jahan metrics khtm hote hain, wahan ye add kar:

st.markdown("### 💼 Manual Trading Desk")

# 1. Wallet Data lao
# app.py mein "Manual Trading Desk" ke neeche wala hissa:

st.markdown("### 💼 Manual Trading Desk")

try:
    wallet_res = requests.get(f"{API_URL}/wallet")
    
    # --- Debugging Block (Ye batayega kya galti hai) ---
    if wallet_res.status_code != 200:
        st.error(f"⚠️ Server Error: Status Code {wallet_res.status_code}")
        st.write("Kya tune 'src/api.py' save kiya? Kya server restart kiya?")
    # ---------------------------------------------------

    if wallet_res.status_code == 200:
        wallet = wallet_res.json()
        
        # ... (Baaki wahi code jo pehle diya tha: Metric, Buttons etc.) ...
        # (Sirf check karne ke liye ki data aaya ya nahi, ye line uncomment kar)
        # st.write(wallet) 

        w1, w2, w3 = st.columns(3)
        w1.metric("💵 Cash Balance", f"${wallet['balance']:,.2f}")
        w2.metric("🪙 BTC Held", f"{wallet['crypto_held']:.6f}")
        
        nw_delta = wallet['net_worth'] - 10000
        w3.metric("💰 Net Worth", f"${wallet['net_worth']:,.2f}", f"{nw_delta:,.2f}")

        b1, b2 = st.columns(2)
        
        if b1.button("🟢 BUY BTC", use_container_width=True):
            requests.post(f"{API_URL}/trade/buy", params={"price": price})
            time.sleep(0.5)
            st.rerun()

        if b2.button("🔴 SELL BTC", use_container_width=True):
            requests.post(f"{API_URL}/trade/sell", params={"price": price})
            time.sleep(0.5)
            st.rerun()
            
        if wallet['history']:
            with st.expander("📜 Trade History"):
                st.dataframe(pd.DataFrame(wallet['history']), use_container_width=True)

except Exception as e:
    st.error(f"Connection Failed: {e}")


# Auto Refresh
time.sleep(refresh_rate)
st.rerun()