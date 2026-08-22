FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends gcc && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
COPY README.md .
COPY LICENSE .
COPY src/ ./src/

RUN pip install --no-cache-dir -e .

COPY frontend/ ./frontend/
COPY data/ ./data/
COPY scripts/ ./scripts/

ENV PORT=8080
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_SERVER_PORT=8080
ENV STREAMLIT_SERVER_ENABLE_CORS=false

CMD ["python", "-m", "streamlit", "run", "frontend/app.py", "--server.port", "8080", "--server.address", "0.0.0.0"]