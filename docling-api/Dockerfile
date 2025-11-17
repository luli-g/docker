# Multi-Stage Build für Docling FastAPI Service
FROM python:3.11-slim as builder

# System-Abhängigkeiten
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Python Dependencies
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt


# Production Stage
FROM python:3.11-slim

# System-Abhängigkeiten für Docling (PDF Processing)
RUN apt-get update && apt-get install -y \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-deu \
    tesseract-ocr-eng \
    libgl1-mesa-glx \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Non-root User
RUN useradd -m -u 1000 appuser

# Arbeitsverzeichnis
WORKDIR /app

# Python Packages von Builder kopieren
COPY --from=builder /root/.local /home/appuser/.local

# App Code
COPY --chown=appuser:appuser main.py .

# Verzeichnisse erstellen
RUN mkdir -p /app/uploads /app/output && \
    chown -R appuser:appuser /app

# User wechseln
USER appuser

# PATH anpassen
ENV PATH=/home/appuser/.local/bin:$PATH

# Umgebungsvariablen
ENV PYTHONUNBUFFERED=1
ENV API_HOST=0.0.0.0
ENV API_PORT=8000

# Health Check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose Port
EXPOSE 8000

# Start Command
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
