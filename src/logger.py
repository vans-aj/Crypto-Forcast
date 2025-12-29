# src/logger.py
import logging
import os
import colorlog

# Logs folder banao agar nahi hai
os.makedirs("logs", exist_ok=True)

def get_logger(name="CryptoApp"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Agar handlers already hain toh duplicate mat karo
    if not logger.handlers:
        # 1. Console Handler (Colorful output)
        c_handler = logging.StreamHandler()
        c_format = colorlog.ColoredFormatter(
            "%(log_color)s%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%H:%M:%S",
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )
        c_handler.setFormatter(c_format)
        logger.addHandler(c_handler)

        # 2. File Handler (Permanent record)
        f_handler = logging.FileHandler("logs/app.log")
        f_format = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        f_handler.setFormatter(f_format)
        logger.addHandler(f_handler)

    return logger

# Global logger object
logger = get_logger()