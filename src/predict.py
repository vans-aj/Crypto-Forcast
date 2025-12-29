# src/predict.py
import torch
import joblib
import numpy as np
import pandas as pd
from src.config import config
from src.logger import logger
from src.model import CryptoLSTM
from src.data_loader import CryptoDataLoader

class CryptoPredictor:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading model on {self.device}...")
        
        # 1. Load Model Architecture
        self.model = CryptoLSTM().to(self.device)
        
        # 2. Load Trained Weights
        try:
            self.model.load_state_dict(torch.load(config.MODEL_PATH, map_location=self.device))
            self.model.eval() # Imp: Set model to Evaluation mode (No training)
            logger.info("Model weights loaded successfully.")
        except FileNotFoundError:
            logger.error("Model file not found! Please run train.py first.")
            raise

        # 3. Load Scaler
        try:
            self.scaler = joblib.load(config.SCALER_PATH)
            logger.info("Scaler loaded successfully.")
        except FileNotFoundError:
            logger.error("Scaler file not found!")
            raise

    def get_live_prediction(self):
        """
        Ye function UI call karega.
        Returns: current_price, prediction_probability (0-1)
        """
        logger.info("Fetching live data for prediction...")
        loader = CryptoDataLoader()
        
        # Humein sirf last ke kuch ghante chahiye, par indicators ke liye thoda buffer lete hain
        # Overriding period to '7d' to be safe (ensure enough rows for 60 sequence)
        loader.period = "7d" 
        df = loader.get_clean_data()
        
        current_price = df['Close'].iloc[-1]
        
        # Data Preparation (Same as Training)
        feature_cols = ['Close', 'RSI', 'MACD']
        recent_data = df[feature_cols].tail(config.SEQ_LENGTH).values # Last 60 rows uthao
        
        if len(recent_data) < config.SEQ_LENGTH:
            logger.error(f"Not enough data! Need {config.SEQ_LENGTH}, got {len(recent_data)}")
            return current_price, None

        # Scaling
        scaled_data = self.scaler.transform(recent_data)
        
        # Reshape for LSTM: (1, 60, 3) -> 1 Sample
        input_tensor = torch.tensor(scaled_data, dtype=torch.float32).unsqueeze(0).to(self.device)
        
        # Prediction
        with torch.no_grad(): # Gradient calculate mat karo (Memory bachti hai)
            prediction = self.model(input_tensor)
            prob = prediction.item() # Tensor se float number nikalo
            
        logger.info(f"Prediction Probability: {prob:.4f}")
        return current_price, prob

if __name__ == "__main__":
    # Test Run
    predictor = CryptoPredictor()
    price, prob = predictor.get_live_prediction()
    
    print("\n" + "="*30)
    print(f"💰 Current Bitcoin Price: ${price:.2f}")
    
    if prob > 0.5:
        print(f"🚀 Prediction: UP (Confidence: {prob*100:.2f}%)")
    else:
        print(f"🔻 Prediction: DOWN (Confidence: {(1-prob)*100:.2f}%)")
    print("="*30 + "\n")