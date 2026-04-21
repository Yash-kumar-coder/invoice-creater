# Logistics Invoice Generator (GCN)

## Setup

```bash
pip install -r backend/requirements.txt
python run.py
```

Then open `frontend/index.html` in your browser.

## Bugs Fixed
1. `backend/utils/__init__.py` — was missing, caused ImportError
2. `requirements.txt` — `python-barcode==0.13.1` incompatible with Pillow 10+ (ANTIALIAS removed), updated to `>=0.14.0`
3. `run.py` — now sets correct working directory (`backend/`) before launching Flask
4. `app.py` — removed unused `tempfile` and `base64` imports

## Structure
```
logistics-invoice-generator/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── utils/
│       ├── __init__.py       ← ADDED (was missing)
│       └── pdf_generator.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── static/
│   ├── logos/
│   └── generated_pdfs/
├── run.py
└── README.md
```
