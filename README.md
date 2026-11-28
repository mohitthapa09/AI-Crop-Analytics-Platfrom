# AgriVision-AI

AgriVision-AI is a Flask + SQLite agricultural intelligence dashboard for exploring the included India Soil Dataset, searching location-level soil profiles, analyzing soil sample images with a server-side AI vision API, keeping scan/search history, viewing dataset-grounded analytics, and generating marketplace listings.

## Quick start (Windows)

1. Put the dataset at `data\India_Soil_Dataset.xlsx`.
2. Create a virtual environment and install dependencies:
   `python -m pip install -r backend\requirements.txt`
3. Copy `backend/.env.example` to `backend/.env` and set:
   `OPENROUTER_API_KEY=your_key_here`
   `SECRET_KEY=use-a-long-random-value`
4. Start the app from the project root:
   `python backend\app.py`
5. Open:
   `http://127.0.0.1:5000/login`
6. Import the dataset once if the database is empty:
   `python scripts\import_dataset.py`


## Image quality and automatic backups

- Each scan upload is checked with OpenCV Laplacian-variance sharpness scoring before the OpenRouter request. The response includes `image_quality.blur_detected`, `image_quality.enhancement_applied`, `image_quality.blur_score`, and the threshold used.
- Images classified as blurry are automatically denoised, contrast-adjusted with CLAHE, and sharpened before AI analysis. The enhanced image is stored with the scan. No second upload is required.
- Every committed mutation through `backend/database.py`'s `execute()` triggers a SQLite snapshot and Excel exports. The dataset importer also triggers a backup after its bulk upsert. Backups are written to `backend/backup/`: `database_backup_YYYY_MM_DD.db`, `users_backup.xlsx`, `soil_dataset_backup.xlsx`, `scan_history_backup.xlsx`, `prediction_results_backup.xlsx`, and `search_history_backup.xlsx`.
- Backups contain account records (password hashes, not plaintext passwords), soil dataset rows, image filenames/records, scan history, AI observations, confidence scores, recommendations, and timestamps. Keep the backup folder private.

## Important AI-key behavior

The OpenRouter key is **server-side only**. It is never placed in HTML or JavaScript. The login screen shows whether the backend reports the AI key as configured, but the secret itself is never exposed to the browser.

## Current dashboard features

- Dashboard option added to the left sidebar.
- Database coverage cards: soil cases, states/UTs, soil types, locations and crop entries.
- Full Farm Metadata search with state, city, crop and soil type filters.
- Soil profile details are loaded from the local SQLite dataset.
- Soil sample upload and AI analysis use one image at a time.
- Camera/live-scan placeholder and weather panel removed.
- Search history and AI scan history are stored separately and shown together in History.
- Analytics charts use actual dataset counts for soil type, pH class and moisture class; no fabricated yield series is shown.
- Marketplace generator creates three editable listing formats with copy/save actions.
- Login and sign-up screens were redesigned with a modern agricultural visual style.
- Crop reference cards include images and external reading links.

## Data notes

- The supplied database contains 155 soil-location records, 36 states/UTs and 8 soil types at the time this project was packaged.
- Soil pH/moisture values shown for a location are dataset profile values, not live field measurements.
- Farm size, marketplace price and contact information are user-provided.
- AI visual analysis is limited to visual observations of the uploaded soil image.

## Soil Intelligence upgrade

Completed scans now include a dedicated **Soil Intelligence** report with:
- image-based visual observations kept separate from regional dataset measurements;
- regional soil profile and clear source/limitations notes;
- crop references taken from the selected location's dataset (not invented yield scores);
- a prioritized, cautious soil-improvement action plan; and
- a downloadable PDF report at `/api/intelligence/<scan_id>/pdf` (authenticated).

Open the report from the **View Soil Intelligence Report** button after a scan, or use `/soil-intelligence?scan=<scan_id>`. The report page also supports browser print/save as PDF.

### Configure your private environment

The distributed ZIP intentionally does not include `backend/.env` or API secrets. Copy `backend/.env.example` to `backend/.env`, then add your own OpenRouter API key and a strong Flask `SECRET_KEY`. Never share the `.env` file or commit it to Git.


## Soil Intelligence upgrade (expanded)
The Soil Intelligence report now includes:
- ranked crop screening with an explainable indicative score where broad crop pH/moisture guidance is available;
- potential issue review that shows the evidence, interpretation and recommended field check;
- a prioritized action plan with an explanation for each action;
- visual pH/moisture indicators and crop-score bars on the report page;
- a PDF report containing the executive summary, visual observations, regional dataset profile, crop screening, issue review, action plan and limitations.

**Important:** Crop scores are heuristic screening indices based on broad generic pH/moisture bands and regional dataset crop listings. They are not validated yield predictions or farm-specific agronomic recommendations. Image observations do not measure pH, moisture, N-P-K, salinity or organic carbon. Confirm decisions with a representative laboratory soil test and local agricultural extension advice.
