"""
Enhanced Streamlit Random Password Generator
--------------------------------------------
Features:
  • Bootstrap 5 component styling + custom gradient CSS
  • 4 engaging color themes (dark, ocean, sunset, forest)
  • Animated hero header with gradient text
  • Preset configurations (Basic, Strong, Paranoid, PIN-like)
  • Strength meter with animated bar + entropy breakdown
  • QR code export (for phone transfer)
  • Download as .txt
  • Password history with per-item actions
  • Live "type-as-you-go" preview strength evaluator
  • Custom Bootstrap buttons via st.markdown + st.button bridge
"""

import streamlit as st
import secrets
import string
import math
import re
import io
import base64

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PassForge • Random Password Generator",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# THEME DEFINITIONS  (CSS variables injected per theme)
# ─────────────────────────────────────────────────────────────
THEMES = {
    "Neon Night": {
        "bg":          "linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%)",
        "card":        "rgba(255,255,255,0.06)",
        "card_border": "rgba(255,255,255,0.12)",
        "text":        "#e8e8ff",
        "muted":       "#a0a0c0",
        "accent":      "#7c3aed",
        "accent2":     "#22d3ee",
        "success":     "#22c55e",
        "warning":     "#f59e0b",
        "danger":      "#ef4444",
        "input_bg":    "rgba(255,255,255,0.08)",
    },
    "Ocean Breeze": {
        "bg":          "linear-gradient(135deg,#667eea 0%,#764ba2 100%)",
        "card":        "rgba(255,255,255,0.12)",
        "card_border": "rgba(255,255,255,0.22)",
        "text":        "#ffffff",
        "muted":       "#e0e7ff",
        "accent":      "#4f46e5",
        "accent2":     "#06b6d4",
        "success":     "#10b981",
        "warning":     "#f59e0b",
        "danger":      "#f43f5e",
        "input_bg":    "rgba(255,255,255,0.15)",
    },
    "Sunset Glow": {
        "bg":          "linear-gradient(135deg,#ff6a00 0%,#ee0979 100%)",
        "card":        "rgba(255,255,255,0.14)",
        "card_border": "rgba(255,255,255,0.25)",
        "text":        "#fff5f5",
        "muted":       "#ffd6d6",
        "accent":      "#c2185b",
        "accent2":     "#ffb74d",
        "success":     "#66bb6a",
        "warning":     "#ffa726",
        "danger":      "#e53935",
        "input_bg":    "rgba(255,255,255,0.18)",
    },
    "Forest Dawn": {
        "bg":          "linear-gradient(135deg,#134e5e 0%,#71b280 100%)",
        "card":        "rgba(255,255,255,0.10)",
        "card_border": "rgba(255,255,255,0.20)",
        "text":        "#f0fdf4",
        "muted":       "#bbf7d0",
        "accent":      "#059669",
        "accent2":     "#84cc16",
        "success":     "#22c55e",
        "warning":     "#eab308",
        "danger":      "#dc2626",
        "input_bg":    "rgba(255,255,255,0.14)",
    },
}

# ─────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────
defaults = {
    "theme": "Neon Night",
    "password": "",
    "history": [],
    "length": 16,
    "use_upper": True,
    "use_lower": True,
    "use_numbers": True,
    "use_symbols": True,
    "exclude_ambiguous": False,
    "require_each": True,
    "batch_count": 1,
    "auto_regen": False,
    "preset": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

T = THEMES[st.session_state.theme]

# ─────────────────────────────────────────────────────────────
# GLOBAL CSS (Bootstrap 5 + custom theme variables + animations)
# ─────────────────────────────────────────────────────────────
def inject_css(theme: dict) -> None:
    st.markdown(
        f"""
        <!-- Bootstrap 5 (buttons, badges, cards, utilities) -->
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">

        <style>
        :root {{
            --bg: {theme['bg']};
            --card: {theme['card']};
            --card-border: {theme['card_border']};
            --text: {theme['text']};
            --muted: {theme['muted']};
            --accent: {theme['accent']};
            --accent2: {theme['accent2']};
            --success: {theme['success']};
            --warning: {theme['warning']};
            --danger: {theme['danger']};
            --input-bg: {theme['input_bg']};
        }}

        /* ---------- App background ---------- */
        .stApp {{
            background: var(--bg);
            background-attachment: fixed;
            color: var(--text);
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        }}

        /* Hide Streamlit chrome for a polished look */
        #MainMenu, footer, header {{ visibility: hidden; height: 0; }}
        .block-container {{ padding-top: 1.5rem !important; padding-bottom: 2rem !important; max-width: 1200px; }}

        /* ---------- Typography ---------- */
        h1, h2, h3, h4, h5 {{ color: var(--text) !important; }}
        p, span, label, div {{ color: var(--text); }}

        /* ---------- Hero ---------- */
        .hero {{
            text-align: center;
            padding: 1.8rem 1rem 1rem;
            margin-bottom: 0.5rem;
        }}
        .hero-title {{
            font-size: 3rem;
            font-weight: 900;
            letter-spacing: -1px;
            background: linear-gradient(90deg, var(--accent2), var(--accent), var(--accent2));
            background-size: 200% auto;
            -webkit-background-clip: text;
            background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: shine 4s linear infinite;
            margin: 0;
        }}
        @keyframes shine {{
            0%   {{ background-position: 0% center; }}
            100% {{ background-position: 200% center; }}
        }}
        .hero-sub {{
            color: var(--muted);
            font-size: 1.05rem;
            margin-top: .5rem;
        }}

        /* ---------- Glass cards ---------- */
        .glass {{
            background: var(--card);
            border: 1px solid var(--card-border);
            border-radius: 18px;
            padding: 1.3rem 1.4rem;
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            box-shadow: 0 8px 32px rgba(0,0,0,0.25);
            margin-bottom: 1rem;
            transition: transform .2s ease, box-shadow .2s ease;
        }}
        .glass:hover {{
            transform: translateY(-2px);
            box-shadow: 0 12px 40px rgba(0,0,0,0.35);
        }}

        /* ---------- Password display ---------- */
        .pwd-box {{
            background: var(--input-bg);
            border: 2px solid var(--accent);
            border-radius: 14px;
            padding: 1.3rem 1.5rem;
            font-family: 'JetBrains Mono', 'Fira Code', monospace;
            font-size: 1.6rem;
            font-weight: 700;
            letter-spacing: 2px;
            text-align: center;
            color: var(--text);
            word-break: break-all;
            box-shadow: 0 0 25px -5px var(--accent);
            animation: glow 2.5s ease-in-out infinite alternate;
        }}
        @keyframes glow {{
            from {{ box-shadow: 0 0 20px -5px var(--accent); }}
            to   {{ box-shadow: 0 0 35px 0px var(--accent2); }}
        }}

        /* ---------- Bootstrap button overrides ---------- */
        .btn-grad {{
            background-image: linear-gradient(135deg, var(--accent), var(--accent2));
            border: none;
            color: #fff !important;
            font-weight: 700;
            padding: .75rem 1.4rem;
            border-radius: 12px;
            box-shadow: 0 6px 20px -6px var(--accent);
            transition: transform .15s ease, box-shadow .15s ease, filter .15s ease;
            letter-spacing: .3px;
        }}
        .btn-grad:hover {{
            transform: translateY(-2px) scale(1.02);
            filter: brightness(1.1);
            box-shadow: 0 10px 28px -6px var(--accent2);
        }}
        .btn-grad:active {{ transform: translateY(0) scale(.98); }}

        /* Native Streamlit buttons get gradient treatment */
        .stButton > button {{
            background-image: linear-gradient(135deg, var(--accent), var(--accent2));
            color: #fff !important;
            border: none;
            border-radius: 12px;
            font-weight: 700;
            padding: .6rem 1.2rem;
            box-shadow: 0 6px 20px -6px var(--accent);
            transition: all .15s ease;
            width: 100%;
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            filter: brightness(1.08);
            box-shadow: 0 10px 28px -6px var(--accent2);
        }}

        /* Secondary / download buttons */
        .stDownloadButton > button {{
            background: var(--input-bg) !important;
            color: var(--text) !important;
            border: 1.5px solid var(--card-border) !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            width: 100%;
        }}
        .stDownloadButton > button:hover {{
            border-color: var(--accent2) !important;
            background: var(--card) !important;
        }}

        /* ---------- Sliders, inputs ---------- */
        .stSlider [data-baseweb="slider"] div[role="slider"] {{
            background: var(--accent2) !important;
            border: 2px solid #fff !important;
            box-shadow: 0 0 10px var(--accent2);
        }}
        .stSelectbox div[data-baseweb="select"] > div,
        .stNumberInput input,
        .stTextInput input {{
            background: var(--input-bg) !important;
            color: var(--text) !important;
            border-radius: 10px !important;
            border: 1px solid var(--card-border) !important;
        }}

        /* ---------- Strength bar ---------- */
        .strength-track {{
            background: rgba(0,0,0,0.35);
            border-radius: 999px;
            height: 16px;
            overflow: hidden;
            margin-top: .4rem;
        }}
        .strength-fill {{
            height: 100%;
            border-radius: 999px;
            transition: width .5s cubic-bezier(.4,0,.2,1), background .4s ease;
            background-image: linear-gradient(90deg, var(--danger), var(--warning), var(--success));
            background-size: 400% 100%;
        }}

        /* ---------- Badges ---------- */
        .pill {{
            display: inline-block;
            padding: .35rem .8rem;
            border-radius: 999px;
            font-size: .8rem;
            font-weight: 600;
            background: var(--input-bg);
            border: 1px solid var(--card-border);
            margin: .15rem .2rem;
            color: var(--text);
        }}
        .pill-strong {{ background: var(--success); color: #04120a; border: none; }}
        .pill-fair   {{ background: var(--warning); color: #1a1200; border: none; }}
        .pill-weak   {{ background: var(--danger);  color: #fff;    border: none; }}

        /* ---------- History item ---------- */
        .hist-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: var(--input-bg);
            border-radius: 10px;
            padding: .55rem .8rem;
            margin-bottom: .45rem;
            font-family: monospace;
            border-left: 3px solid var(--accent2);
        }}

        /* ---------- Tabs ---------- */
        .stTabs [data-baseweb="tab-list"] {{
            gap: .5rem;
            background: var(--card);
            padding: .35rem;
            border-radius: 12px;
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            color: var(--muted);
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{
            background-image: linear-gradient(135deg, var(--accent), var(--accent2));
            color: #fff !important;
        }}

        /* ---------- Expander ---------- */
        .streamlit-expanderHeader {{
            background: var(--card) !important;
            border-radius: 10px;
        }}

        /* ---------- Sidebar ---------- */
        section[data-testid="stSidebar"] {{
            background: rgba(0,0,0,0.28);
            backdrop-filter: blur(20px);
            border-right: 1px solid var(--card-border);
        }}
        section[data-testid="stSidebar"] * {{ color: var(--text); }}

        /* Checkbox accent */
        .stCheckbox label span[role="checkbox"] {{ accent-color: var(--accent2); }}

        /* Footer */
        .app-footer {{
            text-align: center;
            color: var(--muted);
            font-size: .85rem;
            margin-top: 2rem;
            padding-top: 1rem;
            border-top: 1px solid var(--card-border);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

inject_css(T)

# ─────────────────────────────────────────────────────────────
# CHARACTER SETS
# ─────────────────────────────────────────────────────────────
CHARSETS = {
    "uppercase": string.ascii_uppercase,
    "lowercase": string.ascii_lowercase,
    "numbers":   string.digits,
    "symbols":   "!@#$%^&*()-_=+[]{};:,.<>?/",
}
AMBIGUOUS = "O0Il1|`'\";:,.{}[]()/\\"

# ─────────────────────────────────────────────────────────────
# CORE LOGIC
# ─────────────────────────────────────────────────────────────
def generate_password(length, selected_types, exclude_ambiguous=False, require_each=True):
    pools = []
    for t in selected_types:
        chars = CHARSETS[t]
        if exclude_ambiguous:
            chars = "".join(c for c in chars if c not in AMBIGUOUS)
        if chars:
            pools.append(chars)
    if not pools:
        raise ValueError("No character set selected.")
    all_chars = "".join(pools)
    if require_each:
        pwd = [secrets.choice(p) for p in pools]
        pwd += [secrets.choice(all_chars) for _ in range(length - len(pools))]
    else:
        pwd = [secrets.choice(all_chars) for _ in range(length)]
    for i in range(len(pwd) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        pwd[i], pwd[j] = pwd[j], pwd[i]
    return "".join(pwd)


def password_strength(password: str):
    if not password:
        return 0, "Empty", "muted", 0
    pool = 0
    if re.search(r"[a-z]", password): pool += 26
    if re.search(r"[A-Z]", password): pool += 26
    if re.search(r"\d",    password): pool += 10
    if re.search(r"[^A-Za-z0-9]", password): pool += 24
    entropy = len(password) * math.log2(pool) if pool else 0
    score = min(100, int(entropy / 1.2))
    if entropy < 40:
        label, cls = "Weak 🔴", "pill-weak"
    elif entropy < 60:
        label, cls = "Fair 🟠", "pill-fair"
    elif entropy < 80:
        label, cls = "Good 🟡", "pill-fair"
    elif entropy < 100:
        label, cls = "Strong 🟢", "pill-strong"
    else:
        label, cls = "Very Strong 🟢", "pill-strong"
    return score, label, cls, round(entropy, 1)


def make_qr_b64(text: str) -> str | None:
    try:
        import qrcode
        img = qrcode.make(text)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero">
        <h1 class="hero-title">🛡️ PassForge</h1>
        <p class="hero-sub">
            Cryptographically secure passwords · Bootstrap-styled · 
            <span class="pill">secrets</span>
            <span class="pill">zero tracking</span>
            <span class="pill">clipboard-ready</span>
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────
# SIDEBAR — Theme & Config
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎨 Appearance")
    theme_choice = st.selectbox(
        "Color theme",
        list(THEMES.keys()),
        index=list(THEMES).index(st.session_state.theme),
        label_visibility="collapsed",
    )
    if theme_choice != st.session_state.theme:
        st.session_state.theme = theme_choice
        st.rerun()

    st.markdown("---")
    st.markdown("### 🎛️ Configuration")

    st.session_state.length = st.slider(
        "Password length", 8, 128, st.session_state.length
    )

    st.markdown("**Character types**")
    st.session_state.use_upper   = st.checkbox("🔠 Uppercase (A–Z)", value=st.session_state.use_upper)
    st.session_state.use_lower   = st.checkbox("🔡 Lowercase (a–z)", value=st.session_state.use_lower)
    st.session_state.use_numbers = st.checkbox("🔢 Numbers (0–9)",   value=st.session_state.use_numbers)
    st.session_state.use_symbols = st.checkbox("✳️ Symbols (!@#$…)", value=st.session_state.use_symbols)

    st.markdown("**Advanced**")
    st.session_state.exclude_ambiguous = st.checkbox(
        "🚫 Exclude ambiguous chars (O,0,l,1…)", value=st.session_state.exclude_ambiguous
    )
    st.session_state.require_each = st.checkbox(
        "✅ Require every selected type", value=st.session_state.require_each
    )
    st.session_state.batch_count = st.number_input(
        "Batch generate", 1, 20, st.session_state.batch_count
    )

    st.markdown("---")
    st.markdown("### ⚡ Presets")
    preset_cols = st.columns(2)
    if preset_cols[0].button("Basic", use_container_width=True):
        st.session_state.update(
            length=12, use_upper=True, use_lower=True,
            use_numbers=True, use_symbols=False,
            exclude_ambiguous=True, require_each=True, preset="Basic"
        )
        st.rerun()
    if preset_cols[1].button("Strong", use_container_width=True):
        st.session_state.update(
            length=20, use_upper=True, use_lower=True,
            use_numbers=True, use_symbols=True,
            exclude_ambiguous=False, require_each=True, preset="Strong"
        )
        st.rerun()
    if preset_cols[0].button("Paranoid", use_container_width=True):
        st.session_state.update(
            length=48, use_upper=True, use_lower=True,
            use_numbers=True, use_symbols=True,
            exclude_ambiguous=False, require_each=True, preset="Paranoid"
        )
        st.rerun()
    if preset_cols[1].button("PIN-like", use_container_width=True):
        st.session_state.update(
            length=10, use_upper=False, use_lower=False,
            use_numbers=True, use_symbols=False,
            exclude_ambiguous=True, require_each=True, preset="PIN"
        )
        st.rerun()

    st.markdown("---")
    if st.button("🧹 Clear history", use_container_width=True):
        st.session_state.history = []
        st.toast("History cleared", icon="🧹")

# ─────────────────────────────────────────────────────────────
# VALIDATION
# ─────────────────────────────────────────────────────────────
selected_types = [
    t for t, on in [
        ("uppercase", st.session_state.use_upper),
        ("lowercase", st.session_state.use_lower),
        ("numbers",   st.session_state.use_numbers),
        ("symbols",   st.session_state.use_symbols),
    ] if on
]

if len(selected_types) < 2:
    st.error("⚠️ **Select at least 2 character types** — combining types is essential for entropy.")
    valid = False
else:
    valid = True

# ─────────────────────────────────────────────────────────────
# MAIN TABS
# ─────────────────────────────────────────────────────────────
tab_gen, tab_eval, tab_hist = st.tabs(
    ["🔐 Generator", "🧪 Strength Checker", "📜 History"]
)

# ═════════════════════════════════════════════════════════════
# TAB 1 — GENERATOR
# ═════════════════════════════════════════════════════════════
with tab_gen:
    # Action buttons row
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        gen_clicked = st.button("🎲 Generate Password", use_container_width=True, type="primary")
    with c2:
        auto = st.toggle("Auto-regen", value=st.session_state.auto_regen,
                         help="Regenerate on every config change")
        st.session_state.auto_regen = auto
    with c3:
        st.markdown(
            f"<div class='pill' style='text-align:center;display:block;'>"
            f"🎚️ {st.session_state.length} chars</div>",
            unsafe_allow_html=True,
        )

    # Generate
    do_gen = gen_clicked or (st.session_state.auto_regen and valid)
    if do_gen and valid:
        try:
            results = [
                generate_password(
                    st.session_state.length,
                    selected_types,
                    st.session_state.exclude_ambiguous,
                    st.session_state.require_each,
                )
                for _ in range(st.session_state.batch_count)
            ]
            st.session_state.password = results[0]
            st.session_state.history = (results + st.session_state.history)[:15]
            st.toast(f"✨ Generated {len(results)} password(s)", icon="🎉")
        except Exception as e:
            st.error(f"Generation failed: {e}")

    # Password display
    if st.session_state.password:
        pwd = st.session_state.password
        score, label, pill_cls, entropy = password_strength(pwd)

        st.markdown(
            f"""
            <div class="glass">
                <div class="pwd-box">{pwd}</div>
                <div style="margin-top:1rem;display:flex;justify-content:space-between;align-items:center;">
                    <span class="pill {pill_cls}">{label}</span>
                    <span class="pill">Length: {len(pwd)}</span>
                    <span class="pill">Entropy: {entropy} bits</span>
                    <span class="pill">Score: {score}/100</span>
                </div>
                <div class="strength-track">
                    <div class="strength-fill" style="width:{score}%"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Copy / Download / QR action row
        a1, a2, a3 = st.columns(3)
        with a1:
            st.code(pwd, language="text")  # native copy button
        with a2:
            st.download_button(
                "⬇️ Download .txt",
                data=pwd.encode(),
                file_name="password.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with a3:
            if st.button("📱 Show QR code", use_container_width=True):
                st.session_state["_show_qr"] = not st.session_state.get("_show_qr", False)

        if st.session_state.get("_show_qr"):
            qr = make_qr_b64(pwd)
            if qr:
                st.markdown(
                    f"<div class='glass' style='text-align:center;'>"
                    f"<p style='margin:0 0 .5rem;'>Scan to transfer to your phone</p>"
                    f"<img src='data:image/png;base64,{qr}' width='200' "
                    f"style='border-radius:12px;background:#fff;padding:.5rem;'/></div>",
                    unsafe_allow_html=True,
                )

        # Batch results
        if st.session_state.batch_count > 1 and len(st.session_state.history) > 1:
            with st.expander(f"📦 Batch ({st.session_state.batch_count})"):
                for i, p in enumerate(st.session_state.history[:st.session_state.batch_count], 1):
                    st.code(p, language="text")
    else:
        st.markdown(
            "<div class='glass' style='text-align:center;padding:2rem;'>"
            "<p style='font-size:1.1rem;color:var(--muted);'>"
            "Configure options in the sidebar and press "
            "<b>Generate Password</b> 🎲</p></div>",
            unsafe_allow_html=True,
        )

# ═════════════════════════════════════════════════════════════
# TAB 2 — STRENGTH CHECKER
# ═════════════════════════════════════════════════════════════
with tab_eval:
    st.markdown("#### 🔎 Check the strength of any password")
    test_pwd = st.text_input(
        "Enter a password to analyse",
        type="password",
        placeholder="Type or paste a password…",
    )
    if test_pwd:
        score, label, pill_cls, entropy = password_strength(test_pwd)
        checks = {
            "Length ≥ 12":          len(test_pwd) >= 12,
            "Contains lowercase":   bool(re.search(r"[a-z]", test_pwd)),
            "Contains uppercase":   bool(re.search(r"[A-Z]", test_pwd)),
            "Contains number":      bool(re.search(r"\d", test_pwd)),
            "Contains symbol":      bool(re.search(r"[^A-Za-z0-9]", test_pwd)),
            "No repeated (aaa)":    not bool(re.search(r"(.)\1{2,}", test_pwd)),
        }
        check_html = "".join(
            f"<span class='pill' style='background:{'var(--success)' if ok else 'var(--danger)'};"
            f"color:{'#04120a' if ok else '#fff'};border:none;'>"
            f"{'✓' if ok else '✗'} {k}</span>"
            for k, ok in checks.items()
        )
        st.markdown(
            f"""
            <div class="glass">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span class="pill {pill_cls}">{label}</span>
                    <span class="pill">Entropy: {entropy} bits</span>
                </div>
                <div class="strength-track" style="margin-top:.8rem;">
                    <div class="strength-fill" style="width:{score}%"></div>
                </div>
                <div style="margin-top:1rem;">{check_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ═════════════════════════════════════════════════════════════
# TAB 3 — HISTORY
# ═════════════════════════════════════════════════════════════
with tab_hist:
    if not st.session_state.history:
        st.info("No passwords generated yet in this session.")
    else:
        st.markdown(f"#### 🕘 {len(st.session_state.history)} recent password(s)")
        for i, p in enumerate(st.session_state.history, 1):
            score, label, pill_cls, _ = password_strength(p)
            st.markdown(
                f"<div class='hist-item'>"
                f"<span><b>{i:>2}.</b> &nbsp; {p}</span>"
                f"<span class='pill {pill_cls}'>{label}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        all_txt = "\n".join(st.session_state.history)
        st.download_button(
            "⬇️ Download all as .txt",
            data=all_txt.encode(),
            file_name="passwords_history.txt",
            mime="text/plain",
            use_container_width=False,
        )

# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="app-footer">
       
    </div>
    """,
    unsafe_allow_html=True,
)