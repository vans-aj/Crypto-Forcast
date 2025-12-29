# src/train.py
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import joblib
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split

# Apne modules import karte hain
from src.config import config
from src.logger import logger
from src.data_loader import CryptoDataLoader
from src.model import CryptoLSTM

def create_sequences(data, seq_length):
    """
    Static Data ko Sequential (Video Clips) mein convert karta hai.
    Output Shape: (Samples, 60, Features)
    """
    xs, ys = [], []
    for i in range(len(data) - seq_length):
        # Input: 0 se 60 tak (Features: Close, RSI, MACD)
        x = data[i:(i + seq_length), :-1] # Last column (Target) ko chhod do
        
        # Output: 60th step ka Target (Sirf 1 number: 0 ya 1)
        y = data[i + seq_length, -1]
        
        xs.append(x)
        ys.append(y)
    return np.array(xs), np.array(ys)

def train_system():
    logger.info("🚀 Starting Training System...")
    
    # 1. Data Loading
    loader = CryptoDataLoader()
    df = loader.get_clean_data()
    
    # Humein features aur target alag karne hain
    # Features: Close, RSI, MACD
    # Target: Target column
    feature_cols = ['Close', 'RSI', 'MACD']
    
    # 2. Scaling (Important for LSTM)
    logger.info("Scaling data between 0 and 1...")
    scaler = MinMaxScaler()
    
    # Sirf Features ko scale karo, Target (0/1) ko nahi
    scaled_features = scaler.fit_transform(df[feature_cols].values)
    targets = df['Target'].values.reshape(-1, 1)
    
    # Scaler save kar lo (Live prediction mein same scaler chahiye hoga)
    joblib.dump(scaler, config.SCALER_PATH)
    logger.info(f"Scaler saved to {config.SCALER_PATH}")
    
    # Wapis jod do sequence banane ke liye
    final_data = np.hstack((scaled_features, targets))
    
    # 3. Sequencing (Static -> Time Series)
    logger.info(f"Creating sequences of length {config.SEQ_LENGTH}...")
    X, y = create_sequences(final_data, config.SEQ_LENGTH)
    
    logger.info(f"Final Dataset Shape: {X.shape}") # (Samples, 60, 3)
    
    # 4. Train/Test Split (80% Train, 20% Test)
    # shuffle=False rakhna zaruri hai Time-Series mein! (Hum future data training mein nahi dikha sakte)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    
    # Tensors mein convert karo
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Training on Device: {device}")
    
    X_train = torch.tensor(X_train, dtype=torch.float32).to(device)
    y_train = torch.tensor(y_train, dtype=torch.float32).unsqueeze(1).to(device)
    X_test = torch.tensor(X_test, dtype=torch.float32).to(device)
    y_test = torch.tensor(y_test, dtype=torch.float32).unsqueeze(1).to(device)
    
    # 5. Model Initialization
    model = CryptoLSTM(input_size=3).to(device)
    criterion = nn.BCELoss() # Binary Classification ke liye
    optimizer = optim.Adam(model.parameters(), lr=config.LR)
    
    # 6. Training Loop
    logger.info("🔥 Training Started...")
    for epoch in range(config.EPOCHS):
        model.train()
        optimizer.zero_grad()
        
        # Forward pass
        outputs = model(X_train)
        loss = criterion(outputs, y_train)
        
        # Backward pass
        loss.backward()
        optimizer.step()
        
        # Logging every 5 epochs
        if (epoch+1) % 5 == 0:
            logger.info(f"Epoch [{epoch+1}/{config.EPOCHS}], Loss: {loss.item():.4f}")
            
    # 7. Saving the Model
    torch.save(model.state_dict(), config.MODEL_PATH)
    logger.info(f"🎉 Model saved successfully: {config.MODEL_PATH}")

if __name__ == "__main__":
    train_system()