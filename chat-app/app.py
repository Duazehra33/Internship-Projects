"""
Krew — Your people. Your Krew.
===============================
Bootstrap 5 UI · Sora + Plus Jakarta Sans + JetBrains Mono · Indigo → Pink brand.

Features:
  • 📎 File attachments (images, PDFs, docs)
  • 🔗 Auto link detection + clickable previews
  • 📍 Location sharing (manual text/link input)
  • 📊 Live polls with real-time voting
  • 🎙️ Voice notes (upload + inline playback)
  • 😀 Rich emoji system (shortcuts, picker, reactions)
  • 🎨 Bootstrap 5 grid, cards, buttons, badges, alerts
  • ✍️ Trendy fonts: Sora (display) + Plus Jakarta Sans (body) + JetBrains Mono

Run:  streamlit run app.py
"""

import streamlit as st
import sqlite3
import hashlib
import os
import re
import json
import uuid
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# ------------------------------------------------------------------
# 0. Storage setup
# ------------------------------------------------------------------
DB_FILE = "krew.db"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ------------------------------------------------------------------
# 1. Page config
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Krew — Your people. Your Krew.",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# 2. Bootstrap 5 + Trendy Fonts + Krew theme
# ------------------------------------------------------------------
st.markdown("""
<!-- ============= BOOTSTRAP 5 CDN ============= -->
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">

<!-- ============= TRENDY FONTS ============= -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800;900&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">

<style>
    /* ---------- Krew Design Tokens ---------- */
    :root {
        --krew-primary:   #6366f1;
        --krew-primary-2: #818cf8;
        --krew-accent:    #ec4899;
        --krew-accent-2:  #f472b6;
        --krew-bg:        #0f172a;
        --krew-bg-2:      #1e1b4b;
        --krew-surface:   rgba(30, 41, 59, 0.55);
        --krew-border:    rgba(255, 255, 255, 0.10);
        --krew-text:      #f8fafc;
        --krew-muted:     #94a3b8;
        --krew-radius:    18px;
        --krew-shadow:    0 10px 40px -10px rgba(0, 0, 0, 0.6);
    }

    /* =========================================================
       FORCE FONTS EVERYWHERE
       ========================================================= */
    html, body,
    .stApp,
    .stApp *,
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] *,
    [class*="css"],
    [class*="stMarkdown"],
    [class*="stText"],
    p, span, label, div, li, a, input, textarea, button, select {
        font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }

    h1, h2, h3, h4, h5, h6,
    .krew-display, .krew-h1, .krew-h2, .krew-h3,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        font-family: 'Sora', sans-serif !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }

    code, pre, .krew-mono, .chat-meta, .chat-meta-user {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* =========================================================
       GLOBAL TEXT COLOR
       ========================================================= */
    .stApp, .stApp p, .stApp label, .stApp div, .stApp li {
        color: var(--krew-text);
    }

    /* ---------- App background ---------- */
    .stApp {
        background:
            radial-gradient(circle at 10% 0%, rgba(99,102,241,0.22), transparent 45%),
            radial-gradient(circle at 90% 100%, rgba(236,72,153,0.20), transparent 45%),
            linear-gradient(135deg, #0f172a 0%, #1e1b4b 55%, #2a0f3a 100%);
        background-attachment: fixed;
    }

    #MainMenu, footer, header { visibility: hidden; height: 0; }
    .block-container { padding-top: 1.4rem !important; max-width: 1320px; }
    h1, h2, h3, h4, h5 { color: #ffffff !important; }

    /* =========================================================
       SIDEBAR
       ========================================================= */
    [data-testid="stSidebar"] {
        background: #0a0e1a !important;
        border-right: 1px solid var(--krew-border);
    }
    [data-testid="stSidebar"] * { color: var(--krew-text) !important; }

    /* =========================================================
       INPUT WIDGETS
       ========================================================= */
    .stTextInput>div>div>input, .stTextArea textarea {
        background-color: rgba(15,23,42,0.9) !important;
        color: #ffffff !important;
        border-radius: 10px !important;
        border: 1px solid rgba(148,163,184,0.4) !important;
    }
    .stTextInput>div>div>input::placeholder, .stTextArea textarea::placeholder {
        color: #94a3b8 !important;
    }
    .stTextInput>div>div>input:focus, .stTextArea textarea:focus {
        border-color: var(--krew-accent) !important;
        box-shadow: 0 0 0 2px rgba(236,72,153,0.3) !important;
    }

    /* =========================================================
       BUTTONS
       ========================================================= */
    .stButton>button, .stFormSubmitButton>button, .stDownloadButton>button {
        background: linear-gradient(135deg, var(--krew-primary), var(--krew-accent)) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.55rem 1.1rem !important;
        font-weight: 700 !important;
        font-family: 'Sora', sans-serif !important;
        box-shadow: 0 4px 15px rgba(99,102,241,0.35) !important;
        width: 100%;
    }
    .stButton>button:hover, .stFormSubmitButton>button:hover {
        background: linear-gradient(135deg, var(--krew-primary-2), var(--krew-accent-2)) !important;
        transform: translateY(-2px) !important;
    }
    .stButton>button *, .stFormSubmitButton>button * { color: #fff !important; }

    .emoji-grid .stButton>button {
        padding: 0.25rem 0.4rem !important;
        font-size: 1.3rem !important;
        background: rgba(255,255,255,0.05) !important;
        box-shadow: none !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        font-family: system-ui !important;
    }
    .emoji-grid .stButton>button:hover {
        background: linear-gradient(135deg, var(--krew-primary), var(--krew-accent)) !important;
    }

    /* =========================================================
       CARDS & BADGES
       ========================================================= */
    .glass-panel {
        background: var(--krew-surface) !important;
        border: 1px solid var(--krew-border) !important;
        border-radius: var(--krew-radius) !important;
        backdrop-filter: blur(18px);
        box-shadow: var(--krew-shadow);
        margin-bottom: 1.2rem;
    }
    .badge-krew {
        background: linear-gradient(135deg, var(--krew-primary), var(--krew-accent));
        color: #fff !important; padding: 5px 10px; border-radius: 999px;
        font-size: 0.72rem; font-weight: 700;
    }
    .badge-soft {
        background: rgba(99,102,241,0.18); border: 1px solid rgba(99,102,241,0.5);
        color: #c7d2fe !important; padding: 4px 10px; border-radius: 999px;
        font-size: 0.72rem; font-weight: 600;
    }

    /* =========================================================
       HERO / LOGO
       ========================================================= */
    .krew-logo { display: flex; align-items: center; gap: 12px; }
    .krew-mark { position: relative; width: 44px; height: 44px; flex-shrink: 0; }
    .krew-bubble {
        position: absolute; width: 26px; height: 26px; border-radius: 8px;
        background: linear-gradient(135deg, var(--krew-primary), var(--krew-accent));
    }
    .krew-bubble.a { top: 0; left: 0; }
    .krew-bubble.b { bottom: 0; right: 0; opacity: 0.85; }

    .krew-title {
        font-family: 'Sora', sans-serif; font-weight: 900; font-size: 2.6rem;
        background: linear-gradient(90deg, #818cf8, #ec4899, #818cf8);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .krew-tagline { color: #c7d2fe !important; font-size: 0.95rem; margin: 2px 0 0; }

    /* =========================================================
       CHAT BUBBLES
       ========================================================= */
    .chat-bubble-user {
        background: linear-gradient(135deg, var(--krew-primary), var(--krew-accent));
        color: #fff !important; padding: 12px 18px;
        border-radius: 16px 16px 4px 16px;
        max-width: 78%; margin-left: auto; margin-bottom: 4px;
    }
    .chat-bubble-user * { color: #fff !important; }
    
    .chat-bubble-other {
        background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1);
        color: #f8fafc !important; padding: 12px 18px;
        border-radius: 4px 16px 16px 16px;
        max-width: 78%; margin-right: auto; margin-bottom: 4px;
    }
    .chat-bubble-other * { color: #f8fafc !important; }

    .chat-meta { font-size: 0.72rem; color: var(--krew-accent) !important; font-weight: 700; }
    .chat-meta-user { font-size: 0.72rem; color: #c7d2fe !important; text-align: right; font-weight: 700; }

    .link-chip {
        display: inline-block; background: rgba(236,72,153,0.12);
        border: 1px solid rgba(236,72,153,0.4); color: #f9a8d4 !important;
        padding: 3px 10px; border-radius: 999px; font-size: 0.85rem;
        text-decoration: none; margin-top: 6px;
    }

    .poll-card, .loc-card, .audio-card {
        background: rgba(15,23,42,0.85); border: 1px solid rgba(99,102,241,0.4);
        border-radius: 12px; padding: 14px 16px; margin-top: 8px;
    }
    .poll-opt { background: rgba(255,255,255,0.05); border-radius: 8px; padding: 8px 12px; margin-top: 6px; }
    .poll-bar { height: 8px; border-radius: 999px; background: linear-gradient(90deg, var(--krew-primary), var(--krew-accent)); }

    .react-row { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; margin-bottom: 10px; }
    .react-pill {
        display: inline-block; padding: 2px 8px; border-radius: 999px;
        background: rgba(99,102,241,0.2); border: 1px solid rgba(99,102,241,0.45);
        color: #c7d2fe !important; font-size: 0.78rem; font-weight: 700;
    }
    .react-pill.mine {
        background: linear-gradient(135deg, var(--krew-primary), var(--krew-accent));
        color: #fff !important; border: none;
    }

    .alert-krew {
        background: rgba(99,102,241,0.15); border: 1px solid rgba(99,102,241,0.45);
        color: #c7d2fe !important; border-radius: 12px;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 4px; background: rgba(30,41,59,0.5); padding: 4px; border-radius: 12px; }
    .stTabs [aria-selected="true"] { background: linear-gradient(135deg, var(--krew-primary), var(--krew-accent)) !important; color: #fff !important; }
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------
# 3. Emoji system
# ------------------------------------------------------------------
EMOJI_MAP = {
    ":smile:":"😊", ":laugh:":"😂", ":heart:":"❤️", ":thumbsup:":"👍",
    ":fire:":"🔥", ":rocket:":"🚀", ":wave:":"👋", ":cry:":"😢",
    ":angry:":"😡", ":cool:":"😎", ":party:":"🎉", ":think:":"🤔",
    ":heart_eyes:":"😍", ":kiss:":"😘", ":sunglasses:":"😎", ":star:":"⭐",
    ":sparkles:":"✨", ":zap:":"⚡", ":100:":"💯", ":clap:":"👏",
}
EMOJI_PALETTE = [
    "😊","😂","❤️","👍","🔥","🚀","👋","😢","😡","😎",
    "🎉","🤔","😍","🥳","😴","🙌","👏","💯","✨","⚡",
    "💜","🧡","💚","💙","🖤","🤍","🤝","🎯","🎮","🍕",
]
REACTION_CHOICES = ["❤️", "😂", "👍", "🔥", "😮", "😢", "🎉"]

def parse_emojis(text):
    for k, v in EMOJI_MAP.items(): text = text.replace(k, v)
    return text

# ------------------------------------------------------------------
# 4. Database
# ------------------------------------------------------------------
def init_db():
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, room TEXT, username TEXT, message TEXT, msg_type TEXT DEFAULT 'text', payload TEXT, timestamp TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS votes (msg_id INTEGER, username TEXT, option TEXT, PRIMARY KEY (msg_id, username))")
    c.execute("CREATE TABLE IF NOT EXISTS reactions (msg_id INTEGER, username TEXT, emoji TEXT, PRIMARY KEY (msg_id, username))")
    conn.commit(); conn.close()

init_db()

def hash_password(pw): return hashlib.sha256(pw.encode()).hexdigest()

def register_user(u, p):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    try:
        c.execute("INSERT INTO users VALUES (?, ?)", (u, hash_password(p)))
        conn.commit(); return True
    except sqlite3.IntegrityError:
        return False
    finally: conn.close()

def authenticate_user(u, p):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT password FROM users WHERE username=?", (u,))
    r = c.fetchone(); conn.close()
    return bool(r and r[0] == hash_password(p))

def save_message(room, username, message, msg_type="text", payload=None):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    ts = datetime.now().strftime("%H:%M")
    c.execute("INSERT INTO messages (room, username, message, msg_type, payload, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
              (room, username, message, msg_type, json.dumps(payload) if payload else None, ts))
    conn.commit(); conn.close()

def get_messages(room):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT id, username, message, msg_type, payload, timestamp FROM messages WHERE room=? ORDER BY id ASC", (room,))
    rows = c.fetchall(); conn.close(); return rows

def cast_vote(msg_id, username, option):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    try:
        c.execute("INSERT INTO votes VALUES (?, ?, ?)", (msg_id, username, option))
        conn.commit()
    except sqlite3.IntegrityError: pass
    conn.close()

def get_votes(msg_id):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT option, COUNT(*) FROM votes WHERE msg_id=? GROUP BY option", (msg_id,))
    rows = dict(c.fetchall()); conn.close(); return rows

def has_voted(msg_id, username):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT 1 FROM votes WHERE msg_id=? AND username=?", (msg_id, username))
    r = c.fetchone(); conn.close(); return r is not None

def toggle_reaction(msg_id, username, emoji):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT emoji FROM reactions WHERE msg_id=? AND username=?", (msg_id, username))
    row = c.fetchone()
    if row is None:
        c.execute("INSERT INTO reactions VALUES (?, ?, ?)", (msg_id, username, emoji))
    elif row[0] == emoji:
        c.execute("DELETE FROM reactions WHERE msg_id=? AND username=?", (msg_id, username))
    else:
        c.execute("UPDATE reactions SET emoji=? WHERE msg_id=? AND username=?", (emoji, msg_id, username))
    conn.commit(); conn.close()

def get_reactions(msg_id):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT emoji, COUNT(*) FROM reactions WHERE msg_id=? GROUP BY emoji", (msg_id,))
    rows = dict(c.fetchall()); conn.close(); return rows

def get_my_reaction(msg_id, username):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT emoji FROM reactions WHERE msg_id=? AND username=?", (msg_id, username))
    r = c.fetchone(); conn.close(); return r[0] if r else None

# ------------------------------------------------------------------
# 5. Helpers
# ------------------------------------------------------------------
def linkify(text):
    url_re = re.compile(r'(https?://[^\s<>"]+)')
    def repl(m):
        url = m.group(1); label = url[:42] + ("…" if len(url) > 42 else "")
        return f'<a class="link-chip" href="{url}" target="_blank" rel="noopener">🔗 {label}</a>'
    return url_re.sub(repl, text)

def save_uploaded_file(uploaded, prefix="att"):
    ext = uploaded.name.split(".")[-1].lower()
    fname = f"{prefix}_{uuid.uuid4().hex[:10]}.{ext}"
    path = os.path.join(UPLOAD_DIR, fname)
    with open(path, "wb") as f: f.write(uploaded.getbuffer())
    return {"name": uploaded.name, "path": fname, "size": uploaded.size, "mime": uploaded.type}

# ------------------------------------------------------------------
# 6. Session state
# ------------------------------------------------------------------
defaults = {
    "logged_in": False, "username": "", "current_room": "General",
    "show_poll": False, "show_loc": False, "show_voice": False,
    "show_emoji_picker": False, "emoji_insert": "",
}
for k, v in defaults.items():
    if k not in st.session_state: st.session_state[k] = v

# ------------------------------------------------------------------
# 7. Auth screen
# ------------------------------------------------------------------
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
            <div style='text-align:center; margin-top:50px;'>
                <div class='krew-logo' style='justify-content:center; margin-bottom:16px;'>
                    <div class='krew-mark'><div class='krew-bubble a'></div><div class='krew-bubble b'></div></div>
                </div>
                <h1 class='krew-title'>Krew</h1>
                <p class='krew-tagline' style='margin-top:10px; font-size:1.1rem;'>Your people. Your Krew.</p>
                <div style='margin-top:6px;'>
                    <span class='badge-soft'>💬 Live chat</span>
                    <span class='badge-soft'>📎 Files</span>
                    <span class='badge-soft'>📊 Polls</span>
                    <span class='badge-soft'>🎙️ Voice</span>
                    <span class='badge-soft'>😀 Emojis</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["Login", "Register"])
        with tab1:
            st.markdown("<div class='glass-panel p-4'>", unsafe_allow_html=True)
            lu = st.text_input("Username", key="login_user")
            lp = st.text_input("Password", type="password", key="login_pass")
            if st.button("Join the Krew", key="btn_login"):
                if authenticate_user(lu, lp):
                    st.session_state.logged_in = True
                    st.session_state.username = lu
                    st.rerun()
                else:
                    st.markdown("<div class='alert alert-krew mt-2'>❌ Invalid username or password.</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with tab2:
            st.markdown("<div class='glass-panel p-4'>", unsafe_allow_html=True)
            ru = st.text_input("Choose Username", key="reg_user")
            rp = st.text_input("Choose Password", type="password", key="reg_pass")
            if st.button("Create My Account", key="btn_reg"):
                if len(ru) < 3 or len(rp) < 4:
                    st.markdown("<div class='alert alert-krew mt-2'>⚠️ Username 3+ chars, Password 4+ chars.</div>", unsafe_allow_html=True)
                elif register_user(ru, rp):
                    st.markdown("<div class='alert alert-krew mt-2'>✅ Welcome to the Krew! Please log in.</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<div class='alert alert-krew mt-2'>❌ Username already exists.</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# 8. Main app
# ------------------------------------------------------------------
else:
    st_autorefresh(interval=2000, limit=None, key="krew_refresh")

    # ---------- SIDEBAR ----------
    with st.sidebar:
        st.markdown("""
            <div class='krew-logo' style='margin-top:8px; justify-content:center;'>
                <div class='krew-mark' style='width:34px;height:34px;'>
                    <div class='krew-bubble a' style='width:20px;height:20px;'></div>
                    <div class='krew-bubble b' style='width:20px;height:20px;'></div>
                </div>
                <span style='font-family:"Sora",sans-serif;font-weight:900;font-size:1.6rem;background:linear-gradient(90deg,#818cf8,#ec4899);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;'>Krew</span>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(f"<h3 style='text-align:center;color:#f472b6;margin-top:14px;font-family:\"Sora\",sans-serif;'>{st.session_state.username}</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;color:#818cf8;font-size:0.85rem;font-weight:700;letter-spacing:1px;'>● IN THE KREW</p>", unsafe_allow_html=True)
        st.divider()

        st.markdown("### 🏠 Krew Rooms")
        room_input = st.text_input("Join / create a room", placeholder="e.g. Gaming")
        if st.button("Switch Room"):
            if room_input.strip():
                st.session_state.current_room = room_input.strip().capitalize()
                st.rerun()
        st.markdown(f"<span class='badge-krew'>Current: {st.session_state.current_room}</span>", unsafe_allow_html=True)
        st.divider()

        st.markdown("### 🎛️ Compose")
        cA, cB = st.columns(2)
        with cA:
            if st.button("📊 Poll"):     st.session_state.show_poll  = not st.session_state.show_poll
            if st.button("🎙️ Voice"):    st.session_state.show_voice = not st.session_state.show_voice
        with cB:
            if st.button("📍 Location"): st.session_state.show_loc   = not st.session_state.show_loc

        st.divider()
        st.markdown("### 😀 Emoji Shortcuts")
        st.markdown("""
        <div style='font-size:0.88rem;color:#cbd5e1;line-height:1.7;'>
        :smile: 😊 &nbsp; :laugh: 😂<br>:heart: ❤️ &nbsp; :thumbsup: 👍<br>:fire: 🔥 &nbsp; :rocket: 🚀<br>:party: 🎉 &nbsp; :cool: 😎<br>:sparkles: ✨ &nbsp; :100: 💯
        </div>
        """, unsafe_allow_html=True)
        st.divider()
        
        if st.button("🚪 Leave Krew"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    # ---------- HEADER ----------
    st.markdown(f"""
        <div class='krew-logo' style='margin-bottom:4px;'>
            <div class='krew-mark' style='width:40px;height:40px;'>
                <div class='krew-bubble a' style='width:24px;height:24px;'></div>
                <div class='krew-bubble b' style='width:24px;height:24px;'></div>
            </div>
            <div>
                <h1 class='krew-title' style='font-size:2.2rem;'>Krew</h1>
                <p class='krew-tagline'>Your people. Your Krew.</p>
            </div>
        </div>
    """, unsafe_allow_html=True)
    st.markdown(f"<p style='color:#94a3b8;margin:8px 0 18px;font-family:\"Plus Jakarta Sans\",sans-serif;'>Live in <b style='color:#f472b6;'># {st.session_state.current_room}</b></p>", unsafe_allow_html=True)

    # ---------- 📊 POLL CREATOR ----------
    if st.session_state.show_poll:
        st.markdown("<div class='glass-panel p-4'>", unsafe_allow_html=True)
        st.markdown("<h4 class='mb-3'>📊 Create a Poll for the Krew</h4>", unsafe_allow_html=True)
        pq = st.text_input("Question", key="poll_q", placeholder="What's the Krew doing tonight?")
        pc1, pc2 = st.columns(2)
        with pc1:
            o1 = st.text_input("Option 1", key="poll_o1", placeholder="Pizza 🍕")
            o2 = st.text_input("Option 2", key="poll_o2", placeholder="Sushi 🍣")
        with pc2:
            o3 = st.text_input("Option 3 (optional)", key="poll_o3")
            o4 = st.text_input("Option 4 (optional)", key="poll_o4")
        if st.button("🚀 Launch Poll"):
            opts = [o for o in [o1, o2, o3, o4] if o.strip()]
            if pq.strip() and len(opts) >= 2:
                save_message(st.session_state.current_room, st.session_state.username, pq.strip(), "poll", {"options": opts})
                st.session_state.show_poll = False
                st.rerun()
            else:
                st.markdown("<div class='alert alert-krew mt-2'>⚠️ Need a question and at least 2 options.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------- 🎙️ VOICE RECORDER ----------
    if st.session_state.show_voice:
        st.markdown("<div class='glass-panel p-4'>", unsafe_allow_html=True)
        st.markdown("<h4 class='mb-2'>🎙️ Drop a Voice Note</h4>", unsafe_allow_html=True)
        st.caption("Record with your OS recorder or phone, then upload the audio file.")
        audio_file = st.file_uploader("Upload a voice recording (.wav/.mp3/.m4a/.ogg)", type=["wav", "mp3", "m4a", "ogg"], key="voice_up")
        caption = st.text_input("Caption (optional)", key="voice_caption", placeholder="Listen to this 🎧")
        if audio_file and st.button("📤 Send to Krew"):
            meta = save_uploaded_file(audio_file, prefix="voice")
            save_message(st.session_state.current_room, st.session_state.username, caption or "🎙️ Voice message", "audio", meta)
            st.session_state.show_voice = False
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------- 📍 LOCATION SHARER (Manual Input) ----------
    if st.session_state.show_loc:
        st.markdown("<div class='glass-panel p-4'>", unsafe_allow_html=True)
        st.markdown("<h4 class='mb-2'>📍 Share Location</h4>", unsafe_allow_html=True)
        st.caption("Enter your location details or paste a Google Maps link.")
        
        loc_label = st.text_input("Location Name", placeholder="e.g. Central Park, NY")
        loc_link = st.text_input("Google Maps Link (optional)", placeholder="https://maps.google.com/...")
        
        if st.button("📤 Share with Krew"):
            if loc_label.strip():
                payload = {"label": loc_label.strip(), "link": loc_link.strip()}
                save_message(st.session_state.current_room, st.session_state.username, loc_label.strip(), "location", payload)
                st.session_state.show_loc = False
                st.rerun()
            else:
                st.markdown("<div class='alert alert-krew mt-2'>⚠️ Please enter a location name.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------- CHAT STREAM ----------
    chat_box = st.container(height=560)
    with chat_box:
        messages = get_messages(st.session_state.current_room)
        if not messages:
            st.markdown("<div class='alert alert-krew text-center'>👋 Welcome to the Krew! Say hi below to start.</div>", unsafe_allow_html=True)

        for mid, user, msg, mtype, payload, ts in messages:
            payload = json.loads(payload) if payload else {}
            mine = (user == st.session_state.username)
            bubble_cls = "chat-bubble-user" if mine else "chat-bubble-other"
            meta_cls = "chat-meta-user" if mine else "chat-meta"
            who = "You" if mine else user

            if mtype == "text":
                html = linkify(parse_emojis(msg))
                st.markdown(f"""
                    <div class="{bubble_cls}">
                        <div class="{meta_cls}">[{ts}] {who}</div>
                        {html}
                    </div>
                """, unsafe_allow_html=True)

            elif mtype == "file":
                fname = payload.get("name", "file")
                fpath = os.path.join(UPLOAD_DIR, payload.get("path", ""))
                is_img = payload.get("mime", "").startswith("image/")
                st.markdown(f"""
                    <div class="{bubble_cls}">
                        <div class="{meta_cls}">[{ts}] {who}</div>
                        <span class="badge-krew">📎 Attachment</span>
                        <div style="margin-top:6px;font-weight:600;">{fname}</div>
                    </div>
                """, unsafe_allow_html=True)
                if os.path.exists(fpath):
                    if is_img:
                        st.image(fpath, use_column_width=True)
                    else:
                        with open(fpath, "rb") as f:
                            st.download_button(f"⬇️ Download {fname}", f, file_name=fname, key=f"dl_{mid}", use_container_width=True)

            elif mtype == "audio":
                fpath = os.path.join(UPLOAD_DIR, payload.get("path", ""))
                st.markdown(f"""
                    <div class="{bubble_cls}">
                        <div class="{meta_cls}">[{ts}] {who}</div>
                        <div class="audio-card">
                            <span class="badge-krew">🎙️ Voice note</span>
                            <div style="margin-top:6px;">{parse_emojis(msg)}</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                if os.path.exists(fpath):
                    with open(fpath, "rb") as f:
                        st.audio(f.read(), format=payload.get("mime", "audio/wav"))

            elif mtype == "location":
                label = payload.get("label", "Shared location")
                link = payload.get("link", "")
                
                link_html = ""
                if link:
                    link_html = f"<a href='{link}' target='_blank' class='link-chip'>🗺️ Open in Maps</a>"
                
                st.markdown(f"""
                    <div class="{bubble_cls}">
                        <div class="{meta_cls}">[{ts}] {who}</div>
                        <div class="loc-card">
                            <span class="badge-krew">📍 Location</span>
                            <div style="margin-top:6px;font-weight:600;">{label}</div>
                            {link_html}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            elif mtype == "poll":
                opts = payload.get("options", [])
                st.markdown(f"""
                    <div class="{bubble_cls}">
                        <div class="{meta_cls}">[{ts}] {who}</div>
                        <div class="poll-card">
                            <span class="badge-krew">📊 Poll</span>
                            <div style="margin-top:8px;font-weight:700;font-size:1.05rem;">
                                {parse_emojis(msg)}
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                votes = get_votes(mid)
                total = sum(votes.values()) or 1
                user_has_voted = has_voted(mid, st.session_state.username)
                if not user_has_voted:
                    for i, opt in enumerate(opts):
                        if st.button(f"🗳️  {opt}", key=f"vote_{mid}_{i}", use_container_width=True):
                            cast_vote(mid, st.session_state.username, opt)
                            st.rerun()
                else:
                    for opt in opts:
                        count = votes.get(opt, 0)
                        pct = int(100 * count / total)
                        st.markdown(f"""
                            <div class="poll-opt">
                                <div style="display:flex;justify-content:space-between;">
                                    <span>{opt}</span>
                                    <span style="color:#f9a8d4;font-weight:700;">{count} · {pct}%</span>
                                </div>
                                <div class="poll-bar" style="width:{pct}%;"></div>
                            </div>
                        """, unsafe_allow_html=True)
                    st.caption(f"Total votes: {sum(votes.values())} · You voted ✔")

            # ---------- Reactions ----------
            my_react = get_my_reaction(mid, st.session_state.username)
            reactions = get_reactions(mid)

            if reactions:
                pills = ""
                for emoji, count in reactions.items():
                    cls = "react-pill mine" if my_react == emoji else "react-pill"
                    pills += f"<span class='{cls}'>{emoji} {count}</span>"
                st.markdown(f"<div class='react-row'>{pills}</div>", unsafe_allow_html=True)

            react_cols = st.columns(len(REACTION_CHOICES) + 1)
            for i, emoji in enumerate(REACTION_CHOICES):
                with react_cols[i]:
                    label = f"● {emoji}" if my_react == emoji else emoji
                    if st.button(label, key=f"react_{mid}_{i}", use_container_width=True):
                        toggle_reaction(mid, st.session_state.username, emoji)
                        st.rerun()

            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    # ---------- COMPOSER ----------
    st.markdown("<div class='glass-panel p-3 mt-2'>", unsafe_allow_html=True)

    with st.expander("📎 Attach a file (image, PDF, doc…)", expanded=False):
        up = st.file_uploader("Choose a file", key="file_up", label_visibility="collapsed")
        if up and st.button("📤 Send File to Krew"):
            meta = save_uploaded_file(up)
            save_message(st.session_state.current_room, st.session_state.username, f"📎 {meta['name']}", "file", meta)
            st.rerun()

    # Emoji picker toggle
    pc1, pc2 = st.columns([1, 5])
    with pc1:
        if st.button("😀 Emoji", use_container_width=True):
            st.session_state.show_emoji_picker = not st.session_state.show_emoji_picker
    with pc2:
        if st.session_state.emoji_insert:
            st.markdown(f"<span class='badge-soft'>Staged: {st.session_state.emoji_insert}</span>", unsafe_allow_html=True)

    if st.session_state.show_emoji_picker:
        st.markdown("<div class='emoji-grid'>", unsafe_allow_html=True)
        cols = st.columns(10)
        for idx, e in enumerate(EMOJI_PALETTE):
            with cols[idx % 10]:
                if st.button(e, key=f"pick_{idx}", use_container_width=True):
                    st.session_state.emoji_insert += e
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button("🧹 Clear staged emojis"):
            st.session_state.emoji_insert = ""
            st.rerun()

    # Message composer
    with st.form("composer", clear_on_submit=True):
        c1, c2 = st.columns([5, 1])
        with c1:
            text = st.text_input("Message", placeholder="Message the Krew… paste a link… use :smile: or click 😀", label_visibility="collapsed")
        with c2:
            sent = st.form_submit_button("Send")
        if sent:
            combined = (text + " " + st.session_state.emoji_insert).strip()
            if combined:
                save_message(st.session_state.current_room, st.session_state.username, combined)
                st.session_state.emoji_insert = ""
                st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ------------------------------------------------------------------
# 9. Footer
# ------------------------------------------------------------------
st.markdown("""
<br>
<div class='text-center' style='color:#64748b;font-size:0.8rem;
            font-family:"Plus Jakarta Sans",sans-serif;'>
    👥 <b style='color:#ec4899;font-family:"Sora",sans-serif;'>Krew</b> —
    Your people. Your Krew.<br>
    Built with Streamlit · Bootstrap 5 · SHA-256 auth ·
    Local SQLite · Not end-to-end encrypted (demo/local use).
</div>
""", unsafe_allow_html=True)