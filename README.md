# Any File → Table (Free / Self-Hosted Stack)

Upload a screenshot, PDF, or text file → get a clean CSV/XLSX back.
**Zero ongoing cost** — no external API calls, everything runs on your own
server using open-source OCR.

One link, one app: FastAPI serves both the API *and* the HTML/CSS/JS
frontend, so your client just opens the URL — nothing to install.

## Stack

- **Frontend:** Plain HTML/CSS/JS (served by the backend, same origin)
- **PDF (text-layer):** `pdfplumber`
- **PDF (scanned) / Images:** `img2table` (table structure detection) + `pytesseract` (Tesseract OCR for reading cell text)
- **Data handling:** `pandas`
- **Export:** `pandas` → CSV / XLSX (`openpyxl`)

## How extraction works

1. File type detected by extension/MIME.
2. **PDFs** → `pdfplumber` tries native table extraction first (fast, exact,
   works for PDFs with a real text layer). If nothing found → rasterize
   pages and fall back to step 3.
3. **Images / scanned PDF pages** → `img2table` detects table grid structure
   via OpenCV, then reads each cell's text with Tesseract. This is what
   reconstructs actual rows/columns instead of just dumping loose OCR text.
4. **Text/CSV files** → delimiter is sniffed (comma/tab/pipe/semicolon); if
   none found, falls back to splitting on runs of 2+ spaces (common in
   printed/report-style text).
5. Result is a pandas DataFrame → streamed back as CSV or XLSX download.

## System dependencies (required, not just pip installs)

This stack needs two system binaries — install these **before** `pip install`:

**Tesseract OCR:**
- macOS: `brew install tesseract`
- Ubuntu/Debian: `sudo apt install tesseract-ocr`
- Windows: [installer here](https://github.com/UB-Mannheim/tesseract/wiki), add to PATH

**Poppler** (needed by `pdf2image` to rasterize scanned PDF pages):
- macOS: `brew install poppler`
- Ubuntu/Debian: `sudo apt install poppler-utils`
- Windows: download poppler binaries, add to PATH

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://localhost:8000` — that's it, frontend and API are both there.

## Deploying so your client can just open a link

Any host that runs a Python process works: Render, Railway, a basic VPS
(DigitalOcean/Linode), even a spare machine with the port forwarded. Just
make sure Tesseract + Poppler are installed on that server (Dockerfile
recommended for this — see note below), then share the deployed URL.

**Recommended:** Dockerize this before deploying, so Tesseract/Poppler
install automatically and you're not debugging system packages on a host
dashboard. Ask if you want a `Dockerfile` added.

## API

`POST /extract?output_format=csv|xlsx`
Form field: `file`
Returns: file download

## Known limitations (test these against real files tonight)

- **Dense, low-contrast screenshots with no visible gridlines** are the hardest
  case for this stack — img2table needs some visual table structure to lock
  onto, and Tesseract can misread small/thin fonts (e.g. digits in dense
  numeric tables). Test directly against your real screenshot early.
- Handwriting and heavily stylized fonts: poor accuracy, no good free fix.
- Rotated/skewed photos need to be roughly upright — no auto-deskew built in yet.
- If accuracy on a specific image type is consistently rough, the next free
  lever to try is **preprocessing before OCR**: upscale 2x, increase
  contrast, binarize (convert to pure black/white) — often improves
  Tesseract's hit rate meaningfully. Ask if you want this added as a
  pre-processing step.

## Roadmap / next steps

- [ ] Preview extracted table in-browser before download
- [ ] Inline cell editing before export
- [ ] Image preprocessing step (contrast/upscale) to improve OCR hit rate
- [ ] Multi-table detection per page
- [ ] Dockerfile for one-command deploy with Tesseract/Poppler baked in
