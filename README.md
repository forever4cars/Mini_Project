# 🧠 Student Stress Predictor

A full-stack web app that predicts a student's stress level (Low / Medium / High)
based on daily habits: sleep, study, exercise, and social media usage.

---

## Project Structure

```
student-stress-predictor/
│
├── frontend/
│   ├── index.html        ← Dashboard & prediction UI
│   ├── login.html        ← Login / Register page
│   └── script.js         ← Shared fetch helper (API_BASE, apiFetch)
│
├── backend/
│   ├── app.py            ← Flask API server
│   ├── db.py             ← SQLite helpers (users, stress_logs)
│   ├── train_model.py    ← ML training script (RandomForest)
│   ├── dataset.csv       ← Sample training data
│   └── model.pkl         ← Auto-generated on first run
│
├── database.db           ← Auto-created SQLite database
├── setup.bat             ← One-time dependency installer (Windows)
├── start.bat             ← Launch server + open browser (Windows)
└── README.md
```

---

## Quick Start (Windows)

### Step 1 — Prerequisites
- Python 3.8 or higher: https://www.python.org/downloads/
  ✔ Check "Add Python to PATH" during installation.

### Step 2 — Install dependencies (one time only)
Double-click **`setup.bat`** or run in PowerShell / CMD from the project root:
```powershell
.\setup.bat
```

### Step 3 — Start the app
Double-click **`start.bat`** or run:
```powershell
.\start.bat
```
This starts Flask on `http://127.0.0.1:5000` and opens `frontend/login.html` in your browser.

### Step 4 — Use the app
1. Register an account (or log in if you already have one).
2. Use the sliders on the dashboard to enter today's hours.
3. Click **Predict My Stress Level**.
4. View your prediction history below.

---

## Manual Commands (PowerShell / CMD)

```powershell
# Install dependencies
pip install flask flask-cors flask-dance scikit-learn pandas werkzeug requests-oauthlib

# Train the model manually (optional — app.py does this automatically)
python backend\train_model.py

# Run the backend
python backend\app.py
```

---

## API Endpoints

| Method | Endpoint        | Description                          | Auth required |
|--------|-----------------|--------------------------------------|---------------|
| POST   | `/register`     | Create account (email + password)    | No            |
| POST   | `/login`        | Sign in (email + password)           | No            |
| POST   | `/logout`       | Clear session                        | No            |
| GET    | `/google-login` | Start Google OAuth flow              | No            |
| GET    | `/me`           | Get current user info                | Yes           |
| POST   | `/predict`      | Predict stress + auto-save log       | Yes           |
| POST   | `/save-data`    | Manually save a log entry            | Yes           |
| GET    | `/get-history`  | Retrieve last 20 predictions         | Yes           |

### Example `/predict` request (PowerShell):
```powershell
Invoke-RestMethod -Method POST -Uri http://127.0.0.1:5000/predict `
  -ContentType "application/json" `
  -Body '{"sleep":7,"study":5,"exercise":1,"social_media":3}'
```

---

## Google OAuth Setup (optional)

1. Go to https://console.cloud.google.com/
2. Create a project → Enable **Google+ API** (or People API).
3. Create OAuth 2.0 credentials → Authorized redirect URI:
   `http://127.0.0.1:5000/login/google/authorized`
4. Set environment variables **before** running the server:
   ```powershell
   $env:GOOGLE_CLIENT_ID     = "your_client_id_here"
   $env:GOOGLE_CLIENT_SECRET = "your_client_secret_here"
   $env:SECRET_KEY           = "any_random_string"
   python backend\app.py
   ```

Without these variables, Google login is disabled but email/password login works fully.

---

## ML Model Details

- **Algorithm**: RandomForestClassifier (scikit-learn)
- **Features**: sleep, study, exercise, social_media (all in hours)
- **Target**: stress_level — 1 (Low), 2 (Medium), 3 (High)
- **Training**: `model.pkl` is auto-created from `dataset.csv` on first run.
  Re-train anytime: `python backend\train_model.py`

---

## Database Schema

**users**
| Column        | Type    | Notes                         |
|---------------|---------|-------------------------------|
| id            | INTEGER | Primary key                   |
| email         | TEXT    | Unique                        |
| password_hash | TEXT    | Null for Google-only accounts |
| google_id     | TEXT    | Null for email accounts       |
| name          | TEXT    |                               |

**stress_logs**
| Column           | Type    | Notes                     |
|------------------|---------|---------------------------|
| id               | INTEGER | Primary key               |
| user_id          | INTEGER | Foreign key → users.id    |
| sleep            | REAL    | Hours                     |
| study            | REAL    | Hours                     |
| exercise         | REAL    | Hours                     |
| social_media     | REAL    | Hours                     |
| predicted_stress | INTEGER | 1, 2, or 3                |
| stress_label     | TEXT    | "Low", "Medium", "High"   |
| date             | DATE    | Auto set to today          |
| created_at       | DATETIME|                           |
