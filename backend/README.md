# Recipe Recommendation System — FastAPI Backend

Lightweight FastAPI + SQLite backend designed for the Recipe Guide Flutter app.

## Features
- **Authentication**: User signup, login, bcrypt password hashing, JWT tokens, `/api/auth/me`, and an honest demo-mode `/api/auth/forgot-password` endpoint.
- **SQLite Database**: Auto-initialized on startup (`recipe_app.db`) with idempotent seeding of ingredients, vegetarian & non-vegetarian recipes, and age-group tags (`all`, `child`, `adult`, `senior`).
- **Ingredients & Recommendations**: List/search ingredients, filter recipes (`dietType`, `ageGroup`, `category`, `difficulty`, `maxCookTime`), and rank recommendations by matched ingredients (including `custom-*` and plain-name ingredients).
- `POST /api/recipes/discover` accepts a pantry, dish or cooking request with age, diet and heat filters. Gemini results are validated and saved for cooking mode and favorites. The response identifies local cookbook matches when Gemini is unavailable.
- `POST /api/recipes/generate` retains the single-recipe response for existing clients.
- `GET /api/recipes/{id}/video` uses a cached tutorial or a grounded Gemini lookup verified through YouTube oEmbed. The response marks a YouTube search with `isSearchFallback` when a direct tutorial is unavailable.
- **Speech-to-Action**: `POST /api/voice/action` parses voice transcripts into structured app actions and spoken feedback.

## Windows PowerShell Setup & Run

Navigate to the `backend` folder:

```powershell
cd backend
```

1. **Create and activate a virtual environment** (Python 3.14):

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" -m venv .venv
.\.venv\Scripts\Activate.ps1
```
*(If `python` is already on your `PATH`, you can use `python -m venv .venv`.)*

2. **Install dependencies**:

```powershell
pip install -r requirements.txt
```

3. **Configure environment variables** (optional for local demo; defaults work out of the box):

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

4. **Initialize & seed the database** (also runs automatically on server startup):

```powershell
python -c "from app.db.database import init_db; from app.db.seed import seed_database; init_db(); seed_database(); print('Database initialized and seeded.')"
```

5. **Start the FastAPI server on `0.0.0.0:8000`**:

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

6. **Verify it is running**:
- Health check: `http://localhost:8000/health`
- Interactive API docs (Swagger UI): `http://localhost:8000/docs`
- Android Emulator base URL: `http://10.0.2.2:8000`

## Demo Credentials
- **Email**: `amaira@example.com`
- **Password**: `demo123`
(Or register a new user via `POST /api/auth/signup`.)
