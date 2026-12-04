FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TESSERACT_CMD=/usr/bin/tesseract \
    FFMPEG_BIN=/usr/bin/ffmpeg \
    ESPEAK_NG_BIN=/usr/bin/espeak-ng \
    BROWSER_RENDER_BIN=/usr/bin/chromium

WORKDIR /app

# Install FFmpeg, Tesseract OCR (English + Hindi), eSpeak-NG, Devanagari fonts, and Chromium
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-hin \
    espeak-ng \
    chromium \
    fontconfig \
    fonts-noto-core \
    fonts-lohit-deva \
    fonts-dejavu-core \
    && fc-cache -fv \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/generated

EXPOSE 8000

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers"]
