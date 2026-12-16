"""Text extraction from PDF and image documents."""
from pathlib import Path

import easyocr
import fitz
import numpy as np
from PIL import Image

_reader = None
SUPPORTED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}


def get_reader():
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(["ar", "en"])
    return _reader


def pdf_text(path: str | Path) -> str:
    try:
        with fitz.open(path) as doc:
            if doc.is_encrypted:
                raise ValueError("ملف PDF محمي بكلمة مرور ولا يمكن قراءته.")
            return "\n".join(page.get_text() for page in doc)
    except (fitz.FileDataError, RuntimeError) as exc:
        raise ValueError(f"تعذرت قراءة ملف PDF: {exc}") from exc


def image_text(path: str | Path) -> str:
    try:
        lines = get_reader().readtext(str(path), detail=0, paragraph=True)
    except Exception as exc:
        raise ValueError(f"تعذرت قراءة الصورة بواسطة OCR: {exc}") from exc
    return "\n".join(str(line) for line in lines).strip()


def read_document(path: str | Path) -> str:
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"الملف غير موجود: {file_path}")
    suffix = file_path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"نوع الملف غير مدعوم: {suffix or '(بدون امتداد)'}")
    if suffix == ".pdf":
        text = pdf_text(file_path).strip()
        if len(text) > 30:
            return text
        try:
            with fitz.open(file_path) as doc:
                if doc.is_encrypted:
                    raise ValueError("ملف PDF محمي بكلمة مرور ولا يمكن قراءته.")
                reader = get_reader()
                pages = []
                for page in doc:
                    pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                    image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
                    lines = reader.readtext(np.asarray(image), detail=0, paragraph=True)
                    pages.append("\n".join(str(line) for line in lines))
                text = "\n".join(pages).strip()
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"تعذرت قراءة صفحات PDF الممسوحة: {exc}") from exc
        if not text:
            raise ValueError("لم أتمكن من استخراج نص من ملف PDF. تأكد من وضوح الصفحات.")
        return text
    text = image_text(file_path)
    if not text:
        raise ValueError("لم أتمكن من استخراج نص من الصورة. تأكد من وضوحها.")
    return text


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="استخراج النص من صورة أو PDF")
    parser.add_argument("file", help="مسار صورة أو ملف PDF")
    args = parser.parse_args()
    print(read_document(args.file))
