import logging
import requests
from config import Config

log = logging.getLogger(__name__)

def get_weather(city):
    if not Config.OWM_API_KEY:
        return {"ok": False, "speech": "Weather service is not configured. Set OWM_API_KEY in .env."}
    try:
        r = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": city, "appid": Config.OWM_API_KEY, "units": "metric"},
            timeout=6,
        )
        r.raise_for_status()
        d = r.json()
        temp = d["main"]["temp"]
        desc = d["weather"][0]["description"]
        return {"ok": True, "speech": f"It is {temp:.0f}°C in {city} with {desc}."}
    except requests.HTTPError:
        if r.status_code == 404:
            return {"ok": False, "speech": f"I couldn't find weather for {city}."}
        return {"ok": False, "speech": "Weather service error."}
    except Exception as e:
        log.error("Weather error: %s", e)
        return {"ok": False, "speech": "Sorry, I couldn't fetch the weather."}