"""Evaluate extracted CV fields against data/labels/*.json ground truth."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from extract import extract
from ocr import read_document

RAW = ROOT / "data" / "raw"
LABELS = ROOT / "data" / "labels"


def main():
    if not RAW.is_dir():
        raise SystemExit(f"مجلد المستندات غير موجود: {RAW}")
    if not LABELS.is_dir():
        raise SystemExit(f"لا توجد تسميات بعد. أنشئ مجلد {LABELS} وأضف ملف JSON لكل مستند.")

    scores, counts, failures = {}, {}, []
    label_files = sorted(LABELS.glob("*.json"))
    if not label_files:
        raise SystemExit(f"لا توجد ملفات تسميات في {LABELS}")

    for label_path in label_files:
        file_path = next((p for p in RAW.iterdir() if p.is_file() and p.stem == label_path.stem), None)
        if file_path is None:
            failures.append(f"{label_path.name}: لم يُعثر على مستند مطابق في {RAW}")
            continue
        try:
            truth = json.loads(label_path.read_text(encoding="utf-8"))
            pred = extract(read_document(file_path)).model_dump()
            for key, expected in truth.items():
                if key not in pred:
                    failures.append(f"{label_path.name}: الحقل غير معروف: {key}")
                    continue
                counts[key] = counts.get(key, 0) + 1
                scores[key] = scores.get(key, 0) + (pred[key] == expected)
        except Exception as exc:
            failures.append(f"{label_path.name}: {exc}")

    if counts:
        print("دقة الحقول:")
        for key in sorted(counts):
            print(f"{key}: {scores[key]}/{counts[key]} = {scores[key] / counts[key]:.0%}")
    else:
        print("لم تكتمل أي مقارنة.")
    if failures:
        print("\nمشكلات:")
        print("\n".join(f"- {failure}" for failure in failures))


if __name__ == "__main__":
    main()
