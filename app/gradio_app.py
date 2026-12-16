"""Gradio interface for the Arabic document extractor."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import gradio as gr
from extract import extract
from ocr import read_document


def run(file_path):
    if not file_path:
        raise gr.Error("ارفع صورة أو ملف PDF أولاً.")
    try:
        text = read_document(file_path)
        data = extract(text)
    except Exception as exc:
        raise gr.Error(str(exc)) from exc
    return text, data.model_dump()


demo = gr.Interface(
    fn=run,
    inputs=gr.File(
        label="ارفع مستند (صورة أو PDF)",
        type="filepath",
        file_types=[".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"],
    ),
    outputs=[gr.Textbox(label="النص المستخرج (OCR)", lines=12), gr.JSON(label="البيانات المنظّمة")],
    title="مستخرج بيانات السيرة الذاتية",
    description="ارفع صورة واضحة أو PDF لاستخراج بيانات السيرة الذاتية بالعربية أو الإنجليزية.",
)

if __name__ == "__main__":
    demo.launch()
