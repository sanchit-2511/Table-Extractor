import io
import mimetypes
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from extractors.image_extractor import extract_table_from_image_bytes
from extractors.pdf_extractor import extract_table_from_pdf
from extractors.text_extractor import extract_table_from_text
from utils.export import dataframe_to_csv_bytes, dataframe_to_xlsx_bytes

app = FastAPI(title="Any-File-to-Table (Free Stack)")

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
TEXT_EXT = {".txt", ".csv", ".tsv", ".md"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/extract")
async def extract(file: UploadFile = File(...), output_format: str = "csv"):
    if output_format not in ("csv", "xlsx"):
        raise HTTPException(400, "output_format must be 'csv' or 'xlsx'")

    content = await file.read()
    filename = (file.filename or "").lower()
    ext = Path(filename).suffix
    mime = file.content_type or mimetypes.guess_type(filename)[0] or ""

    try:
        if ext in IMAGE_EXT or mime.startswith("image/"):
            df = extract_table_from_image_bytes(content)
        elif ext == ".pdf" or mime == "application/pdf":
            df = extract_table_from_pdf(content)
        elif ext in TEXT_EXT or mime.startswith("text/"):
            df = extract_table_from_text(content.decode("utf-8", errors="ignore"))
        else:
            raise HTTPException(415, f"Unsupported file type: {ext or mime or 'unknown'}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Extraction failed: {e}")

    if df.empty:
        raise HTTPException(
            422,
            "No tabular data could be detected in this file. "
            "Try a higher-resolution image or a file with clearer table borders.",
        )

    base_name = Path(file.filename or "extracted").stem

    if output_format == "csv":
        data = dataframe_to_csv_bytes(df)
        media_type = "text/csv"
        out_name = f"{base_name}.csv"
    else:
        data = dataframe_to_xlsx_bytes(df)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        out_name = f"{base_name}.xlsx"

    return StreamingResponse(
        io.BytesIO(data),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{out_name}"'},
    )


# Serve the HTML/CSS/JS frontend at "/" so the whole app is one URL/link.
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
