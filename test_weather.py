import pytest
from weather_client import WeatherApp

@pytest.fixture
def app(tmp_path):
    # Use a temporary database file for testing
    db_file = tmp_path / "test_weather.db"
    client = WeatherApp(db_name=str(db_file))
    yield client
    client.close()

def test_db_initialization(app):
    cursor = app.db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='weather'")
    assert cursor.fetchone() is not None

def test_fetch_weather_mock(app, mocker):
    # Mock the API response to avoid real network calls
    mock_get = mocker.patch('requests.Session.get')
    mock_get.return_value.json.return_value = {
        "current_weather": {"temperature": 22.5}
    }
    mock_get.return_value.status_code = 200

    result = app.fetch_weather("Berlin")
    assert result["temperature"] == 22.5