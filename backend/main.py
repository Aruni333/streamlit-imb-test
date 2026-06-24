import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Weather Dice API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# WMO weather code → human-readable description
WMO = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Icy fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Rain showers", 82: "Heavy showers",
    85: "Snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail",
}


@app.get("/api/weather")
async def weather(city: str):
    async with httpx.AsyncClient(timeout=8) as client:
        # Step 1: geocode city name → coordinates
        geo = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city.strip(), "count": 1, "language": "en", "format": "json"},
        )
        geo_data = geo.json()
        results = geo_data.get("results")
        if not results:
            raise HTTPException(status_code=404, detail=f"City '{city}' not found")

        place = results[0]
        lat, lon = place["latitude"], place["longitude"]
        city_name = place["name"]
        country = place.get("country_code", "").upper()

        # Step 2: fetch current weather
        wx = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code",
                "timezone": "auto",
            },
        )
        wx_data = wx.json()

    current = wx_data["current"]
    code = current["weather_code"]
    return {
        "city": city_name,
        "country": country,
        "temperature": round(current["temperature_2m"], 1),
        "feels_like": round(current["apparent_temperature"], 1),
        "description": WMO.get(code, f"Code {code}"),
        "humidity": current["relative_humidity_2m"],
        "icon": None,
    }
