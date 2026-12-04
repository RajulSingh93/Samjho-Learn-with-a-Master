"""Samjho: learn any subject in your own language with an AI Master.

Run it with:   streamlit run app.py
"""

import os

import streamlit as st

from avatars import avatar_html
from languages import LANGUAGES, label
from tutor import (DEFAULT_MODEL, LEVELS, PERSONAS, demo_answer, files_to_blocks,
                   stream_answer)
from voice import speak

st.set_page_config(page_title="Samjho · Learn with a Master", page_icon="📖", layout="wide")

st.markdown("""
<style>
.block-container{padding-top:1.6rem;max-width:1200px}
h1{font-size:2.1rem!important}
.sj-sub{color:#6B4A2B;font-size:1.05rem;margin-top:-.6rem}
.sj-tag{color:#6B4A2B;font-size:.95rem;min-height:2.8em}
div[data-testid="stChatMessage"]{border-radius:16px}
div[data-testid="stHorizontalBlock"]>div[data-testid="stColumn"]:first-child{
  position:sticky;top:3.5rem;align-self:flex-start}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- state
defaults = {"master": None, "messages": [], "material": [], "material_names": [],
            "upload_sig": None, "pending": None}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)


def get_api_key() -> str | None:
    key = st.session_state.get("api_key_input") or os.getenv("ANTHROPIC_API_KEY")
    if not key:
        try:
            key = st.secrets.get("ANTHROPIC_API_KEY")
        except Exception:
            key = None
    return key or None


# ---------------------------------------------------------------- screen 1: choose a Master
if st.session_state.master is None:
    st.title("📖 Samjho")
    st.markdown('<p class="sj-sub">Learn any subject in your own language, explained simply '
                'with real-life examples. First, choose your Master.</p>', unsafe_allow_html=True)
    st.write("")
    cols = st.columns(2, gap="large")
    for col, gender in zip(cols, ["Male", "Female"]):
        p = PERSONAS[gender]
        with col:
            st.html(avatar_html(gender, p["name"], status="Hello! 🙏"))
            st.markdown(f'<p class="sj-tag">{p["tagline"]}</p>', unsafe_allow_html=True)
            if st.button(f"Learn with {p['name']}", key=f"pick_{gender}",
                         use_container_width=True, type="primary"):
                st.session_state.master = gender
                st.rerun()
    st.stop()

gender = st.session_state.master
persona = PERSONAS[gender]

# ---------------------------------------------------------------- sidebar: settings
with st.sidebar:
    st.header("⚙️ Your lesson")
    new_gender = st.radio("Master", ["Male", "Female"], horizontal=True,
                          index=0 if gender == "Male" else 1,
                          format_func=lambda g: f"{PERSONAS[g]['emoji']} {PERSONAS[g]['name']}")
    if new_gender != gender:
        st.session_state.master = new_gender
        st.rerun()

    language = st.selectbox("Teach me in", list(LANGUAGES), index=1, format_func=label)
    level = st.radio("Explain it for", list(LEVELS),
                     format_func=lambda lv: f"{LEVELS[lv]['icon']} {lv}")
    st.caption(LEVELS[level]["hint"])

    st.divider()
    st.subheader("📎 Your notes")
    uploads = st.file_uploader(
        "PDF, photos of handwritten notes, or book pages",
        type=["pdf", "png", "jpg", "jpeg", "webp", "heic"], accept_multiple_files=True,
        help="Take photos in good light, flat, with the whole page visible.")
    sig = tuple((f.name, f.size) for f in uploads) if uploads else None
    if sig != st.session_state.upload_sig:
        st.session_state.upload_sig = sig
        blocks, names, problems = files_to_blocks(uploads or [])
        st.session_state.material, st.session_state.material_names = blocks, names
        for p in problems:
            st.warning(p)
    if st.session_state.material_names:
        st.success(f"{len(st.session_state.material_names)} file(s) ready: "
                   + ", ".join(st.session_state.material_names))

    st.divider()
    read_aloud = st.toggle("🔊 Read answers aloud", value=False,
                           help="Uses a free online voice. Not available for every language.")
    with st.expander("🔑 AI key and model"):
        st.text_input("Anthropic API key", type="password", key="api_key_input",
                      help="Leave empty to use demo mode.")
        model = st.text_input("Model", value=DEFAULT_MODEL)
    if st.button("🧹 Start a new lesson", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

api_key = get_api_key()

# ---------------------------------------------------------------- main area
left, right = st.columns([1, 2.3], gap="large")

with left:
    avatar_slot = st.empty()
    avatar_slot.html(avatar_html(gender, persona["name"]))
    st.caption(f"Teaching in **{language}** · level **{level}**")
    if not api_key:
        st.info("Demo mode. Add an API key in the sidebar for real lessons.")

with right:
    st.title("📖 Samjho")
    st.markdown(f'<p class="sj-sub">Ask {persona["name"]} anything, or upload your notes '
                'and ask for an explanation.</p>', unsafe_allow_html=True)

    if not st.session_state.messages:
        with st.chat_message("assistant", avatar=persona["emoji"]):
            st.markdown(
                f"Namaste! I am **{persona['name']}**. I'll teach you in **{language}**, "
                f"step by step, with examples from real life. What shall we learn today?")

    starters = ["Explain my notes simply", "Give me a real-life example",
                "Quiz me with 3 questions", "Explain that again, even simpler"]
    if not st.session_state.material_names:
        starters[0] = "Teach me photosynthesis"
    bcols = st.columns(2)
    for i, s in enumerate(starters):
        if bcols[i % 2].button(s, use_container_width=True, key=f"starter_{i}"):
            st.session_state.pending = s

    for m in st.session_state.messages:
        with st.chat_message(m["role"], avatar=persona["emoji"] if m["role"] == "assistant" else "🧑‍🎓"):
            st.markdown(m["content"])
            if m.get("audio"):
                st.audio(m["audio"], format="audio/mp3")

prompt = st.chat_input(f"Ask {persona['name']} a question…")
prompt = prompt or st.session_state.pending
st.session_state.pending = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with right:
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(prompt)
        with st.chat_message("assistant", avatar=persona["emoji"]):
            avatar_slot.html(avatar_html(gender, persona["name"], talking=True))
            history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
            try:
                if api_key:
                    gen = stream_answer(api_key, model, gender, level, language, history,
                                        st.session_state.material)
                else:
                    gen = demo_answer(gender, level, language, prompt,
                                      bool(st.session_state.material))
                answer = st.write_stream(gen)
            except Exception as e:
                msg = str(e)
                if "authentication" in msg.lower() or "api_key" in msg.lower():
                    answer = "⚠️ That API key didn't work. Please check it in the sidebar."
                else:
                    answer = f"⚠️ Something went wrong: {msg}"
                st.markdown(answer)
            audio = None
            if read_aloud and not answer.startswith("⚠️"):
                voice_name = LANGUAGES[language][f"{gender.lower()}_voice"]
                with st.spinner("Preparing voice…"):
                    audio = speak(answer, voice_name)
                if audio:
                    st.audio(audio, format="audio/mp3", autoplay=True)
                else:
                    st.caption("Voice isn't available for this language right now.")
    avatar_slot.html(avatar_html(gender, persona["name"]))
    st.session_state.messages.append({"role": "assistant", "content": answer, "audio": audio})
