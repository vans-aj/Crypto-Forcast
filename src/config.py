# src/config.py
import os
from dotenv import load_dotenv

# .env file load karo
load_dotenv()

class Config:
    PROJECT_NAME = os.getenv("PROJECT_NAME", "Crypto-Project")
    
    # Model Params
    SEQ_LENGTH = int(os.getenv("SEQ_LENGTH", 60))
    PREDICT_AHEAD = int(os.getenv("PREDICT_AHEAD", 1))
    EPOCHS = int(os.getenv("EPOCHS", 10))
    LR = float(os.getenv("LEARNING_RATE", 0.001))
    BATCH_SIZE = int(os.getenv("BATCH_SIZE", 32))
    
    # Data Params
    SYMBOL = os.getenv("SYMBOL", "BTC-USD")
    INTERVAL = os.getenv("INTERVAL", "1h")
    PERIOD = os.getenv("PERIOD", "2y")
    
    # Paths
    MODEL_PATH = "model.pth"
    SCALER_PATH = "scaler.gz"

# Instance banao taaki import karke use kar sakein
config = Config()