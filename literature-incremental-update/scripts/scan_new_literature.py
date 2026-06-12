import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None


DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b", re.I)


def sha256_file(path: Path, chunk_size=1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def clean_text(text: str, limit: int = 6000) -> str:
    return re.sub(r"\s+", " ", text or "").strip()[:limit]


def extract_pdf(path: Path, pages: int) -> dict:
    out = {
        "pages": None,
        "metadata_title": "",
        "metadata_author": "",
        "doi": "",
        "text_preview": "",
        "extract_status": "not_pdf",
        "extract_error": "",
    }
    if path.suffix.lower() != ".pdf":
        return out
    out["extract_status"] = "failed"
    if PdfReader is None:
        out["extract_error"] = "pypdf unavailable"
        return out
    try:
        reader = PdfReader(str(path))
        out["pages"] = len(reader.pages)
        meta = reader.metadata or {}
        out["metadata_title"] = str(meta.get("/Title", "") or "").strip()
        out["metadata_author"] = str(meta.get("/Author", "") or "").strip()
        chunks = []
        for page in reader.pages[:pages]:
            try:
                chunks.append(page.extract_text() or "")
            except Exception:
                pass
        text = clean_text(" ".join(chunks))
        out["text_preview"] = text
        match = DOI_RE.search(text)
        out["doi"] = match.group(0).rstrip(".,;)") if match else ""
        out["extract_status"] = "ok" if text else "empty_text"
    except Exception as exc:
        out["extract_error"] = str(exc)
    return out


def guess_title(path: Path, pdf: dict) -> str:
    meta = pdf.get("metadata_title") or ""
    if len(meta) > 8 and not meta.lower().endswith(".pdf"):
        return meta[:240]
    stem = re.sub(r"[-_]+", " ", path.stem).strip()
    if len(stem) > 18 and not re.match(r"^(1-s2\.0|nihms|mmc|supplement|fulltext)", stem, re.I):
        return stem[:240]
    text = pdf.get("text_preview") or ""
    for part in re.split(r"(?<=[.!?])\s+|\n", text[:1800]):
        part = part.strip()
        if 25 <= len(part) <= 240 and not re.match(r"^(abstract|copyright|downloaded|contents)\b", part, re.I):
            return part
    return stem


def scan(inbox: Path, pages: int) -> list[dict]:
    rows = []
    for path in sorted(inbox.rglob("*")):
        if not path.is_file():
            continue
        stat = path.stat()
        pdf = extract_pdf(path, pages)
        title = guess_title(path, pdf)
        rows.append({
            "path": str(path),
            "file_name": path.name,
            "extension": path.suffix.lower() or "(none)",
            "size_mb": round(stat.st_size / 1024 / 1024, 2),
            "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
            "sha256": sha256_file(path),
            "title_guess": title,
            **pdf,
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description="Scan new literature files and extract first-pass metadata.")
    parser.add_argument("--inbox", required=True, help="Folder containing new literature files.")
    parser.add_argument("--out", required=True, help="Output JSON path.")
    parser.add_argument("--pages", type=int, default=3, help="PDF pages to inspect.")
    args = parser.parse_args()

    inbox = Path(args.inbox)
    rows = scan(inbox, args.pages)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"inbox": str(inbox), "out": str(out), "files": len(rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
