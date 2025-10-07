# ==============================================
# Chatbot AI Khusus Manajemen Perkantoran
# Menggunakan Google Gemini API + Streamlit + .env
# ==============================================

import streamlit as st
from google import genai
from dotenv import load_dotenv
import os

# --- 1. Load API Key dari .env ---
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# --- 2. Konfigurasi Halaman ---
st.set_page_config(page_title="Office Management Assistant", page_icon="🏢")
st.title("🏢 Office Management Assistant")
st.caption("Chatbot AI khusus untuk topik Manajemen Perkantoran")

# --- 3. Sidebar ---
with st.sidebar:
    st.subheader("Settings")
    st.write("🔐 API key diambil otomatis dari file `.env` (tidak perlu input).")
    reset_button = st.button("Reset Percakapan", help="Hapus semua pesan dan mulai baru")

# --- 4. Validasi API Key ---
if not GOOGLE_API_KEY:
    st.error("❌ API Key tidak ditemukan! Pastikan sudah membuat file `.env` dan mengisinya dengan GOOGLE_API_KEY.")
    st.stop()

# --- 5. Inisialisasi Gemini Client ---
try:
    if "genai_client" not in st.session_state:
        st.session_state.genai_client = genai.Client(api_key=GOOGLE_API_KEY)
        st.session_state.pop("chat", None)
        st.session_state.pop("messages", None)
except Exception as e:
    st.error(f"❌ Gagal menghubungkan ke Google Gemini API: {e}")
    st.stop()

# --- 6. Inisialisasi Chat ---
if "chat" not in st.session_state:
    st.session_state.chat = st.session_state.genai_client.chats.create(model="gemini-2.5-flash")

if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "system",
        "content": (
            "Kamu adalah asisten AI bernama 'OfficeBot' yang ahli dalam bidang Manajemen Perkantoran. "
            "Jawab semua pertanyaan dengan fokus pada tema: administrasi perkantoran, komunikasi kantor, "
            "arsip, surat-menyurat, layanan bisnis, pengelolaan SDM, dan etika kerja di kantor. "
            "Jika pertanyaan pengguna tidak berkaitan dengan hal-hal tersebut, jawab dengan sopan: "
            "'Maaf, saya hanya dapat membantu menjawab pertanyaan seputar Manajemen Perkantoran.'"
        )
    }]

# --- 7. Tombol Reset ---
if reset_button:
    st.session_state.pop("chat", None)
    st.session_state.pop("messages", None)
    st.rerun()

# --- 8. Tampilkan Riwayat Chat ---
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# --- 9. Input Pengguna ---
prompt = st.chat_input("Tanyakan sesuatu tentang manajemen perkantoran...")

# --- 10. Filter Topik ---
ALLOWED_TOPICS = [
    "perkantoran", "administrasi", "surat", "arsip",
    "sdm", "layanan bisnis", "komunikasi", "etika kerja",
    "pelayanan kantor", "manajemen kantor", "dokumen", "kearsipan"
]

# --- 11. Logika Chat ---
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if not any(topic in prompt.lower() for topic in ALLOWED_TOPICS):
        answer = "Maaf, saya hanya dapat membantu menjawab pertanyaan seputar Manajemen Perkantoran."
    else:
        try:
            system_instruction = st.session_state.messages[0]["content"]
            history_text = "\n".join(
                f"{m['role'].capitalize()}: {m['content']}"
                for m in st.session_state.messages[1:]
            )
            full_prompt = f"{system_instruction}\n\nRiwayat percakapan:\n{history_text}\n\nUser: {prompt}\nAssistant:"
            response = st.session_state.chat.send_message(full_prompt)
            answer = response.text if hasattr(response, "text") else str(response)
        except Exception as e:
            answer = f"Terjadi kesalahan: {e}"

    with st.chat_message("assistant"):
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
