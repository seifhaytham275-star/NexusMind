import io
import json
from pathlib import Path
import pandas as pd
from pypdf import PdfReader

TEXT_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".jsx", ".html", ".css", ".sql", ".md", ".txt", ".json", ".yaml", ".yml"}

def analyze_file(filename: str, raw: bytes) -> dict:
    ext = Path(filename).suffix.lower()
    if ext == ".csv":
        frame = pd.read_csv(io.BytesIO(raw))
        return _frame_summary(frame, filename)
    if ext in {".xlsx", ".xls"}:
        frame = pd.read_excel(io.BytesIO(raw))
        return _frame_summary(frame, filename)
    if ext == ".json":
        parsed = json.loads(raw.decode("utf-8-sig"))
        if isinstance(parsed, list) and parsed and all(isinstance(x, dict) for x in parsed):
            return _frame_summary(pd.DataFrame(parsed), filename)
        return {"kind": "json", "filename": filename, "preview": json.dumps(parsed, ensure_ascii=False, indent=2)[:12000]}
    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(raw))
        pages = [page.extract_text() or "" for page in reader.pages[:30]]
        return {"kind": "pdf", "filename": filename, "pages": len(reader.pages), "text": "\n\n".join(pages)[:18000]}
    if ext in TEXT_EXTENSIONS:
        return {"kind": "text", "filename": filename, "text": raw.decode("utf-8-sig", errors="replace")[:18000]}
    raise ValueError("Unsupported file type. Upload CSV, XLSX, JSON, PDF, or a text/code file.")

def _frame_summary(frame: pd.DataFrame, filename: str) -> dict:
    preview = frame.head(12).where(pd.notna(frame.head(12)), None).to_dict(orient="records")
    numeric = frame.select_dtypes(include="number")
    stats = {str(col): {"mean": _safe(float(numeric[col].mean())), "min": _safe(float(numeric[col].min())), "max": _safe(float(numeric[col].max())), "sum": _safe(float(numeric[col].sum()))} for col in numeric.columns}
    return {"kind": "table", "filename": filename, "rows": int(frame.shape[0]), "columns": int(frame.shape[1]), "column_names": [str(c) for c in frame.columns], "missing_values": int(frame.isna().sum().sum()), "duplicate_rows": int(frame.duplicated().sum()), "numeric_summary": stats, "preview": preview}

def _safe(value):
    return value if value == value and abs(value) != float("inf") else None
