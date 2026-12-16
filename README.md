# مستخرج بيانات السير الذاتية العربية

أداة لاستخراج النص من مستندات PDF والصور باستخدام EasyOCR، ثم تنظيم بيانات السيرة الذاتية بالعربية أو الإنجليزية عبر Google Gemini.

## المتطلبات

- Python 3.10 أو أحدث.
- مفتاح Google Gemini API من Google AI Studio.
- اتصال بالإنترنت عند أول تشغيل لـ EasyOCR لتنزيل نماذج اللغة، وعند استخراج البيانات باستخدام Gemini.

## التثبيت على Windows

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:GEMINI_API_KEY = "ضع_مفتاحك_هنا"
```

للتشغيل الدائم، أضف `GEMINI_API_KEY` إلى متغيرات البيئة في Windows. التطبيق يقرأ المفتاح من بيئة التشغيل ولا يخزّنه في المشروع.

## التشغيل

من مجلد المشروع:

```powershell
python src/ocr.py data/raw/sample1.png
python src/extract.py data/raw/sample1.png
python app/gradio_app.py
```

تفتح واجهة Gradio محلياً. ارفع PDF أو صورة (`png`, `jpg`, `jpeg`, `tif`, `tiff`, `bmp`, `webp`). ملفات PDF النصية تُقرأ مباشرة، والملفات الممسوحة ضوئياً تُمرر إلى OCR.

## تقييم النتائج

أنشئ `data/labels/` وضع ملف JSON لكل مستند بالاسم نفسه، مثلاً `data/labels/sample1.json`. استخدم المفاتيح `full_name`, `email`, `phone`, `location`, `education`, `experience`, `skills`, `languages`. شغّل:

```powershell
python eval/evaluate.py
```

تُحسب الدقة بالمطابقة التامة لكل حقل مُدرج في ملفات التسميات. النتائج تعتمد على جودة المستند وOCR والنموذج، وينبغي مراجعة البيانات المستخرجة قبل استخدامها.

## ملاحظات

- لا ترفع مستندات حساسة إلا إذا كنت موافقاً على إرسال نص OCR إلى واجهة Gemini API.
- لا تضع مفتاح API داخل ملفات المشروع أو Git.
- ملفات الإدخال الموجودة تحت `data/raw/` مستثناة من Git افتراضياً.
