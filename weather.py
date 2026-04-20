import json
import os
import requests

CONFIG_FILE = "config.json"

WMO_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Icy fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow",
    80: "Rain showers", 81: "Heavy showers", 82: "Violent showers",
    95: "Thunderstorm", 96: "Thunderstorm w/ hail", 99: "Thunderstorm w/ heavy hail",
}

DEFAULTS = {"latitude": 37.2279, "longitude": -77.4019, "location_name": "Petersburg, VA"}

def _load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            return json.load(open(CONFIG_FILE))
        except Exception:
            pass
    return DEFAULTS.copy()

def _save_config(cfg):
    existing = _load_config()
    existing.update(cfg)
    with open(CONFIG_FILE, "w") as f:
        json.dump(existing, f, indent=2)

def geocode(query):
    """Returns (latitude, longitude, display_name) or raises on failure."""
    r = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": query, "count": 1, "language": "en", "format": "json"},
        timeout=5,
    )
    r.raise_for_status()
    results = r.json().get("results")
    if not results:
        raise ValueError(f"Location not found: {query}")
    top = results[0]
    parts = [top["name"]]
    if top.get("admin1"):
        parts.append(top["admin1"])
    if top.get("country_code") not in ("US", None):
        parts.append(top.get("country", ""))
    return top["latitude"], top["longitude"], ", ".join(p for p in parts if p)

def update_location(query):
    lat, lon, name = geocode(query)
    _save_config({"latitude": lat, "longitude": lon, "location_name": name})
    return name

def get_weather():
    cfg = _load_config()
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={cfg['latitude']}&longitude={cfg['longitude']}"
            f"&current=temperature_2m,weathercode,windspeed_10m,relativehumidity_2m"
            f"&daily=temperature_2m_max,temperature_2m_min,weathercode"
            f"&temperature_unit=fahrenheit&wind_speed_unit=mph&forecast_days=3&timezone=auto"
        )
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        data = r.json()

        current = data["current"]
        daily = data["daily"]

        forecast = []
        for i in range(3):
            from datetime import datetime
            date = datetime.strptime(daily["time"][i], "%Y-%m-%d")
            forecast.append({
                "day": date.strftime("%A"),
                "high": round(daily["temperature_2m_max"][i]),
                "low": round(daily["temperature_2m_min"][i]),
                "condition": WMO_CODES.get(daily["weathercode"][i], "Unknown"),
            })

        return {
            "location": cfg["location_name"],
            "temp": round(current["temperature_2m"]),
            "condition": WMO_CODES.get(current["weathercode"], "Unknown"),
            "wind": round(current["windspeed_10m"]),
            "humidity": current["relativehumidity_2m"],
            "forecast": forecast,
            "error": None,
        }
    except Exception as e:
        return {"error": str(e)}
