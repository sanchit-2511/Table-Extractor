import io

import pandas as pd
import pdfplumber
from pdf2image import convert_from_bytes

from .image_extractor import extract_table_from_image_bytes


def _extract_native_tables(pdf_bytes: bytes) -> pd.DataFrame:
    """Fast path: PDFs that already have a real text layer (most reports)."""
    frames = []

    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                if not table or len(table) < 2:
                    continue
                headers = [str(c or "").strip() for c in table[0]]
                rows = [[str(c or "").strip() for c in r] for r in table[1:]]
                frames.append(pd.DataFrame(rows, columns=headers))

    if not frames:
        return pd.DataFrame()

    # If all tables share the same headers, stack them; otherwise just
    # return the largest single table to avoid a garbled mash-up.
    if all(list(f.columns) == list(frames[0].columns) for f in frames):
        return pd.concat(frames, ignore_index=True)
    return max(frames, key=lambda f: f.shape[0] * f.shape[1])


def _extract_via_ocr(pdf_bytes: bytes, max_pages: int = 10) -> pd.DataFrame:
    """Fallback for scanned/image-only PDFs: rasterize pages, run img2table per page."""
    images = convert_from_bytes(pdf_bytes, dpi=250)[:max_pages]

    frames = []
    for img in images:
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        df = extract_table_from_image_bytes(buf.getvalue())
        if not df.empty:
            frames.append(df)

    if not frames:
        return pd.DataFrame()

    if all(list(f.columns) == list(frames[0].columns) for f in frames):
        return pd.concat(frames, ignore_index=True)
    return max(frames, key=lambda f: f.shape[0] * f.shape[1])


def extract_table_from_pdf(pdf_bytes: bytes) -> pd.DataFrame:
    native = _extract_native_tables(pdf_bytes)
    if not native.empty:
        return native

    # No text-layer tables found -> likely scanned, fall back to OCR
    return _extract_via_ocr(pdf_bytes)
