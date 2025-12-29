# src/api.py
from fastapi import FastAPI, HTTPException
from src.predict import CryptoPredictor
from src.data_loader import CryptoDataLoader
from src.logger import logger
import uvicorn
import pandas as pd

# 1. API App Initialize karo
app = FastAPI(title="Crypto Forecaster API", version="1.0")

# 2. Components Load karo (Server start hote hi Model load ho jayega)
try:
    predictor = CryptoPredictor()
    loader = CryptoDataLoader()
    logger.info("API Server & Model Loaded Successfully!")
except Exception as e:
    logger.error(f"Failed to load model: {e}")
    raise e

# --- Endpoints (URLs) ---

@app.get("/")
def home():
    return {"message": "Crypto AI API is Running! 🚀"}

@app.get("/predict")
def get_prediction():
    """
    Ye endpoint current price aur AI prediction dega.
    """
    try:
        price, prob = predictor.get_live_prediction()
        
        # Logic: > 0.5 is UP, else DOWN
        signal = "UP" if prob > 0.5 else "DOWN"
        confidence = prob if prob > 0.5 else 1 - prob
        
        return {
            "current_price": price,
            "prediction": signal,
            "probability": prob,
            "confidence_score": f"{confidence*100:.2f}%"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
def get_history(period: str = "7d"):
    """
    Graph banane ke liye purana data bhejega.
    """
    try:
        loader.period = period
        df = loader.get_clean_data()
        
        # DataFrame ko JSON mein convert karke bhejna padta hai
        # Hum index (Date) ko string bana rahe hain taaki JSON handle kar sake
        data_json = df.reset_index().to_dict(orient="records")
        return {"data": data_json}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trade/{action}")
def execute_trade(action: str, price: float):
    """
    Action can be 'buy' or 'sell'.
    UI current price bhejega.
    """
    if action == "buy":
        result = trader.buy(price)
    elif action == "sell":
        result = trader.sell(price)
    else:
        return {"status": "error", "message": "Invalid Action"}
    
    return result

@app.get("/wallet")
def get_wallet():
    return trader.get_wallet()

# Server Run Block
if __name__ == "__main__":
    uvicorn.run("src.api:app", host="0.0.0.0", port=8000, reload=True)