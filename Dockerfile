
FROM python:3.12.8-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir streamlit==1.41.1 pandas==2.2.3 transformers==5.20.2 sentencepiece==0.2.1

RUN pip install --no-cache-dir torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu
COPY . .

EXPOSE 8501

CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
