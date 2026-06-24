# Weather & Dice App — Project Reference

> This file is the authoritative source of truth for future Claude sessions working on this project.
> Update it whenever architectural decisions change.

---

## What Was Built

A demo web application with two features:

1. **Dice Roller** — two animated dice; tap Roll to spin them, see each result (1–6) and their sum; tap Roll Again to repeat.
2. **Weather Lookup** — type a city name, press Enter or the button, see current temperature (°C), feels-like, description, humidity.

Stack: **React 18** frontend, **Python** backend (FastAPI for VPS, stdlib serverless handler for Vercel).

---

## File Map

```
.
├── business_requirements.md        ← this file
├── .env.example                    ← copy to .env and fill in API key
├── .gitignore
├── vercel.json                     ← Vercel build + routing config
│
├── api/
│   └── weather.py                  ← Vercel Python serverless function
│
├── frontend/                       ← React app (CRA / react-scripts)
│   ├── package.json
│   ├── public/index.html
│   └── src/
│       ├── index.js
│       ├── App.jsx
│       ├── App.css
│       └── components/
│           ├── DiceRoller.jsx
│           ├── DiceRoller.css
│           ├── WeatherLookup.jsx
│           └── WeatherLookup.css
│
├── backend/                        ← FastAPI backend (VPS / local dev)
│   ├── main.py
│   └── requirements.txt
│
├── streamlit/                      ← Self-contained Streamlit version
│   ├── app.py
│   └── requirements.txt
│
└── nginx/                          ← VPS deployment helpers
    ├── nginx.conf
    ├── weather-dice-api.service    ← systemd unit for FastAPI
    └── deploy.sh
```

---

## Weather API Setup (OpenWeatherMap — free)

1. Register at **https://openweathermap.org/api**
2. After login → "My API Keys" tab → copy the default key (or generate one)
3. Free tier: 60 calls/min, 1 000 000 calls/month — plenty for demos
4. **Keys take ~30 minutes to activate** after first registration
5. API endpoint used: `https://api.openweathermap.org/data/2.5/weather?q={city}&appid={key}&units=metric`

---

## Deployment Option 1 — Vercel (React + Python Serverless)

### How it works
- `vercel.json` tells Vercel to build the React app from `frontend/` and output to `frontend/build`
- `api/weather.py` is auto-detected as a Python serverless function served at `/api/weather`
- React fetches `/api/weather?city=...` (relative URL, same origin — no CORS issues)

### Steps
1. Push the repo to GitHub (see GitHub section below)
2. Go to **vercel.com** → "Add New Project" → import from GitHub
3. Vercel auto-reads `vercel.json`; no additional build settings needed
4. Go to **Settings → Environment Variables** → add:
   - Name: `OPENWEATHER_API_KEY`
   - Value: your OpenWeatherMap key
   - Environments: Production, Preview, Development
5. Trigger a redeploy → done

### Local preview of Vercel function
```bash
npm install -g vercel
vercel dev          # runs both frontend and api/ locally
```

---

## Deployment Option 2 — Streamlit Cloud

### How it works
- `streamlit/app.py` is a fully self-contained Python app (no React)
- Dice animation is simulated with rapid emoji cycling + `time.sleep`
- Weather calls go directly from Python to OpenWeatherMap

### Steps
1. Push the repo to GitHub
2. Go to **share.streamlit.io** → "New app"
3. Select your repo, branch (`main`), and set **Main file path** to `streamlit/app.py`
4. Click **Advanced settings** → **Secrets** → add:
   ```toml
   OPENWEATHER_API_KEY = "your_key_here"
   ```
5. Deploy → Streamlit Cloud gives you a public URL

### Local run
```bash
cd streamlit
pip install -r requirements.txt
cp ../.env.example .env   # fill in key
streamlit run app.py
```

---

## Deployment Option 3 — VPS + nginx

### How it works
- nginx serves the React static build and proxies `/api/` to FastAPI
- FastAPI runs as a systemd service on port 8000 (localhost only)

### Steps
```bash
# On your VPS (Ubuntu/Debian assumed)

# 1 — Clone and build frontend
git clone https://github.com/YOUR/REPO.git /var/www/weather-dice
cd /var/www/weather-dice
cd frontend && npm install && npm run build && cd ..

# 2 — Install Python backend
cd backend && pip3 install -r requirements.txt && cd ..

# 3 — Configure API key in service file
sudo nano /var/www/weather-dice/nginx/weather-dice-api.service
# Set Environment="OPENWEATHER_API_KEY=your_key_here"

# 4 — Install systemd service
sudo cp nginx/weather-dice-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now weather-dice-api

# 5 — Configure nginx
sudo cp nginx/nginx.conf /etc/nginx/sites-available/weather-dice
# Edit server_name in the file to match your domain
sudo ln -s /etc/nginx/sites-available/weather-dice /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

### Local development (FastAPI + React)
```bash
# Terminal 1 — backend
cd backend
pip install -r requirements.txt
cp ../.env.example .env   # fill in key
uvicorn main:app --reload --port 8000

# Terminal 2 — frontend
cd frontend
echo "REACT_APP_API_URL=http://localhost:8000" > .env.local
npm install && npm start
# Opens http://localhost:3000
```

---

## GitHub Setup (required for Vercel & Streamlit Cloud)

```bash
git init
git add .
git commit -m "Initial commit: dice & weather app"

# Create an empty repo on github.com (no README, no .gitignore — we have our own)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

Then follow the Vercel or Streamlit Cloud instructions above.

---

## Environment Variables Reference

| Variable | Where set | Purpose |
|---|---|---|
| `OPENWEATHER_API_KEY` | `.env` / Vercel dashboard / Streamlit secrets / systemd | OpenWeatherMap API key |
| `REACT_APP_API_URL` | `frontend/.env.local` (local dev only) | Backend base URL; empty = same origin |

---

## Known Constraints / Decisions

- Dice RNG is client-side (no API endpoint needed) — numbers are random in JS
- The Vercel function uses only Python stdlib (no `requirements.txt` needed in `api/`)
- Streamlit dice animation uses `time.sleep` + emoji cycling — no JS animation possible
- FastAPI backend is async (httpx); Vercel handler is sync (urllib) — consistent logic, different runtimes
