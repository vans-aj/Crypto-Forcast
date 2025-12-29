# src/trader.py
import json
import os
from datetime import datetime

WALLET_FILE = "wallet.json"

class PaperTrader:
    def __init__(self):
        self.load_wallet()

    def load_wallet(self):
        if not os.path.exists(WALLET_FILE):
            self.wallet = {"balance": 10000.0, "crypto_held": 0.0, "net_worth": 10000.0, "history": []}
            self.save_wallet()
        else:
            with open(WALLET_FILE, "r") as f:
                self.wallet = json.load(f)

    def save_wallet(self):
        with open(WALLET_FILE, "w") as f:
            json.dump(self.wallet, f, indent=4)

    def get_wallet(self):
        return self.wallet

    def buy(self, current_price):
        """
        User ne BUY button dabaya.
        Saara cash use karke Bitcoin khareed lo.
        """
        self.load_wallet() # Latest balance load karo
        
        if self.wallet["balance"] < 10:
            return {"status": "error", "message": "Not enough cash to buy!"}
            
        amount_to_invest = self.wallet["balance"]
        btc_bought = amount_to_invest / current_price
        
        self.wallet["crypto_held"] += btc_bought
        self.wallet["balance"] = 0
        self.log_trade("BUY", current_price)
        
        return {"status": "success", "message": f"Bought {btc_bought:.6f} BTC"}

    def sell(self, current_price):
        """
        User ne SELL button dabaya.
        Saara Bitcoin bech ke Cash le lo.
        """
        self.load_wallet()
        
        if self.wallet["crypto_held"] <= 0.000001:
            return {"status": "error", "message": "No Bitcoin to sell!"}
            
        btc_to_sell = self.wallet["crypto_held"]
        cash_earned = btc_to_sell * current_price
        
        self.wallet["balance"] += cash_earned
        self.wallet["crypto_held"] = 0
        self.log_trade("SELL", current_price)
        
        return {"status": "success", "message": f"Sold for ${cash_earned:.2f}"}

    def log_trade(self, action, price):
        # Net worth update karo
        current_value = self.wallet["balance"] + (self.wallet["crypto_held"] * price)
        self.wallet["net_worth"] = current_value
        
        log_entry = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "price": price,
            "net_worth": current_value
        }
        self.wallet["history"].append(log_entry)
        self.save_wallet()