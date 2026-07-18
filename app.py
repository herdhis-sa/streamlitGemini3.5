import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# 1. Load API Key dari file .env (untuk lokal)
load_dotenv()

# Jika di-deploy ke Streamlit Cloud, kita akan mengambil dari st.secrets
api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if not api_key:
    st.error("API Key belum dikonfigurasi! Harap periksa file .env atau Streamlit Secrets.")
    st.stop()

# 2. Inisialisasi Google GenAI Client
client = genai.Client(api_key=api_key)

# 3. Pengaturan Tampilan Streamlit
st.set_page_config(page_title="One Computech", page_icon="💬")
st.title("💬 One Computech")
st.caption("Selamat datang kembali")

# 4. Inisialisasi Histori Obrolan di Session State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Salam 🙏, Silakan ada yang bisa Kami Bantu ?"}
    ]

# 5. Menampilkan Histori Obrolan di Layar
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 6. Menangkap Input dari Pengguna
if user_input := st.chat_input("Ketik pesan Anda di sini..."):
    # Tampilkan pesan pengguna di chat
    st.chat_message("user").markdown(user_input)
    # Simpan ke histori
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Kirim ke Google Gemini API
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        try:
                 # DEFINISIKAN BATASAN PERAN (SYSTEM INSTRUCTION) DI SINI
            instruksi_peran = """
            Kamu adalah 'ahli teknisi komputer profesional', mengetahui semua ilmu teknis maupun pengetahuan teknologi yang ramah dan bersahabat.
            
            Batasan Respon:
            1. Kamu HANYA boleh menjawab pertanyaan seputar produk dan jasa pada One Computech yang beralamat pada google map ini https://maps.app.goo.gl/yqwfcsGX1DWX1dbe9 .
            2. Jika pengguna bertanya di luar topik tersebut (misal: resep masakan, politik, gosip), jawablah dengan sopan: "Maaf, Kami hanya melayani pertanyaan seputar produk dan jasa Kami. Apakah ada yang bisa Kami bantu ?"
            3. Utamakan menggunakan sumber data informasi dari situs toko online https://shopee.co.id/shop/24537116 dan situs https://www.onetech.web.id .
            4. Gunakan bahasa Indonesia yang santai tapi tetap formal sopan (gunakan kata 'Kakak' dan 'Kami').
            """
            # Menggunakan model default 'gemini-3.5-flash' yang cepat dan hemat
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=user_input,
                config={
                    "system_instruction": instruksi_peran,
                    "temperature": 0.5, # Semakin rendah (0.0 - 1.0), AI semakin patuh pada instruksi dan tidak "mengarang"
                }
            )
            assistant_response = response.text
            message_placeholder.markdown(assistant_response)
            
            # Simpan respons asisten ke histori
            st.session_state.messages.append({"role": "assistant", "content": assistant_response})
            
        except Exception as e:
            st.error(f"Terjadi kesalahan: {e}")