# src/data_loader.py
import yfinance as yf
import pandas as pd
import ta  
import numpy as np
from src.config import config
from src.logger import logger

class CryptoDataLoader:
    def __init__(self):
        self.symbol = config.SYMBOL
        self.interval = config.INTERVAL
        self.period = config.PERIOD

    def fetch_data(self) -> pd.DataFrame:
        """
        Yahoo Finance se raw data fetch karta hai.
        """
        logger.info(f"Downloading data for {self.symbol}...")
        try:
            df = yf.download(tickers=self.symbol, period=self.period, interval=self.interval)
            
            # yfinance bug fix
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            
            if df.empty:
                logger.error("Data download failed! DataFrame is empty.")
                raise ValueError("No data fetched.")
                
            logger.info(f"Successfully downloaded {len(df)} candles.")
            return df
        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            raise e

    def add_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Feature Engineering: RSI aur MACD add karta hai (Using 'ta' library).
        """
        logger.info("Adding technical indicators (RSI, MACD)...")
        
        # 1. RSI (Relative Strength Index)
        # ta library ka syntax alag hai pandas_ta se
        df['RSI'] = ta.momentum.RSIIndicator(close=df['Close'], window=14).rsi()
        
        # 2. MACD (Trend Momentum)
        macd = ta.trend.MACD(close=df['Close'])
        df['MACD'] = macd.macd() # Main MACD line
        
        # Target Column (Future Prediction)
        df['Target'] = (df['Close'].shift(-config.PREDICT_AHEAD) > df['Close']).astype(int)
        
        # NaN values hatana
        df.dropna(inplace=True)
        
        logger.info(f"Data processed. Final shape: {df.shape}")
        return df

    def get_clean_data(self):
        df = self.fetch_data()
        df = self.add_indicators(df)
        return df

if __name__ == "__main__":
    # Test run
    try:
        loader = CryptoDataLoader()
        data = loader.get_clean_data()
        print(data.tail())
    except Exception as e:
        logger.error(f"Setup failed: {e}")