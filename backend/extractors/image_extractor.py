import io

import pandas as pd
from img2table.document import Image as Img2TableImage
from img2table.ocr import TesseractOCR
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

_ocr = TesseractOCR(lang="eng")


def extract_table_from_image_bytes(image_bytes: bytes) -> pd.DataFrame:
    """
    Detect table structure + OCR text using img2table (OpenCV grid detection)
    + Tesseract (text reading). Returns a single merged DataFrame.
    """
    doc = Img2TableImage(io.BytesIO(image_bytes))
    tables = doc.extract_tables(
        ocr=_ocr,
        implicit_rows=True,      # helps when rows aren't perfectly gridlined
        borderless_tables=True,  # try to catch tables with no visible borders too
        min_confidence=50,
    )

    if not tables:
        return pd.DataFrame()

    # If multiple tables detected on one image, take the largest one
    # (most rows*cols) as the primary result.
    best = max(tables, key=lambda t: t.df.shape[0] * t.df.shape[1])
    df = best.df.copy()

    # img2table sometimes puts the header as row 0 of data rather than as
    # column names — normalize so first row becomes headers if columns look
    # like generic integers (0, 1, 2...) meaning no real header was detected.
    if all(isinstance(c, int) for c in df.columns):
        df.columns = df.iloc[0].fillna("").astype(str)
        df = df.iloc[1:].reset_index(drop=True)

    return df
