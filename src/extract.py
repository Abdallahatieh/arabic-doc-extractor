"""Convert OCR text into the CVData schema using Gemini."""
import os

from google import genai
from google.genai import types

try:  # Support both `python src/extract.py` and package imports.
    from .schema import CVData
except ImportError:
    from schema import CVData

_client = None
MODEL = os.getenv("MODEL_NAME", "gemini-3.5-flash-lite")
SYSTEM = (
    "Extract CV information from Arabic or English OCR text. "
    "Return only JSON matching this schema: "
    "full_name, email, phone, location (string or null), and education, "
    "experience, skills, languages (arrays of strings). "
    "Use null or [] for missing values. Never infer or invent information."
)


def get_client():
    global _client
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("متغير GEMINI_API_KEY غير مضبوط. أضفه إلى ملف .env أو بيئة التشغيل.")
    if _client is None:
        _client = genai.Client(api_key=api_key)
    return _client


def extract(text: str) -> CVData:
    if not text or not text.strip():
        raise ValueError("النص فارغ؛ لا توجد بيانات لإرسالها للاستخراج.")
    response = get_client().models.generate_content(
        model=MODEL,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            response_mime_type="application/json",
            response_schema=CVData,
        ),
    )
    if not response.text:
        raise RuntimeError("خدمة Gemini لم تُرجع نتيجة نصية.")
    try:
        return CVData.model_validate_json(response.text)
    except Exception as exc:
        raise ValueError(f"تعذر التحقق من JSON الناتج: {exc}") from exc


if __name__ == "__main__":
    import argparse
    import json

    try:
        from .ocr import read_document
    except ImportError:
        from ocr import read_document

    parser = argparse.ArgumentParser(description="استخراج بيانات السيرة الذاتية")
    parser.add_argument("file", help="مسار صورة أو ملف PDF")
    args = parser.parse_args()
    result = extract(read_document(args.file))
    print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))

