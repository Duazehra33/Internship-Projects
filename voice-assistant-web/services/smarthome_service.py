import json
import re
import threading
from config import Config

_lock = threading.Lock()

def _load():
    with open(Config.DEVICES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def _save(data):
    with open(Config.DEVICES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def list_devices():
    return _load()["devices"]

def set_device(device_id, state):
    with _lock:
        data = _load()
        for d in data["devices"]:
            if d["id"] == device_id:
                d["state"] = state
                _save(data)
                return {"ok": True, "device": d}
        return {"ok": False, "error": "not found"}

def handle_text(text):
    t = text.lower()
    devices = _load()["devices"]
    if "thermostat" in t:
        m = re.search(r"(\d+)", t)
        if m:
            set_device("thermostat", m.group(1))
            return {"ok": True, "speech": f"Thermostat set to {m.group(1)}°C."}
        return {"ok": True, "speech": "Specify a temperature, e.g. 'set thermostat to 24'."}
    target = "on" if any(w in t for w in ("on", "start", "activate")) else (
             "off" if any(w in t for w in ("off", "stop", "deactivate")) else None)
    if target is None:
        return {"ok": True, "speech": "Say 'on' or 'off'."}
    matched = [d for d in devices if d["type"] in ("light", "fan") and d["type"] in t]
    if not matched and "light" in t:
        matched = [d for d in devices if d["type"] == "light"]
    if not matched and "fan" in t:
        matched = [d for d in devices if d["type"] == "fan"]
    if not matched:
        return {"ok": True, "speech": "No matching device."}
    for d in matched:
        set_device(d["id"], target)
    return {"ok": True, "speech": f"Turned {target} {', '.join(d['name'] for d in matched)}."}