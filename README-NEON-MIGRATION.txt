AgriVision AI - Neon PostgreSQL Migration Patch

This patch keeps local SQLite for development and uses Neon PostgreSQL when
DATABASE_URL starts with postgres:// or postgresql://.

Replace these files in the existing repository:
  backend/config.py
  backend/database.py
  backend/services/backup_service.py
  scripts/import_dataset.py
  requirements.txt
  backend/requirements.txt
  pyproject.toml

Important:
- Keep the existing frontend, route modules, and the updated backend/app.py.
- The app.py version already added earlier should import scripts/import_dataset.py
  when the Neon database has no soil records. This patch makes that importer
  work with both SQLite and PostgreSQL.
- Add .env.local and .env.*.local to the root .gitignore before using Neon CLI.
- Do not commit .env, .env.local, or database credentials.
- Run the Neon CLI from the project root.
- After Neon CLI generates .env.local, add DATABASE_URL to Vercel Project
  Settings -> Environment Variables as a Secret for Production and Preview.
- Use Neon's pooled URL (hostname contains -pooler) for Vercel serverless.
- Run `python scripts/import_dataset.py` from the project root to import
  data/India_Soil_Dataset.xlsx into the connected database.
- This importer loads the regional soil dataset; it does not migrate existing
  local SQLite users or scan history. Those records require a separate export
  and migration if they need to be retained.

The project is Flask/Python, not a Node.js build project. The supplied source
has no root package.json build script, so `npm run build` is not an applicable
verification command. Use Python compile checks, database checks, and Flask
integration tests instead.

This patch was prepared against the source ZIP uploaded on 2026-11-28 and the
config.py, app.py, and backup_service.py updates pasted in this conversation.
Review against any additional later local edits before replacing files.
