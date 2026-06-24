import random
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Dice & Weather", page_icon="🎲", layout="centered")

# ── helpers ────────────────────────────────────────────────────────────────────

PIPS = {
    1: [(2, 2)],
    2: [(1, 1), (3, 3)],
    3: [(1, 1), (2, 2), (3, 3)],
    4: [(1, 1), (1, 3), (3, 1), (3, 3)],
    5: [(1, 1), (1, 3), (2, 2), (3, 1), (3, 3)],
    6: [(1, 1), (1, 3), (2, 1), (2, 3), (3, 1), (3, 3)],
}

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


def _pip_html(value: int) -> str:
    pips = "".join(
        f'<span class="pip" style="grid-row:{r};grid-column:{c}"></span>'
        for r, c in PIPS[value]
    )
    return f'<div class="face-pips">{pips}</div>'


def _die_html(die_id: str, value: int) -> str:
    faces = {
        "f-front": 1, "f-back": 6,
        "f-right": 2, "f-left": 5,
        "f-top": 3,   "f-bottom": 4,
    }
    face_divs = "".join(
        f'<div class="die-face {cls}">{_pip_html(v)}</div>'
        for cls, v in faces.items()
    )
    return f'<div class="die-scene"><div class="die-cube" id="{die_id}" data-value="{value}">{face_divs}</div></div>'


def dice_component(v1: int, v2: int, animate: bool = False) -> None:
    anim_js = "true" if animate else "false"
    html = f"""
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:transparent;display:flex;justify-content:center;padding:20px 0}}
.dice-wrap{{display:flex;gap:3rem;align-items:center}}
.die-scene{{width:110px;height:110px;perspective:480px}}
.die-cube{{width:110px;height:110px;position:relative;transform-style:preserve-3d;filter:drop-shadow(0 14px 10px rgba(0,0,0,.28))}}
.die-face{{position:absolute;width:110px;height:110px;border-radius:16px;display:flex;align-items:center;justify-content:center;backface-visibility:visible}}
.f-front {{background:#fffef5;border:2.5px solid #d4c9a0;transform:translateZ(55px)}}
.f-back  {{background:#eeeee0;border:2.5px solid #c8bfa0;transform:rotateY(180deg) translateZ(55px)}}
.f-right {{background:#f6f5e9;border:2.5px solid #ccc2a0;transform:rotateY(90deg) translateZ(55px)}}
.f-left  {{background:#f3f2e5;border:2.5px solid #ccc2a0;transform:rotateY(-90deg) translateZ(55px)}}
.f-top   {{background:#fdfcf4;border:2.5px solid #d0c8a5;transform:rotateX(-90deg) translateZ(55px)}}
.f-bottom{{background:#e8e8dc;border:2.5px solid #c5bc9a;transform:rotateX(90deg) translateZ(55px)}}
.face-pips{{display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(3,1fr);width:82px;height:82px;place-items:center}}
.pip{{display:block;width:15px;height:15px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#3a3a5c,#0d0d1a);box-shadow:inset 0 1px 2px rgba(255,255,255,.15),0 2px 4px rgba(0,0,0,.45)}}
</style>
<div class="dice-wrap">
  {_die_html("die1", v1)}
  {_die_html("die2", v2)}
</div>
<script>
const FACE_ROT={{1:[0,0],2:[0,-90],3:[90,0],4:[-90,0],5:[0,90],6:[0,180]}};
const animate={anim_js};
const duration=1800;
function easeOut(t){{return 1-Math.pow(1-t,3);}}
function rollDie(el,value){{
  const[tx,ty]=FACE_ROT[value];
  const endX=720+tx,endY=1080+ty;
  const t0=performance.now();
  function frame(now){{
    const t=Math.min((now-t0)/duration,1),e=easeOut(t);
    el.style.transform=`rotateX(${{endX*e}}deg) rotateY(${{endY*e}}deg)`;
    if(t<1)requestAnimationFrame(frame);
  }}
  requestAnimationFrame(frame);
}}
function showFace(el,value){{
  const[tx,ty]=FACE_ROT[value];
  el.style.transform=`rotateX(${{tx}}deg) rotateY(${{ty}}deg)`;
}}
const die1=document.getElementById('die1');
const die2=document.getElementById('die2');
const v1=parseInt(die1.dataset.value);
const v2=parseInt(die2.dataset.value);
if(animate){{rollDie(die1,v1);rollDie(die2,v2);}}
else{{showFace(die1,v1);showFace(die2,v2);}}
</script>
"""
    components.html(html, height=160)


# ── page ────────────────────────────────────────────────────────────────────────

st.title("🎲 Dice & Weather")

# ── DICE ────────────────────────────────────────────────────────────────────────
st.header("Roll the Dice")

if "roll_values" not in st.session_state:
    st.session_state.roll_values = (1, 1)
if "roll_count" not in st.session_state:
    st.session_state.roll_count = 0
if "just_rolled" not in st.session_state:
    st.session_state.just_rolled = False

if st.button("🎲 Roll!", use_container_width=True):
    st.session_state.roll_values = (random.randint(1, 6), random.randint(1, 6))
    st.session_state.roll_count += 1
    st.session_state.just_rolled = True
else:
    st.session_state.just_rolled = False

v1, v2 = st.session_state.roll_values
dice_component(v1, v2, animate=st.session_state.just_rolled)

if st.session_state.roll_count > 0:
    c1, c2, c3 = st.columns(3)
    c1.metric("Die 1", v1)
    c2.metric("Die 2", v2)
    c3.metric("Sum", v1 + v2)

st.divider()

# ── WEATHER ─────────────────────────────────────────────────────────────────────
st.header("🌡️ Current Temperature")
st.caption("Powered by Open-Meteo — no API key needed")

with st.form("weather_form"):
    city = st.text_input(
        "City", placeholder="e.g. Prague, London, Tokyo",
        label_visibility="collapsed",
    )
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
