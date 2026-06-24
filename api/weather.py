from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, quote
import json
import urllib.request
import urllib.error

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


def _fetch(url):
    with urllib.request.urlopen(url, timeout=8) as r:
        return json.loads(r.read().decode())


class handler(BaseHTTPRequestHandler):

    def do_OPTIONS(self):
        self._cors(200)
        self.end_headers()

    def do_GET(self):
        params = parse_qs(urlparse(self.path).query)
        city = params.get("city", [""])[0].strip()
        if not city:
            self._json(400, {"error": "city parameter is required"})
            return

        try:
            geo = _fetch(
                f"https://geocoding-api.open-meteo.com/v1/search"
                f"?name={quote(city)}&count=1&language=en&format=json"
            )
            results = geo.get("results")
            if not results:
                self._json(404, {"error": f"City '{city}' not found"})
                return

            place = results[0]
            lat, lon = place["latitude"], place["longitude"]
            city_name = place["name"]
            country = place.get("country_code", "").upper()

            wx = _fetch(
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat}&longitude={lon}"
                f"&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code"
                f"&timezone=auto"
            )
            c = wx["current"]
            code = c["weather_code"]
            self._json(200, {
                "city": city_name,
                "country": country,
                "temperature": round(c["temperature_2m"], 1),
                "feels_like": round(c["apparent_temperature"], 1),
                "description": WMO.get(code, f"Code {code}"),
                "humidity": c["relative_humidity_2m"],
                "icon": None,
            })
        except Exception as exc:
            self._json(500, {"error": str(exc)})

    def _cors(self, status):
        self.send_response(status)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, status, data):
        self._cors(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        pass
