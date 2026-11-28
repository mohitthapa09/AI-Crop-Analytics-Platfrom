# AgriVision-AI backend

The Flask backend serves the frontend and all `/api/*` endpoints from the same origin.

## Environment

Copy the root `.env.example` to `.env` and set `OPENROUTER_API_KEY` if AI image scanning is required.

## Dataset

Put `India_Soil_Dataset(1).xlsx` in `data/` and run:

```text
python scripts/import_dataset.py
```

The importer uses the workbook's `Soil Data` sheet when available and otherwise uses the first sheet.
