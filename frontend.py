import streamlit as st
import requests
from typing import Literal

# ── Constants ────────────────────────────────────────────────────────────────
SOURCE_TYPES = Literal["news", "reddit", "both"]
BACKEND_URL = "http://localhost:8000"

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AirWave – AI News Radio",
    page_icon="📡",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Root palette ── */
:root {
    --bg:        #0d0f1a;
    --surface:   #161927;
    --border:    #252840;
    --accent:    #7c6cfc;
    --accent2:   #56cfb2;
    --text:      #e8eaf6;
    --muted:     #7b809a;
    --danger:    #f55b5b;
    --success:   #56cfb2;
    --radius:    14px;
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: var(--bg);
    color: var(--text);
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #1a1060 0%, #0d1a2e 50%, #0a1628 100%);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2.6rem 2rem 2rem;
    margin-bottom: 2rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: "";
    position: absolute;
    top: -60px; left: 50%;
    transform: translateX(-50%);
    width: 320px; height: 320px;
    background: radial-gradient(circle, rgba(124,108,252,0.18) 0%, transparent 70%);
    pointer-events: none;
}
.hero-icon {
    font-size: 3.2rem;
    display: block;
    margin-bottom: 0.4rem;
    filter: drop-shadow(0 0 18px rgba(124,108,252,0.7));
}
.hero-title {
    font-size: 2.6rem;
    font-weight: 700;
    background: linear-gradient(90deg, #a78fff, #56cfb2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -0.5px;
}
.hero-sub {
    color: var(--muted);
    font-size: 1rem;
    margin-top: 0.5rem;
    font-weight: 400;
}

/* ── Section labels ── */
.section-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 0.6rem;
    display: block;
}

/* ── Topic chip ── */
.topic-chip {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: linear-gradient(135deg, rgba(124,108,252,0.15), rgba(86,207,178,0.1));
    border: 1px solid rgba(124,108,252,0.35);
    border-radius: 50px;
    padding: 0.45rem 1rem;
    font-size: 0.9rem;
    color: var(--text);
    font-weight: 500;
    margin-bottom: 0.5rem;
    width: 100%;
    box-sizing: border-box;
}
.topic-number {
    background: var(--accent);
    color: #fff;
    border-radius: 50%;
    width: 22px; height: 22px;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.7rem;
    font-weight: 700;
    flex-shrink: 0;
}

/* ── Divider ── */
.fancy-divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border), transparent);
    margin: 1.8rem 0;
}

/* ── Streamlit widgets ── */
.stTextInput > div > div > input {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
    padding: 0.65rem 1rem !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color .2s;
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(124,108,252,0.15) !important;
}

div[data-testid="stSelectbox"] > div > div {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
}

/* ── Primary button ── */
.stButton > button[kind="primary"],
.stButton > button {
    background: linear-gradient(135deg, #7c6cfc, #56cfb2) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 50px !important;
    padding: 0.6rem 1.8rem !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    letter-spacing: 0.3px !important;
    transition: opacity .2s, transform .15s !important;
    cursor: pointer !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px) !important; }
.stButton > button:disabled { opacity: 0.35 !important; transform: none !important; }

/* ── Download button ── */
.stDownloadButton > button {
    background: transparent !important;
    border: 1px solid var(--accent) !important;
    color: var(--accent) !important;
    border-radius: 50px !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    transition: all .2s !important;
}
.stDownloadButton > button:hover {
    background: rgba(124,108,252,0.12) !important;
}

/* ── Audio player ── */
audio {
    width: 100%;
    border-radius: var(--radius);
    margin-top: 0.5rem;
}

/* ── Status boxes ── */
.stAlert {
    border-radius: var(--radius) !important;
}

/* ── Spinner text ── */
.stSpinner > div { color: var(--accent) !important; }

/* ── Sidebar header ── */
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 1rem 0 1.5rem;
}
.sidebar-brand-icon { font-size: 1.6rem; }
.sidebar-brand-text { font-size: 1.1rem; font-weight: 700; color: var(--text); }

/* ── Info cards in sidebar ── */
.info-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.9rem 1rem;
    margin-top: 1rem;
    font-size: 0.83rem;
    color: var(--muted);
    line-height: 1.6;
}
.info-card b { color: var(--text); }

/* ── Audio result card ── */
.result-card {
    background: linear-gradient(135deg, rgba(124,108,252,0.08), rgba(86,207,178,0.06));
    border: 1px solid rgba(124,108,252,0.25);
    border-radius: 18px;
    padding: 1.5rem;
    margin-top: 1.2rem;
}
.result-title {
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: var(--accent2);
    margin-bottom: 0.8rem;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def handle_api_error(response):
    try:
        detail = response.json().get("detail", "Unknown error")
        st.error(f"⚠️ API Error {response.status_code}: {detail}")
    except ValueError:
        st.error(f"⚠️ Unexpected response: {response.text}")


# ── Main app ──────────────────────────────────────────────────────────────────
def main():
    # ── Session state ──
    if "topics" not in st.session_state:
        st.session_state.topics = []
    if "input_key" not in st.session_state:
        st.session_state.input_key = 0

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-brand">
            <span class="sidebar-brand-icon">📡</span>
            <span class="sidebar-brand-text">AirWave</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<span class="section-label">Source</span>', unsafe_allow_html=True)
        source_type = st.selectbox(
            "Data source",
            options=["both", "news", "reddit"],
            format_func=lambda x: {
                "both":   "🌐 News + Reddit",
                "news":   "📰 News only",
                "reddit": "💬 Reddit only",
            }[x],
            label_visibility="collapsed",
        )

        st.markdown("""
        <div class="info-card">
            <b>How it works</b><br>
            Enter a topic → AirWave scrapes live news &amp; Reddit → Claude AI writes a broadcast script → ElevenLabs converts it to audio.
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card" style="margin-top:.6rem">
            <b>Tip:</b> One topic at a time gives the sharpest focus and fastest results.
        </div>
        """, unsafe_allow_html=True)

    # ── Hero ─────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero">
        <span class="hero-icon">📡</span>
        <p class="hero-title">AirWave</p>
        <p class="hero-sub">Your AI-powered live news radio — listen to the world, instantly.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Topic input ───────────────────────────────────────────────────────────
    st.markdown('<span class="section-label">Topic</span>', unsafe_allow_html=True)

    col1, col2 = st.columns([5, 1], gap="small")
    with col1:
        new_topic = st.text_input(
            "topic",
            key=f"topic_input_{st.session_state.input_key}",
            placeholder="e.g.  Artificial Intelligence, Climate Change …",
            label_visibility="collapsed",
        )
    with col2:
        add_disabled = len(st.session_state.topics) >= 1 or not new_topic.strip()
        if st.button("Add ＋", disabled=add_disabled, use_container_width=True):
            st.session_state.topics.append(new_topic.strip())
            st.session_state.input_key += 1
            st.rerun()

    # ── Topic chips ───────────────────────────────────────────────────────────
    if st.session_state.topics:
        st.markdown('<span class="section-label" style="margin-top:1rem">Selected topic</span>', unsafe_allow_html=True)
        for i, topic in enumerate(st.session_state.topics):
            c1, c2 = st.columns([6, 1], gap="small")
            with c1:
                st.markdown(f"""
                <div class="topic-chip">
                    <span class="topic-number">{i+1}</span>
                    {topic}
                </div>
                """, unsafe_allow_html=True)
            with c2:
                if st.button("✕", key=f"rm_{i}", use_container_width=True):
                    del st.session_state.topics[i]
                    st.rerun()

    # ── Divider ───────────────────────────────────────────────────────────────
    st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)

    # ── Generate button ───────────────────────────────────────────────────────
    st.markdown('<span class="section-label">Generate</span>', unsafe_allow_html=True)

    gen_disabled = len(st.session_state.topics) == 0
    if st.button(
        "🎙️  Generate Audio Broadcast",
        disabled=gen_disabled,
        use_container_width=True,
    ):
        with st.spinner("Analyzing topics and producing your broadcast …"):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/generate-news-audio",
                    json={
                        "topics": st.session_state.topics,
                        "source_type": source_type,
                    },
                    timeout=120,
                )

                if response.status_code == 200:
                    try:
                        data = response.json()
                    except Exception:
                        st.error("⚠️ Backend returned an unexpected format. Please **restart your backend** (`pipenv run python backend.py`) and try again.")
                        st.stop()
                    script    = data.get("script", "")
                    audio_b64 = data.get("audio_base64")

                    # ── Audio section ──────────────────────────────────────
                    if audio_b64:
                        import base64
                        audio_bytes = base64.b64decode(audio_b64)
                        st.markdown('<div class="result-card">', unsafe_allow_html=True)
                        st.markdown('<p class="result-title">🎧 Your broadcast is ready</p>', unsafe_allow_html=True)
                        st.audio(audio_bytes, format="audio/mpeg")
                        st.download_button(
                            "⬇️  Download MP3",
                            data=audio_bytes,
                            file_name="airwave-broadcast.mp3",
                            mime="audio/mpeg",
                            use_container_width=True,
                        )
                        st.markdown("</div>", unsafe_allow_html=True)

                    # ── Written script section ─────────────────────────────
                    if script:
                        st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)
                        st.markdown('<span class="section-label">📝 Broadcast Script</span>', unsafe_allow_html=True)
                        st.markdown(f"""
                        <div style="
                            background: rgba(255,255,255,0.03);
                            border: 1px solid #252840;
                            border-left: 3px solid #7c6cfc;
                            border-radius: 14px;
                            padding: 1.4rem 1.6rem;
                            line-height: 1.85;
                            font-size: 0.95rem;
                            color: #d4d8f0;
                            white-space: pre-wrap;
                            font-family: 'Inter', sans-serif;
                        ">{script}</div>
                        """, unsafe_allow_html=True)
                        st.download_button(
                            "⬇️  Download Script (TXT)",
                            data=script,
                            file_name="airwave-script.txt",
                            mime="text/plain",
                            use_container_width=True,
                        )
                else:
                    handle_api_error(response)

            except requests.exceptions.ConnectionError:
                st.error("🔌 Cannot reach the backend. Make sure `backend.py` is running on port 8000.")
            except requests.exceptions.Timeout:
                st.error("⏱️ Request timed out. Try a simpler topic or check your API keys.")
            except Exception as e:
                st.error(f"⚠️ Unexpected error: {str(e)}")

    elif gen_disabled:
        st.caption("Add a topic above to unlock the generate button.")


if __name__ == "__main__":
    main()