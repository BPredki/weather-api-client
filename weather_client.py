import requests
import sqlite3
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

class WeatherApp:
    def __init__(self, db_name="weather_cache.db"):
        self.db = sqlite3.connect(db_name)
        self._prepare_db()
        self.session = self._get_session()

    def _get_session(self):
        session = requests.Session()
        # Retry 3 times on common server errors
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        return session

    def _prepare_db(self):
        query = """
        CREATE TABLE IF NOT EXISTS weather (
            city TEXT PRIMARY KEY,
            temp REAL,
            description TEXT
        )
        """
        self.db.execute(query)
        self.db.commit()

    def fetch_weather(self, city):
        """Fetches weather from a public API (no-key required for this example)."""
        url = f"https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current_weather=true"
        response = self.session.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()["current_weather"]
        
        # Save to SQL
        self.db.execute(
            "INSERT OR REPLACE INTO weather VALUES (?, ?, ?)",
            (city, data["temperature"], "Clear/Cloudy")
        )
        self.db.commit()
        return data

    def close(self):
        self.db.close()