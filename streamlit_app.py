"""
Streamlit UI - Audio Customer Support Agent
"""

import streamlit as st
import requests
import base64

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Audio Customer Support Agent", page_icon="🎧", layout="wide")
st.title("🎧 Audio Customer Support Agent")
st.caption("STT (Whisper) → LLM (Groq) + RAG (ChromaDB) → TTS (Edge TTS)")

# ── SIDEBAR ───────────────────────────────────────────────────
with st.sidebar:
    st.header("System Status")
    if st.button("🔄 Check Health"):
        try:
            r = requests.get(f"{API_URL}/health", timeout=5)
            data = r.json()
            if data.get("status") == "ready":
                st.success("✅ All systems ready!")
            else:
                st.warning("⚠️ Pipeline not ready")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("STT", "✅" if data.get("stt_ready") else "❌")
                st.metric("LLM", "✅" if data.get("llm_ready") else "❌")
            with col2:
                st.metric("TTS", "✅" if data.get("tts_ready") else "❌")
                st.metric("Pipeline", "✅" if data.get("pipeline_ready") else "❌")
        except:
            st.error("❌ Server not reachable!")

    st.divider()
    st.markdown("**Stack:**")
    st.markdown("- 🎤 Whisper (STT)")
    st.markdown("- 🧠 Groq llama3 (LLM)")
    st.markdown("- 📚 ChromaDB (RAG)")
    st.markdown("- 🔊 Edge TTS")

# ── TABS ──────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["💬 Text Chat", "🎤 Audio Chat"])

# ── TAB 1: TEXT CHAT ──────────────────────────────────────────
with tab1:
    st.header("Text Chat (LLM + RAG)")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if prompt := st.chat_input("Ask about returns, shipping, warranty..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    r = requests.post(f"{API_URL}/chat/text", json={"text": prompt}, timeout=30)
                    data = r.json()
                    response = data.get("response_text", "Error!")
                    ms = data.get("processing_time_ms", 0)
                    st.write(response)
                    st.caption(f"⏱ {ms}ms")
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    st.error(f"Error: {e}")

    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# ── TAB 2: AUDIO CHAT ─────────────────────────────────────────
with tab2:
    st.header("Enhanced Audio Chat (STT → LLM → TTS)")

    st.info("📁 Upload a WAV/MP3 file with your question")
    uploaded = st.file_uploader("Choose audio file", type=["wav", "mp3", "m4a"])

    if uploaded:
        st.audio(uploaded)
        st.caption(f"📄 {uploaded.name}")

    if uploaded and st.button("🚀 Process Audio", type="primary"):
        with st.spinner("🎤 Transcribing → 🧠 Thinking → 🔊 Synthesizing..."):
            try:
                files = {"audio": (uploaded.name, uploaded.getvalue(), "audio/wav")}
                r = requests.post(f"{API_URL}/chat/audio", files=files, timeout=90)
                data = r.json()

                if data.get("success"):
                    st.success("✅ Pipeline completed!")

                    # ── Layout: Audio left, Transcript right ──
                    col1, col2 = st.columns([1, 1])

                    with col1:
                        st.subheader("🔊 Audio Controls")
                        audio_b64 = data.get("audio_response", "")
                        if audio_b64:
                            audio_bytes = base64.b64decode(audio_b64)
                            st.audio(audio_bytes, format="audio/mp3")
                        ms = data.get("processing_time_ms", 0)
                        st.metric("⏱ Total Processing Time", f"{ms}ms")

                    with col2:
                        st.subheader("📝 Transcript")
                        transcript = data.get("transcript", {})
                        st.markdown("**🗣 You asked:**")
                        st.info(transcript.get("user_input", ""))
                        st.markdown("**🤖 Agent replied:**")
                        st.success(transcript.get("agent_response", ""))

                else:
                    st.error(f"Pipeline error: {data}")

            except Exception as e:
                st.error(f"Error: {e}")

    # ── Quick TTS Test ────────────────────────────────────────
    st.divider()
    st.subheader("🔧 Quick TTS Test")
    col1, col2 = st.columns([4, 1])
    with col1:
        test_text = st.text_input("Type text to hear:", placeholder="Hello! How can I help?")
    with col2:
        st.write("")
        tts_btn = st.button("🔊 Speak")

    if test_text and tts_btn:
        with st.spinner("Generating..."):
            try:
                r = requests.get(f"{API_URL}/debug/tts/{test_text}", timeout=30)
                data = r.json()
                audio_bytes = base64.b64decode(data["audio_response"])
                st.audio(audio_bytes, format="audio/mp3")
            except Exception as e:
                st.error(f"Error: {e}")