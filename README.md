# Daily Dashboard

A local web dashboard showing weather, calendar, to-dos, and news headlines.

## Running the app

```bash
cd "Dashboard Project"
source venv/bin/activate
python app.py
```

Then open **http://localhost:8080** in your browser.

## Customization

### Change your location (weather)
Edit `weather.py` — update `LATITUDE`, `LONGITUDE`, and `LOCATION_NAME`.

### Change your news source
Edit `news.py` — set `SOURCE` to one of: `"ap"`, `"bbc"`, `"npr"`, or `"custom"`.
For a custom site, also set `CUSTOM_URL` and update the CSS selector in `scrape_custom()`.

## Google Calendar setup (one-time)

1. Go to [console.cloud.google.com](https://console.cloud.google.com) and create a project
2. Enable the **Google Calendar API** under APIs & Services → Library
3. Create an **OAuth 2.0 Desktop app** credential under APIs & Services → Credentials
4. Download the credential file, rename it `credentials.json`, place it in this folder
5. Add your Google account as a test user under APIs & Services → OAuth consent screen
6. Run: `python -c "import calendar_events; print(calendar_events.get_events())"`
7. A browser window will open — sign in and grant access
8. A `token.json` file is saved; the app will use it automatically from now on

## Files

| File | Purpose |
|------|---------|
| `app.py` | Flask server and routes |
| `weather.py` | Weather data (Open-Meteo API) |
| `todos.py` | To-do list (saved to `todos.json`) |
| `news.py` | News headline scraper |
| `calendar_events.py` | Google Calendar integration |
| `templates/index.html` | Dashboard HTML |
| `static/style.css` | Styles |
| `credentials.json` | Google OAuth credentials (do not share) |
| `token.json` | Google auth token (auto-generated) |
