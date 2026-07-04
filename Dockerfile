# Slim Python base keeps the image small; we add only the system packages
# img2table/pytesseract/pdf2image actually need.
FROM python:3.11-slim

# --- System dependencies ---
# tesseract-ocr   -> OCR engine used by pytesseract (via img2table)
# poppler-utils   -> gives pdf2image the `pdftoppm` binary to rasterize PDF pages
# libgl1 / libglib2.0-0 -> required by OpenCV, which img2table uses internally
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    poppler-utils \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (separate layer so code changes don't bust the cache)
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Now copy the actual app code
COPY backend/ backend/
COPY frontend/ frontend/

WORKDIR /app/backend

# Render (and most hosts) inject a $PORT env var at runtime; default to 8000
# for local `docker run` testing.
EXPOSE 8000
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
