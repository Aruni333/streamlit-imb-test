import { useState } from 'react';
import './WeatherLookup.css';

const API_BASE = process.env.REACT_APP_API_URL || '';

const ICON_URL = (icon) => `https://openweathermap.org/img/wn/${icon}@2x.png`;

export default function WeatherLookup() {
  const [city, setCity] = useState('');
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchWeather = async () => {
    const trimmed = city.trim();
    if (!trimmed) return;

    setLoading(true);
    setError('');
    setWeather(null);

    try {
      const res = await fetch(
        `${API_BASE}/api/weather?city=${encodeURIComponent(trimmed)}`
      );
      const data = await res.json();

      if (!res.ok) {
        setError(data.error || 'Failed to fetch weather data.');
      } else {
        setWeather(data);
      }
    } catch {
      setError('Network error — check your connection and try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') fetchWeather();
  };

  return (
    <div className="card weather-lookup">
      <h2>Current Temperature</h2>

      <div className="weather-input-row">
        <input
          type="text"
          className="city-input"
          value={city}
          onChange={(e) => setCity(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Enter city name (e.g. Prague, Tokyo…)"
          disabled={loading}
          autoComplete="off"
          spellCheck="false"
        />
        <button
          className="btn-weather"
          onClick={fetchWeather}
          disabled={loading || !city.trim()}
        >
          {loading ? 'Loading…' : 'Get Temperature'}
        </button>
      </div>

      {error && <p className="weather-error">{error}</p>}

      {weather && (
        <div className="weather-result">
          {weather.icon && (
            <img
              src={ICON_URL(weather.icon)}
              alt={weather.description}
              className="weather-icon"
            />
          )}
          <div className="weather-city-name">
            {weather.city}, {weather.country}
          </div>
          <div className="weather-temp">{weather.temperature}°C</div>
          <div className="weather-meta">
            <span>{weather.description}</span>
            <span>Feels like {weather.feels_like}°C</span>
            <span>Humidity {weather.humidity}%</span>
          </div>
        </div>
      )}
    </div>
  );
}
