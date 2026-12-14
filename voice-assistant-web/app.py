# ===================================================================
# AURA AI — Final Fixed Version
# Sidebar: 340px, always visible, independently scrollable
# ===================================================================

import io
import re
import os
import json
import base64
import sqlite3
import uuid
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components
import requests

# ------------------------------------------------------------------
# 1. PAGE CONFIG
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Aura AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# 2. CONFIG (embedded)
# ------------------------------------------------------------------
OWM_API_KEY   = os.getenv("OWM_API_KEY", "")
SMTP_USER     = os.getenv("SMTP_USER", "")
SMTP_PASS     = os.getenv("SMTP_PASS", "")
DEEPL_API_KEY = "1f8277eb-0711-4c4e-bd1a-7d15e22a1066:fx"

# ------------------------------------------------------------------
# 3. FILE PATHS + DB INIT
# ------------------------------------------------------------------
DB_FILE      = "voice_history.db"
DEVICES_FILE = "smart_devices.json"
UPLOAD_DIR   = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""CREATE TABLE IF NOT EXISTS voice_history
                    (id TEXT PRIMARY KEY, filename TEXT,
                     transcription TEXT, timestamp TEXT)""")
    conn.commit()
    conn.close()
init_db()

def save_voice_record(text, audio_bytes):
    rid   = str(uuid.uuid4())
    fpath = os.path.join(UPLOAD_DIR, f"{rid}.wav")
    with open(fpath, "wb") as f:
        f.write(audio_bytes)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = sqlite3.connect(DB_FILE)
    conn.execute("INSERT INTO voice_history VALUES (?, ?, ?, ?)",
                 (rid, fpath, text, ts))
    conn.commit()
    conn.close()

def get_voice_history():
    try:
        conn = sqlite3.connect(DB_FILE)
        rows = conn.execute(
            "SELECT filename, transcription, timestamp "
            "FROM voice_history ORDER BY timestamp DESC LIMIT 5"
        ).fetchall()
        conn.close()
        return rows
    except Exception:
        return []

def clear_all_voice_records():
    conn = sqlite3.connect(DB_FILE)
    for (fp,) in conn.execute("SELECT filename FROM voice_history").fetchall():
        if os.path.exists(fp):
            try: os.remove(fp)
            except Exception: pass
    conn.execute("DELETE FROM voice_history")
    conn.commit()
    conn.close()

# ------------------------------------------------------------------
# 4. INTENTS
# ------------------------------------------------------------------
INTENTS = {
    "greeting":  ["hello", "hi", "hey", "good morning", "good evening"],
    "time":      ["what time", "current time", "tell me the time", "time please"],
    "date":      ["what date", "today's date", "what day", "date today"],
    "search":    ["search for", "search", "look up", "google", "find information"],
    "open_site": ["open youtube", "open google", "open gmail", "open github",
                  "open wikipedia", "open maps", "open stack overflow"],
    "email":     ["send email", "send an email", "compose email"],
    "smarthome": ["turn on the light", "turn off the light", "lights on",
                  "lights off", "turn on the fan", "turn off the fan"],
    "exit":      ["exit", "quit", "goodbye", "bye"],
}

def classify(text):
    t = (text or "").lower()
    best, best_score = "unknown", 0.0
    for tag, patterns in INTENTS.items():
        for p in patterns:
            if p in t:
                sc = len(p) / max(len(t), 1)
                if sc > best_score:
                    best, best_score = tag, sc
    return best, best_score

# ------------------------------------------------------------------
# 5. SMART HOME
# ------------------------------------------------------------------
DEFAULT_DEVICES = {
    "devices": [
        {"id": "living_light",  "name": "Living Room Light", "type": "light",      "state": "off"},
        {"id": "bedroom_light", "name": "Bedroom Light",      "type": "light",      "state": "off"},
        {"id": "kitchen_fan",   "name": "Kitchen Fan",        "type": "fan",        "state": "off"},
        {"id": "thermostat",    "name": "Thermostat",         "type": "thermostat", "state": "22"},
    ]
}

def load_devices():
    if not os.path.exists(DEVICES_FILE):
        with open(DEVICES_FILE, "w") as f:
            json.dump(DEFAULT_DEVICES, f, indent=2)
    with open(DEVICES_FILE) as f:
        return json.load(f)["devices"]

def save_devices(devices):
    with open(DEVICES_FILE, "w") as f:
        json.dump({"devices": devices}, f, indent=2)

def set_device_state(device_id, state):
    devs = load_devices()
    for d in devs:
        if d["id"] == device_id:
            d["state"] = state
            save_devices(devs)
            return True
    return False

def handle_smarthome_text(text):
    t = text.lower()
    if "thermostat" in t:
        m = re.search(r"(\d+)", t)
        if m:
            set_device_state("thermostat", m.group(1))
            return f"Thermostat set to {m.group(1)}°C."
        return "Please specify a temperature."
    target = "on" if "on" in t else ("off" if "off" in t else None)
    if not target:
        return "Say on or off."
    devs = load_devices()
    matched = [d for d in devs if d["type"] in ("light", "fan") and d["type"] in t]
    if not matched and "light" in t:
        matched = [d for d in devs if d["type"] == "light"]
    if not matched and "fan" in t:
        matched = [d for d in devs if d["type"] == "fan"]
    if not matched:
        return "No matching device found."
    for d in matched:
        set_device_state(d["id"], target)
    return f"Turned {target} {', '.join(d['name'] for d in matched)}."

# ------------------------------------------------------------------
# 6. WEATHER
# ------------------------------------------------------------------
def get_weather(city):
    if not OWM_API_KEY:
        return f"(No API key) Assuming it's sunny and 25°C in {city}."
    try:
        r = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": city, "appid": OWM_API_KEY, "units": "metric"},
            timeout=8,
        )
        r.raise_for_status()
        d = r.json()
        return f"It is {d['main']['temp']:.0f}°C in {city} with {d['weather'][0]['description']}."
    except Exception:
        return f"Could not fetch weather for {city}."

# ------------------------------------------------------------------
# 7. CSS — BULLETPROOF SIDEBAR LAYOUT (Streamlit 1.30–1.41+)
# ------------------------------------------------------------------
def b64_file(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

bg_b64 = b64_file("static/background.png")
bg_css = (
    f"background: linear-gradient(rgba(15,23,42,0.88),rgba(30,27,75,0.94)),"
    f"url('data:image/png;base64,{bg_b64}') !important;"
    f"background-size: cover !important; background-position: center !important;"
    f"background-attachment: fixed !important;"
    if bg_b64 else
    "background: linear-gradient(135deg,#0f172a 0%,#1e1b4b 100%);"
)

st.markdown(
    '<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">',
    unsafe_allow_html=True,
)

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

    /* ---------- GLOBAL: DISABLE ANIMATIONS ---------- */
    *, *::before, *::after {{
        animation: none !important;
        transition: none !important;
        scroll-behavior: auto !important;
    }}

    html, body, [class*="css"] {{ font-family: 'Outfit', sans-serif; }}
    .stApp {{ {bg_css} color: #f8fafc; }}
    h1, h2, h3 {{ color: #fff; font-weight: 700; letter-spacing: 1px; }}

    /* ================================================================
       SIDEBAR FIX — LOCK WIDTH, REMOVE COLLAPSE TRANSFORM
       Targets both Streamlit's outer <section> and inner content div.
       ================================================================ */
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] {{
        width: 340px !important;
        min-width: 340px !important;
        max-width: 340px !important;
        margin-left: 0 !important;
        transform: none !important;
        background-color: rgba(11, 17, 32, 0.97) !important;
        border-right: 1px solid rgba(236, 72, 153, 0.3) !important;
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        position: relative !important;
        z-index: 999990 !important;
        overflow: visible !important;
    }}

    /* Inner content wrapper — scrolls independently */
    [data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"],
    section[data-testid="stSidebar"] > div:first-child {{
        width: 340px !important;
        min-width: 340px !important;
        max-width: 340px !important;
        height: 100vh !important;
        max-height: 100vh !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        padding: 16px 16px 120px 16px !important;
        box-sizing: border-box !important;
        transform: none !important;
        margin-left: 0 !important;
    }}

    /* Clean, thin scrollbar */
    [data-testid="stSidebar"]::-webkit-scrollbar,
    [data-testid="stSidebar"] > div::-webkit-scrollbar {{
        width: 4px;
    }}
    [data-testid="stSidebar"]::-webkit-scrollbar-thumb,
    [data-testid="stSidebar"] > div::-webkit-scrollbar-thumb {{
        background: rgba(236, 72, 153, 0.5);
        border-radius: 10px;
    }}

    /* Keep the sidebar toggle button visible and clickable */
    button[data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapseButton"] {{
        display: inline-flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        z-index: 1000000 !important;
        color: #ec4899 !important;
    }}

    /* ---------- MAIN AREA ---------- */
    [data-testid="stAppViewContainer"] > .main,
    .main {{
        margin-left: 0 !important;
        padding-left: 0 !important;
    }}
    .main .block-container,
    [data-testid="stAppViewContainer"] .block-container {{
        padding-top: 1.5rem !important;
        padding-bottom: 6rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 100% !important;
    }}

    /* ---------- GLASS PANELS ---------- */
    .glass-panel {{
        background: rgba(30,41,59,0.62);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 22px;
        box-shadow: 0 10px 40px -10px rgba(0,0,0,0.6);
        margin-bottom: 20px;
    }}

    /* ---------- INPUTS ---------- */
    .stTextInput>div>div>input,
    .stTextArea>div>div>textarea {{
        background-color: #0f172a !important;
        color: #fff !important;
        border-radius: 10px !important;
        border: 1px solid #475569 !important;
        font-size: 1.05rem;
        padding: 12px;
    }}
    .stTextInput>div>div>input:focus,
    .stTextArea>div>div>textarea:focus {{
        border: 1px solid #ec4899 !important;
        box-shadow: 0 0 0 2px rgba(236,72,153,0.3) !important;
    }}

    /* ---------- BUTTONS ---------- */
    .stButton>button {{
        background: linear-gradient(135deg, #ec4899, #8b5cf6) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.6rem 1.2rem !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        box-shadow: 0 4px 15px rgba(139,92,246,0.3) !important;
        white-space: normal !important;
        height: auto !important;
    }}
    .stButton>button:hover {{
        background: linear-gradient(135deg, #f472b6, #a78bfa) !important;
        transform: none !important;
    }}

    /* ---------- HIDE CHROME ---------- */
    #MainMenu, footer, header[data-testid="stHeader"] {{
        visibility: hidden;
        height: 0 !important;
    }}

    .avatar-img {{
        width: 40px; height: 40px; border-radius: 12px;
        object-fit: cover; border: 2px solid #ec4899;
        box-shadow: 0 0 15px rgba(236,72,153,0.5);
    }}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# 8. SESSION STATE
# ------------------------------------------------------------------
for k, v in {
    "chat": [],
    "show_email": False,
    "tts_enabled": True,
    "trigger_url": None,
    "last_audio_hash": None,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

def add_msg(role, text, meta=None):
    st.session_state.chat.append({"role": role, "text": text, "meta": meta})

def auto_open_url(url):
    components.html(f'<script>window.open("{url}","_blank");</script>', height=0)

# ------------------------------------------------------------------
# 9. COMMAND PROCESSOR
# ------------------------------------------------------------------
SITES = {
    "youtube": "https://youtube.com", "google": "https://google.com",
    "gmail": "https://mail.google.com", "github": "https://github.com",
    "wikipedia": "https://wikipedia.org", "maps": "https://maps.google.com",
}

def process_command(text):
    text = (text or "").strip().lower()
    if not text:
        return {"speech": "Sorry, I didn't catch that.", "intent": "unknown"}

    if "weather" in text:
        m = re.search(r"(?:in|for)\s+([a-zA-Z\s]+)", text)
        city = m.group(1).strip() if m else "London"
        return {
            "speech": get_weather(city),
            "intent": "weather",
            "url": f"https://www.google.com/search?q=weather+in+{city.replace(' ','+')}",
        }

    tag, _ = classify(text)
    if tag == "time":
        return {"speech": datetime.now().strftime("The current time is %I:%M %p").lstrip("0"), "intent": "time"}
    if tag == "date":
        return {"speech": datetime.now().strftime("Today is %A, %B %d, %Y."), "intent": "date"}
    if tag == "search":
        q = text
        for t in ["search for","search","look up","google","find information","what is"]:
            if t in text:
                q = text.split(t,1)[1].strip(" .,!?")
                break
        return {"speech": f"Searching for {q}.", "intent": "search",
                "url": f"https://www.google.com/search?q={q.replace(' ','+')}"}
    if tag == "open_site":
        for name, url in SITES.items():
            if name in text:
                return {"speech": f"Opening {name}.", "intent": "open_site", "url": url}
        return {"speech": "Which site should I open?", "intent": "open_site"}
    if tag == "email":
        return {"speech": "Opening the email composer.", "intent": "email", "show_email": True}
    if tag == "smarthome":
        return {"speech": handle_smarthome_text(text), "intent": "smarthome"}
    if tag == "greeting":
        return {"speech": "Hello! How can I help you today?", "intent": "greeting"}
    if tag == "exit":
        return {"speech": "Goodbye!", "intent": "exit"}
    return {"speech": "I'm not sure how to help with that.", "intent": "unknown"}

# ------------------------------------------------------------------
# 10. SIDEBAR — FULL WIDTH 340px, ALWAYS VISIBLE
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        "<h2 style='text-align:center;color:#ec4899;font-size:2rem;margin-bottom:0;'>AURA AI</h2>"
        "<p style='text-align:center;color:#94a3b8;letter-spacing:2px;margin-top:4px;'>INTELLIGENT OS</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    # ---- DeepL Translator ----
    st.markdown("### DeepL Translator")
    trans_text = st.text_area(
        "Text to translate:", height=100,
        placeholder="Type English, Turkish, or French...",
    )
    target_lang = st.selectbox("Translate to:", ["English", "Turkish", "French"])
    lang_codes = {"English": "EN", "Turkish": "TR", "French": "FR"}
    fb_codes   = {"English": "en", "Turkish": "tr", "French": "fr"}

    if st.button("Translate Now", use_container_width=True, key="btn_deepl"):
        if not trans_text.strip():
            st.warning("Enter some text first.")
        else:
            translated = None
            err = None
            try:
                url = "https://api-free.deepl.com/v2/translate"
                headers = {
                    "Authorization": f"DeepL-Auth-Key {DEEPL_API_KEY}",
                    "Content-Type": "application/x-www-form-urlencoded",
                }
                data = {"text": trans_text, "target_lang": lang_codes[target_lang]}
                sess = requests.Session()
                sess.trust_env = False
                with st.spinner("Connecting to DeepL..."):
                    resp = sess.post(url, headers=headers, data=data, timeout=20)
                if resp.status_code == 200:
                    translated = resp.json()["translations"][0]["text"]
                else:
                    err = f"DeepL status {resp.status_code}"
            except Exception as e:
                err = f"DeepL error: {e}"

            if translated is None:
                try:
                    with st.spinner("DeepL unreachable — using fallback..."):
                        mm = requests.get(
                            "https://api.mymemory.translated.net/get",
                            params={"q": trans_text, "langpair": f"auto|{fb_codes[target_lang]}"},
                            timeout=15,
                        )
                    if mm.status_code == 200:
                        translated = mm.json()["responseData"]["translatedText"]
                        st.caption("(Fallback translator used)")
                except Exception as e2:
                    err = f"{err} | Fallback failed: {e2}"

            if translated:
                st.success("Translation Complete:")
                st.info(translated)
                add_msg("user", f"Translate to {target_lang}: {trans_text}")
                add_msg("assistant", f"Translation ({target_lang}): {translated}")
            else:
                st.error(f"Translation failed: {err}")

    st.divider()

    # ---- Settings ----
    st.markdown("### Settings")
    st.session_state.tts_enabled = st.toggle(
        "Enable Voice Responses", value=st.session_state.tts_enabled
    )

    st.divider()

    # ---- Voice History ----
    st.markdown("### Voice History")
    hist = get_voice_history()
    if not hist:
        st.caption("No recordings yet.")
    else:
        for i, (fpath, trans, ts) in enumerate(hist):
            with st.expander(f"Recording {i+1} — {ts}"):
                if os.path.exists(fpath):
                    st.audio(fpath, format="audio/wav")
                st.caption(f"Transcript: {trans}")
        if st.button("Clear All Recordings", use_container_width=True, key="btn_clear_rec"):
            clear_all_voice_records()
            st.rerun()

    st.divider()
    if st.button("Clear Chat History", use_container_width=True, key="btn_clear_chat"):
        st.session_state.chat = []
        st.rerun()

# ------------------------------------------------------------------
# 11. MAIN AREA — BALANCED TWO-COLUMN LAYOUT
# ------------------------------------------------------------------
col_main, col_side = st.columns([2.3, 1.2], gap="large")

with col_main:
    st.markdown("<h1 style='font-size:2.5rem;margin-bottom:0;'>Welcome back, Commander.</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94a3b8;font-size:1.1rem;'>How can I assist you today?</p>", unsafe_allow_html=True)

    st.markdown("<p style='color:#cbd5e1;font-weight:600;'>QUICK ACTIONS</p>", unsafe_allow_html=True)
    qa = ["What time is it?", "Weather in Tokyo", "Open YouTube", "Search for Python"]
    cols = st.columns(4)
    for i, q in enumerate(qa):
        with cols[i]:
            if st.button(q, key=f"qa_{i}", use_container_width=True):
                add_msg("user", q)
                res = process_command(q)
                add_msg("assistant", res["speech"], f"Intent: {res['intent']}")
                if res.get("url"):
                    st.session_state.trigger_url = res["url"]
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    chat_box = st.container(height=500)
    with chat_box:
        for m in st.session_state.chat:
            if m["role"] == "user":
                st.markdown(
                    f'<div class="d-flex justify-content-end mb-3">'
                    f'<div style="background:#8b5cf6;color:#fff;padding:14px 20px;'
                    f'border-radius:16px 16px 4px 16px;max-width:80%;">{m["text"]}</div></div>',
                    unsafe_allow_html=True,
                )
            else:
                av = b64_file("static/avatar.png")
                img = f'<img src="data:image/png;base64,{av}" class="avatar-img">' if av else ""
                meta = (f"<div style='font-size:0.75rem;color:#ec4899;margin-top:5px;'>"
                        f"{m.get('meta','')}</div>") if m.get("meta") else ""
                st.markdown(
                    f'<div class="d-flex justify-content-start mb-3 gap-3">{img}'
                    f'<div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);'
                    f'color:#f8fafc;padding:14px 20px;border-radius:4px 16px 16px 16px;max-width:80%;">'
                    f'{m["text"]}{meta}</div></div>',
                    unsafe_allow_html=True,
                )

    st.markdown("<br>", unsafe_allow_html=True)
    with st.form("chat_form", clear_on_submit=True):
        c1, c2 = st.columns([5, 1])
        with c1:
            user_text = st.text_input(
                "Message...", placeholder="Type a command...",
                label_visibility="collapsed", key="chat_input"
            )
        with c2:
            sent = st.form_submit_button("Send", use_container_width=True)
    if sent and user_text.strip():
        add_msg("user", user_text)
        res = process_command(user_text)
        add_msg("assistant", res["speech"], f"Intent: {res['intent']}")
        if res.get("url"): st.session_state.trigger_url = res["url"]
        if res.get("show_email"): st.session_state.show_email = True
        st.rerun()

with col_side:
    # Use proper st.container(border=True) so Streamlit doesn't break layout
    with st.container(border=True):
        st.markdown("### Voice Command")
        if hasattr(st, "audio_input"):
            audio = st.audio_input("Record", label_visibility="collapsed", key="voice_rec")
            if audio is not None:
                ab = audio.read()
                h = hash(ab)
                if h != st.session_state.last_audio_hash:
                    st.session_state.last_audio_hash = h
                    try:
                        import speech_recognition as sr
                        rec = sr.Recognizer()
                        with sr.AudioFile(io.BytesIO(ab)) as src:
                            au = rec.record(src)
                        text = rec.recognize_google(au).lower()
                    except Exception:
                        text = "(transcription unavailable)"
                    save_voice_record(text, ab)
                    add_msg("user", f"🎤 {text}")
                    res = process_command(text)
                    add_msg("assistant", res["speech"], f"Intent: {res['intent']}")
                    if res.get("url"): st.session_state.trigger_url = res["url"]
                    st.rerun()
        else:
            st.warning("Upgrade Streamlit for audio input.")

    if st.session_state.show_email:
        with st.container(border=True):
            st.markdown("### Send Email")
            with st.form("email_form"):
                to   = st.text_input("Recipient", key="em_to")
                subj = st.text_input("Subject", key="em_subj")
                body = st.text_area("Message", height=100, key="em_body")
                c1, c2 = st.columns(2)
                with c1: snd = st.form_submit_button("Send", use_container_width=True)
                with c2: cnl = st.form_submit_button("Cancel", use_container_width=True)
            if cnl:
                st.session_state.show_email = False
                st.rerun()
            if snd:
                st.info("Email sending requires SMTP credentials in environment variables.")

    with st.container(border=True):
        st.markdown("### Smart Devices")
        devices = load_devices()
        for d in devices:
            if d["type"] == "thermostat":
                st.markdown(f"**{d['name']}**")
                temp = st.slider(
                    "Temperature °C", 16, 30,
                    int(d["state"]) if str(d["state"]).isdigit() else 22,
                    key=f"t_{d['id']}",
                )
                if str(temp) != str(d["state"]):
                    set_device_state(d["id"], str(temp))
                    st.rerun()
                st.divider()
            else:
                st.markdown(f"**{d['name']}**")
                on = (d["state"] == "on")
                val = st.toggle("Power", value=on, key=f"tg_{d['id']}")
                if val != on:
                    set_device_state(d["id"], "on" if val else "off")
                    st.rerun()

# ------------------------------------------------------------------
# 12. AUTO-OPEN URL + TTS
# ------------------------------------------------------------------
if st.session_state.trigger_url:
    auto_open_url(st.session_state.trigger_url)
    st.session_state.trigger_url = None

if st.session_state.tts_enabled and st.session_state.chat:
    last = next((m["text"] for m in reversed(st.session_state.chat) if m["role"] == "assistant"), "")
    if last:
        safe = last.replace('"', '').replace("'", "").replace("\n", " ")
        components.html(
            f'<script>const u=new SpeechSynthesisUtterance("{safe}");'
            f'u.lang="en-US";window.speechSynthesis.speak(u);</script>',
            height=0,
        )