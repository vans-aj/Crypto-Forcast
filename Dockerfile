# 1. Base Image: Python 3.10 ka lightweight version (Linux based)
# Hum 3.14 use nahi kar rahe taaki compatibility issues na aayein
FROM python:3.10-slim

# 2. Working Directory set karo container ke andar
WORKDIR /app

# 3. Pehle sirf requirements copy karo (Caching ke liye best practice)
COPY requirements.txt .

# 4. Dependencies install karo
# --no-cache-dir se image ka size chhota rehta hai
RUN pip install --no-cache-dir -r requirements.txt

# 5. Ab baaki saara code copy karo (.env, src folder, app.py sab)
COPY . .

# 6. Streamlit ka default port open karo
EXPOSE 8501

# 7. Command jo container start hone pe chalegi
# address=0.0.0.0 zaruri hai taaki bahar se access mil sake
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]