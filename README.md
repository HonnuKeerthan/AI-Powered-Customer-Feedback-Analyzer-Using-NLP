# AI-Powered Customer Feedback Analyzer
Flask + SQLite + Gemini. VADER and keywords take over if there is no key or a call fails (each result shows which engine ran).

## Run (Python 3.10+)
    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env            # Windows: copy .env.example .env
    # put your key from https://aistudio.google.com/apikey in .env
    python init_db.py
    python run.py                   # http://127.0.0.1:5000
Test: `python tests/test_app.py`

## Files
- run.py: starts the server; init_db.py: creates the database
- config.py: settings; .env: your key and model (never commit it)
- app/__init__.py: builds the Flask app
- app/routes/web.py: the four pages; api.py: analyze, CSV upload/export, history, stats
- app/ml/analyzer.py: Gemini call, output schema, offline fallback
- app/database/schema.sql and db.py: table and queries
- app/templates: base layout and one file per page
- app/static: styling and browser logic (charts, filters)
- uploads/: reserved; CSVs are read in memory and not kept
- sample_reviews.csv: demo data; tests/: end-to-end check

## Limits
No admin login; run locally only. Bootstrap and Chart.js load from a CDN, so the UI needs internet.

## project demo
https://www.youtube.com/watch?v=Lp54hZrbYls
