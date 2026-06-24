import random
import time

import requests
import streamlit as st

st.set_page_config(page_title="Dice & Weather", page_icon="🎲", layout="centered")

st.markdown(
    "<style>.big-die{font-size:5.5rem;text-align:center;line-height:1;user-select:none}</style>",
    unsafe_allow_html=True,
)

WMO = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Icy fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Rain showers", 82: "Heavy showers",
    85: "Snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Heavy hail thunderstorm",
}

FACES = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}

st.title("🎲 Dice & Weather")

# ── DICE ────────────────────────────────────
st.header("Roll the Dice")

if "last_roll" not in st.session_state:
    st.session_state.last_roll = None

die_slot = st.empty()


def _show(d1, d2):
    with die_slot.container():
        c1, c2 = st.columns(2)
        c1.markdown(f"<div class='big-die'>{FACES[d1]}</div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='big-die'>{FACES[d2]}</div>", unsafe_allow_html=True)


if st.button("🎲 Roll!", use_container_width=True):
    for _ in range(16):
        _show(random.randint(1, 6), random.randint(1, 6))
        time.sleep(0.075)
    final = (random.randint(1, 6), random.randint(1, 6))
    st.session_state.last_roll = final
    _show(*final)
elif st.session_state.last_roll:
    _show(*st.session_state.last_roll)

if st.session_state.last_roll:
    d1, d2 = st.session_state.last_roll
    c1, c2, c3 = st.columns(3)
    c1.metric("Die 1", d1)
    c2.metric("Die 2", d2)
    c3.metric("Sum", d1 + d2)

st.divider()

# ── WEATHER ─────────────────────────────────
st.header("🌡️ Current Temperature")
st.caption("Powered by Open-Meteo — no API key required")

with st.form("weather_form"):
    city = st.text_input("City name", placeholder="e.g. Prague, London, Tokyo",
                         label_visibility="collapsed")
    submitted = st.form_submit_button("🌡️ Get Temperature", use_container_width=True)

if submitted:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        with st.spinner(f"Fetching weather for **{city}**…"):
            try:
                geo = requests.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": city.strip(), "count": 1, "language": "en", "format": "json"},
                    timeout=8,
                ).json()
                results = geo.get("results")
                if not results:
                    st.error(f"City **{city}** not found. Check the spelling.")
                else:
                    place = results[0]
                    wx = requests.get(
                        "https://api.open-meteo.com/v1/forecast",
                        params={
                            "latitude": place["latitude"],
                            "longitude": place["longitude"],
                            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code",
                            "timezone": "auto",
                        },
                        timeout=8,
                    ).json()
                    c = wx["current"]
                    code = c["weather_code"]
                    name = f"{place['name']}, {place.get('country_code','').upper()}"
                    st.success(f"**{name}** — {WMO.get(code, f'Code {code}')}")
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Temperature", f"{c['temperature_2m']:.1f} °C")
                    m2.metric("Feels Like", f"{c['apparent_temperature']:.1f} °C")
                    m3.metric("Humidity", f"{c['relative_humidity_2m']} %")
            except requests.Timeout:
                st.error("Request timed out. Check your connection.")
            except Exception as exc:
                st.error(f"Error: {exc}")
