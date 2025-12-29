# src/model.py
import torch
import torch.nn as nn
from src.logger import logger

class CryptoLSTM(nn.Module):
    def __init__(self, input_size=3, hidden_size=64, num_layers=2, dropout=0.2):
        """
        LSTM Architecture define karte hain.
        :param input_size: Kitne features hain? (Close, RSI, MACD = 3)
        :param hidden_size: LSTM ke andar kitne neurons honge (Memory capacity).
        :param num_layers: Kitne LSTM layers stack karne hain.
        :param dropout: Overfitting rokne ke liye kitna data bhulna hai.
        """
        super(CryptoLSTM, self).__init__()
        
        # 1. The LSTM Layer
        # batch_first=True ka matlab input shape hoga (Batch, Sequence, Features)
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout
        )
        
        # 2. Fully Connected Layer
        # LSTM ke output ko 1 single number mein convert karega
        self.fc = nn.Linear(hidden_size, 1)
        
        # 3. Activation Function
        # Output ko 0 aur 1 ke beech dabayega (Probability)
        self.sigmoid = nn.Sigmoid()
        
        logger.info(f"Model Initialized: LSTM({input_size} -> {hidden_size})")

    def forward(self, x):
        """
        Data flow kaise karega model ke andar.
        x shape: (Batch_Size, Sequence_Length, Features)
        """
        # LSTM se data pass karo
        # out shape: (Batch, Seq, Hidden)
        # _ (underscore) mein hidden states hoti hain jo abhi nahi chahiye
        out, _ = self.lstm(x)
        
        # Humein sirf 'Last Time Step' ka output chahiye (Prediction ke liye)
        # out[:, -1, :] ka matlab: Har batch ka aakhri result utha lo
        last_step_out = out[:, -1, :]
        
        # Linear Layer se pass karo
        prediction = self.fc(last_step_out)
        
        # Probability mein convert karo
        return self.sigmoid(prediction)

# --- Test Block (Verifies Shapes) ---
if __name__ == "__main__":
    # Fake data banate hain check karne ke liye ki model chal raha hai ya nahi
    # (Batch=32 samples, Sequence=60 hours, Features=3)
    dummy_input = torch.randn(32, 60, 3)
    
    model = CryptoLSTM()
    output = model(dummy_input)
    
    print(f"Input Shape: {dummy_input.shape}")   # torch.Size([32, 60, 3])
    print(f"Output Shape: {output.shape}")       # torch.Size([32, 1])
    print("\n✅ Model Test Passed! Dimensions are correct.")