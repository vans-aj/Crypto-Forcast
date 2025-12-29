Crypto-Forecaster/
│
├── .env                  # Yaha tere secrets aur settings rahenge (Git me nahi jayega)
├── .gitignore            # Git ko batayega ki kude-kachre ko ignore kare
├── requirements.txt      # Project ki dependencies
├── Dockerfile            # Project ko pack karne ke liye
├── README.md             # Project documentation
│
├── logs/                 # Yaha saare logs save honge (System kya kar raha hai)
│   └── app.log
│
└── src/                  # Ye hai tera Main Codebase (Source)
    ├── __init__.py
    ├── config.py         # Config loader (Environment variables)
    ├── logger.py         # Custom Logging System (No more print statements)
    ├── data_loader.py    # Sirf Data laane aur saaf karne ka logic ->1
    ├── model.py          # Tera LSTM Architecture
    ├── train.py          # Training Loop
    └── predict.py        # Inference Logic