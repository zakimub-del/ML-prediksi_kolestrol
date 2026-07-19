import streamlit as st
import numpy as np
import pickle
import time
import pandas as pd
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ======================================================
# PAGE CONFIG
# ======================================================
st.set_page_config(
    page_title="Klinik Sehat | Prediksi Kolesterol",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ======================================================
# LOAD CSS - SIMPLIFIED
# ======================================================
def load_css():
    st.markdown("""
    <style>
    /* MAIN STYLES */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .block-container {
        background: white;
        border-radius: 20px;
        padding: 2rem;
        margin-top: 1rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
    }
    
    /* HEADER */
    .main-header h1 {
        color: #1a1a1a !important;
        font-size: 2.5rem !important;
        text-align: center;
        margin-bottom: 0.5rem !important;
    }
    
    .main-header p {
        color: #1a1a1a !important;
        text-align: center;
        font-size: 1.1rem;
        margin-top: 0 !important;
    }
    
    /* CARDS */
    .custom-card {
        background: #f8fafc;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid #e2e8f0;
    }
    
    .result-card {
        background: white;
        border-radius: 15px;
        padding: 2rem;
        margin: 1rem 0;
        border-left: 6px solid;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
    }
    
    .risk-high { border-left-color: #ef4444; }
    .risk-medium { border-left-color: #f59e0b; }
    .risk-low { border-left-color: #10b981; }
    
    /* BUTTONS */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.7rem 1.5rem !important;
        border: none !important;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* PERBAIKAN FONT SIDEBAR */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b, #0f172a) !important;
        font-family: 'Segoe UI', 'Inter', 'Roboto', 'Arial', sans-serif !important;
    }
    
    section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
        font-weight: 500 !important;
    }
    
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] .stTitle {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 1.3rem !important;
        margin-bottom: 1rem !important;
    }
    
    section[data-testid="stSidebar"] .stRadio label {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        padding: 0.5rem 0 !important;
    }
    
    section[data-testid="stSidebar"] .stSuccess {
        background-color: rgba(34, 197, 94, 0.2) !important;
        border: 1px solid rgba(34, 197, 94, 0.5) !important;
        border-radius: 10px !important;
        padding: 0.8rem !important;
        margin-bottom: 1rem !important;
    }
    
    section[data-testid="stSidebar"] .stInfo {
        background-color: rgba(59, 130, 246, 0.2) !important;
        border: 1px solid rgba(59, 130, 246, 0.5) !important;
        border-radius: 10px !important;
        padding: 1rem !important;
        font-size: 0.95rem !important;
        line-height: 1.5 !important;
    }
    
    section[data-testid="stSidebar"] hr {
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        margin: 1.5rem 0 !important;
    }
    
    /* LOADING SCREEN - CENTERED */
    #loading-screen {
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        background: white;
        padding: 3rem;
        border-radius: 20px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        z-index: 9999;
        text-align: center;
        min-width: 300px;
    }
    
    .spinner {
        width: 60px;
        height: 60px;
        border: 5px solid #f3f3f3;
        border-top: 5px solid #667eea;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin: 0 auto 1.5rem;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* FORM INPUTS */
    .stNumberInput input, .stTextInput input {
        border-radius: 10px !important;
        border: 2px solid #e2e8f0 !important;
    }
    
    /* METRIC CARDS */
    .metric-card {
        background: #f8fafc;
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        border: 1px solid #e2e8f0;
    }
    
    /* HIDE FOOTER */
    footer { visibility: hidden; }
    
    /* SCROLLBAR */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #f1f1f1;
    }
    </style>
    """, unsafe_allow_html=True)

load_css()

# ======================================================
# QUERY PARAMS HANDLING
# ======================================================
# Cek query params untuk navigasi
query_params = st.query_params

# Jika ada query param 'page=riwayat', update session state
if "page" in query_params and query_params["page"] == "riwayat":
    # Hapus query param setelah diproses
    del st.query_params["page"]
    # Set flag untuk pergi ke history
    st.session_state.force_go_to_history = True

# ======================================================
# FUNGSI PREPROCESSING YANG SESUAI DENGAN DATASET
# ======================================================
def preprocess_input(age, weight, height, systolic, diastolic, glucose):
    """
    Preprocessing input data SEDERHANA sesuai dengan dataset asli
    HANYA hitung BMI dan siapkan array features
    """
    # 1. Hitung BMI (sama seperti di extend_kolesterol_csv.py)
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    bmi = round(bmi, 2)
    
    # 2. Siapkan array feature dalam URUTAN YANG SAMA dengan training
    features = np.array([[
        age,        # Usia (tahun)
        weight,     # BeratBadan (kg)
        height,     # TinggiBadan (cm)
        bmi,        # BMI
        systolic,   # Sistolik (mmHg)
        diastolic,  # Diastolik (mmHg)
        glucose     # GulaDarah (mg/dL)
    ]])
    
    return features, bmi

# ======================================================
# LOADING SCREEN FUNCTIONS
# ======================================================
def show_loading_screen(message="Memproses data...", submessage="Harap tunggu sebentar"):
    """Menampilkan loading screen di tengah layar"""
    loading_html = f"""
    <div id="loading-screen">
        <div class="spinner"></div>
        <h3 style="color: #4f46e5; margin-bottom: 0.5rem;">{message}</h3>
        <p style="color: #64748b;">{submessage}</p>
    </div>
    """
    st.markdown(loading_html, unsafe_allow_html=True)
    st.session_state.loading_active = True

def hide_loading_screen():
    """Menyembunyikan loading screen"""
    if st.session_state.get('loading_active', False):
        st.markdown(
            "<style>#loading-screen { display: none; }</style>", 
            unsafe_allow_html=True
        )
        st.session_state.loading_active = False

# ======================================================
# LOAD MODEL DAN SCALER
# ======================================================
@st.cache_resource
def load_model():
    try:
        with open("model_kolesterol.pkl", "rb") as f:
            model = pickle.load(f)
        return model
    except FileNotFoundError:
        st.error("❌ File model_kolesterol.pkl tidak ditemukan!")
        st.info("🚀 Silakan jalankan train_model.py terlebih dahulu untuk membuat model")
        return None
    except Exception as e:
        st.error(f"❌ Error loading model: {str(e)}")
        return None

@st.cache_resource
def load_scaler():
    try:
        with open("scaler.pkl", "rb") as f:
            scaler = pickle.load(f)
        return scaler
    except FileNotFoundError:
        st.error("❌ File scaler.pkl tidak ditemukan!")
        return None
    except Exception as e:
        st.error(f"❌ Error loading scaler: {str(e)}")
        return None

# Load model dan scaler
model = load_model()
scaler = load_scaler()

# ======================================================
# SESSION STATE
# ======================================================
if "login" not in st.session_state:
    st.session_state.login = False
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "mode" not in st.session_state:
    st.session_state.mode = "input"
if "hasil" not in st.session_state:
    st.session_state.hasil = None
if "history" not in st.session_state:
    st.session_state.history = []
if "current_user_history" not in st.session_state:
    st.session_state.current_user_history = []
if "loading_active" not in st.session_state:
    st.session_state.loading_active = False
if "show_delete_confirm" not in st.session_state:
    st.session_state.show_delete_confirm = False
if "force_go_to_history" not in st.session_state:
    st.session_state.force_go_to_history = False

# ======================================================
# HEADER
# ======================================================
st.markdown("""
<div class="main-header">
    <h1>🩺 Klinik Sehat</h1>
    <p>Sistem Prediksi Risiko Kolesterol Berbasis Machine Learning</p>
</div>
""", unsafe_allow_html=True)

# ======================================================
# SIDEBAR
# ======================================================
with st.sidebar:
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="color: white; font-size: 1.5rem; font-weight: 700; margin-bottom: 1.5rem;">
            📋 Menu Navigasi
        </h1>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.login:
        st.markdown(f"""
        <div style="background: rgba(34, 197, 94, 0.2); border: 1px solid rgba(34, 197, 94, 0.5); 
                    border-radius: 10px; padding: 1rem; margin-bottom: 1.5rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.2rem;">✅</span>
                <div>
                    <p style="color: #ffffff; font-weight: 600; margin: 0; font-size: 1rem;">
                        Login sebagai:
                    </p>
                    <p style="color: #bbf7d0; font-weight: 700; margin: 0.2rem 0 0 0; font-size: 1rem;">
                        {st.session_state.user_email}
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.login = False
            st.session_state.user_email = ""
            st.session_state.current_user_history = []
            st.rerun()
    
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <p style="color: #cbd5e1; font-weight: 600; font-size: 1rem; margin-bottom: 0.5rem;">
            Pilih Halaman:
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tentukan index default untuk radio
    menu_options = ["🔐 Login", "📝 Pemeriksaan", "📜 Riwayat"]
    
    if st.session_state.get("force_go_to_history", False):
        default_index = 2  # Index untuk "📜 Riwayat"
        st.session_state.force_go_to_history = False
    else:
        default_index = 0  # Default ke Login
    
    menu = st.radio(
        "",
        menu_options,
        label_visibility="collapsed",
        key="sidebar_menu",
        index=default_index
    )
    
    st.markdown("---")
    
    # Tampilkan info model dan dataset
    st.markdown("""
    <div style="margin-top: 1.5rem;">
        <h3 style="color: white; font-size: 1.2rem; font-weight: 700; margin-bottom: 0.8rem;">
            📊 Info Model
        </h3>
    </div>
    """, unsafe_allow_html=True)
    
    if model is not None:
        try:
            # Coba baca dataset untuk mendapatkan jumlah samples
            df_dataset = pd.read_csv("kolesterol.csv")
            sample_count = len(df_dataset)
        except:
            sample_count = "63"  # Default jika file tidak ditemukan
            
        model_info = f"""
        **Model:** Logistic Regression  
        **Dataset:** kolesterol.csv  
        **Fitur:** Usia, Berat, Tinggi, BMI, Sistolik, Diastolik, Gula  
        **Samples:** {sample_count}
        """
        st.info(model_info, icon="✅")
    else:
        st.warning("Model belum dimuat", icon="⚠️")
    
    st.markdown("---")
    st.markdown("""
    <div style="margin-top: 1rem;">
        <p style="color: #86efac; font-size: 0.9rem; text-align: center;">
            v3.0 - Sinkron dengan kolesterol.csv
        </p>
    </div>
    """, unsafe_allow_html=True)

# ======================================================
# LOGIN PAGE
# ======================================================
def login_page():
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.subheader("🔐 Login Pasien")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        email = st.text_input("📧 Email", placeholder="nama@email.com")
        password = st.text_input("🔒 Password", type="password", placeholder="••••••••")
        
        if st.button("🚀 Login Sekarang", use_container_width=True, type="primary"):
            if email and password:
                if "@" in email and "." in email:
                    show_loading_screen("Memverifikasi...", "Mengecek data pengguna")
                    time.sleep(1.5)
                    hide_loading_screen()
                    
                    st.session_state.login = True
                    st.session_state.user_email = email
                    st.session_state.current_user_history = [
                        h for h in st.session_state.history 
                        if h.get("user") == email
                    ]
                    
                    st.success("✅ Login berhasil!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Format email tidak valid")
            else:
                st.warning("⚠️ Harap isi email dan password")
    
    st.markdown('</div>', unsafe_allow_html=True)

# ======================================================
# INPUT PAGE - SEDERHANA DAN SESUAI DATASET
# ======================================================
def input_page():
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    
    st.subheader("📝 Input Data Pemeriksaan")
    st.info("Isi data kesehatan Anda sesuai dataset training (usia 18-80 tahun).")
    
    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("👤 Usia (tahun)", min_value=18, max_value=80, value=45,
                             help="Usia antara 18-80 tahun sesuai dataset")
        weight = st.number_input("⚖️ Berat Badan (kg)", min_value=30.0, max_value=150.0, 
                                value=70.0, step=0.1, help="Berat badan dalam kg (30-150)")
        systolic = st.number_input("❤️ Tekanan Darah Sistolik (mmHg)", min_value=80, max_value=200, 
                                  value=120, help="Nilai atas tekanan darah (80-200)")

    with col2:
        height = st.number_input("📏 Tinggi Badan (cm)", min_value=120.0, max_value=200.0, 
                                value=165.0, step=0.1, help="Tinggi badan dalam cm (120-200)")
        diastolic = st.number_input("💓 Tekanan Darah Diastolik (mmHg)", min_value=50, max_value=130, 
                                   value=80, help="Nilai bawah tekanan darah (50-130)")
        glucose = st.number_input("🍬 Kadar Gula Darah (mg/dL)", min_value=60, max_value=250, 
                                 value=100, help="Kadar gula darah (60-250)")

    # Tampilkan informasi BMI
    bmi_status = "Normal"  # Default value
    bmi = 0
    bmi_color = "#10b981"
    
    if height > 0 and weight > 0:
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        
        # Kategori BMI sederhana
        if bmi < 18.5:
            bmi_status = "Kurus"
            bmi_color = "#3b82f6"
        elif 18.5 <= bmi < 25:
            bmi_status = "Normal"
            bmi_color = "#10b981"
        elif 25 <= bmi < 30:
            bmi_status = "Gemuk"
            bmi_color = "#f59e0b"
        else:
            bmi_status = "Obesitas"
            bmi_color = "#ef4444"
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown(f"""
            <div style="text-align: center; background: #f8fafc; padding: 1rem; border-radius: 10px; border: 1px solid #e2e8f0;">
                <p style="color: #64748b; margin: 0; font-size: 0.9rem;">BMI (Body Mass Index)</p>
                <p style="color: {bmi_color}; font-size: 1.5rem; font-weight: 700; margin: 0.2rem 0;">{bmi:.1f}</p>
                <p style="color: {bmi_color}; margin: 0; font-size: 0.9rem; font-weight: 600;">{bmi_status}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    
    # Tombol analisis
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔍 Analisis Risiko Kolesterol", use_container_width=True, type="primary"):
            if model is None:
                st.error("❌ Model tidak tersedia. Harap jalankan train_model.py terlebih dahulu!")
                return
            
            if scaler is None:
                st.error("❌ Scaler tidak tersedia. Harap jalankan train_model.py!")
                return
                
            show_loading_screen("Menganalisis data kesehatan...", "Memproses dengan model Logistic Regression")
            
            try:
                # Preprocessing data SEDERHANA seperti di dataset
                features, bmi_calculated = preprocess_input(age, weight, height, systolic, diastolic, glucose)
                
                # Hitung kategori BMI untuk hasil
                if bmi_calculated < 18.5:
                    bmi_status_result = "Kurus"
                elif 18.5 <= bmi_calculated < 25:
                    bmi_status_result = "Normal"
                elif 25 <= bmi_calculated < 30:
                    bmi_status_result = "Gemuk"
                else:
                    bmi_status_result = "Obesitas"
                
                # Scaler HARUS digunakan (karena model dilatih dengan data scaled)
                if scaler is not None:
                    features_scaled = scaler.transform(features)
                else:
                    st.error("Scaler tidak tersedia!")
                    hide_loading_screen()
                    return
                
                # Prediksi dengan model Logistic Regression
                prob = model.predict_proba(features_scaled)[0][1] * 100
                prob = round(prob, 2)
                
                # Prediksi kelas (0 atau 1)
                prediction = model.predict(features_scaled)[0]
                
                # Tentukan kategori risiko berdasarkan probabilitas
                if prob >= 70:
                    kondisi = "Risiko Kolesterol Tinggi"
                    status = "tinggi"
                    risk_class = "risk-high"
                    advice = """Segera konsultasi dengan dokter untuk pemeriksaan lebih lanjut. 
                    Lakukan pola makan rendah lemak jenuh, hindari makanan cepat saji, 
                    dan lakukan olahraga teratur minimal 30 menit sehari."""
                elif prob >= 40:
                    kondisi = "Risiko Kolesterol Sedang"
                    status = "sedang"
                    risk_class = "risk-medium"
                    advice = """Perhatikan pola makan dan gaya hidup. Kurangi konsumsi makanan berlemak, 
                    tingkatkan aktivitas fisik, dan lakukan pemeriksaan rutin setiap 6 bulan."""
                else:
                    kondisi = "Risiko Kolesterol Rendah"
                    status = "rendah"
                    risk_class = "risk-low"
                    advice = """Pertahankan gaya hidup sehat Anda. Konsumsi makanan bergizi seimbang, 
                    tetap aktif secara fisik, dan lakukan pemeriksaan kesehatan tahunan."""
                
                # Simpan hasil dengan informasi sederhana
                st.session_state.hasil = {
                    "user": st.session_state.user_email if st.session_state.login else "Guest",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "age": age,
                    "weight": round(weight, 1),
                    "height": round(height, 1),
                    "bmi": round(bmi_calculated, 2),
                    "bmi_status": bmi_status_result,  # Gunakan yang baru dihitung
                    "systolic": systolic,
                    "diastolic": diastolic,
                    "glucose": glucose,
                    "probability": prob,
                    "prediction": int(prediction),
                    "kondisi": kondisi,
                    "status": status,
                    "risk_class": risk_class,
                    "advice": advice,
                }
                
                # Tambahkan ke history jika login
                if st.session_state.login:
                    st.session_state.history.append(st.session_state.hasil)
                    st.session_state.current_user_history.append(st.session_state.hasil)
                
                time.sleep(1.5)
                hide_loading_screen()
                st.session_state.mode = "result"
                st.rerun()
                
            except Exception as e:
                hide_loading_screen()
                st.error(f"❌ Terjadi kesalahan saat prediksi: {str(e)}")
                import traceback
                st.code(traceback.format_exc())

# ======================================================
# RESULT PAGE - SEDERHANA DAN JELAS
# ======================================================
def result_page():
    d = st.session_state.hasil
    
    # Fungsi helper untuk kategori
    def get_bp_status(systolic, diastolic):
        """Status tekanan darah"""
        if systolic < 120 and diastolic < 80:
            return "Normal", "#10b981"
        elif (120 <= systolic < 130) and diastolic < 80:
            return "Elevated", "#f59e0b"
        elif (130 <= systolic < 140) or (80 <= diastolic < 90):
            return "Stage 1", "#ef4444"
        else:
            return "Stage 2", "#dc2626"
    
    def get_glucose_status(glucose):
        """Status gula darah"""
        if glucose < 100:
            return "Normal", "#10b981"
        elif 100 <= glucose < 126:
            return "Prediabetes", "#f59e0b"
        else:
            return "Diabetes", "#ef4444"
    
    def get_age_status(age):
        """Status usia"""
        if age < 30:
            return "Muda", "#3b82f6"
        elif 30 <= age < 45:
            return "Dewasa", "#10b981"
        elif 45 <= age < 60:
            return "Pra-Lansia", "#f59e0b"
        else:
            return "Lansia", "#ef4444"
    
    def get_bmi_color(bmi_status):
        """Warna berdasarkan kategori BMI"""
        if bmi_status == "Kurus":
            return "#3b82f6"
        elif bmi_status == "Normal":
            return "#10b981"
        elif bmi_status == "Gemuk":
            return "#f59e0b"
        else:  # Obesitas
            return "#ef4444"
    
    # Header
    st.markdown(f"""
    <div class="result-card {d['risk_class']}">
        <h2 style="margin-top: 0; text-align: center;">📊 Hasil Analisis Kolesterol</h2>
        <div style="text-align: center; margin-bottom: 1rem;">
            <p style="color: #64748b; margin: 0;">{d['timestamp']}</p>
            <p style="color: #64748b; margin: 0.2rem 0 0 0;">Model: Logistic Regression</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Main Content
    col1, col2 = st.columns([3, 2])
    
    with col1:
        # Status Box
        if d['status'] == 'tinggi':
            st.markdown("""
            <div style="background: #fee2e2; padding: 1.5rem; border-radius: 12px; border: 2px solid #ef4444; margin-bottom: 1.5rem;">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <span style="font-size: 2.5rem;">⚠️</span>
                    <div>
                        <h3 style="color: #dc2626; margin: 0;">RISIKO TINGGI</h3>
                        <p style="color: #991b1b; margin: 0.2rem 0 0 0;">Perhatian! Segera konsultasi dokter.</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        elif d['status'] == 'sedang':
            st.markdown("""
            <div style="background: #fef3c7; padding: 1.5rem; border-radius: 12px; border: 2px solid #f59e0b; margin-bottom: 1.5rem;">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <span style="font-size: 2.5rem;">📈</span>
                    <div>
                        <h3 style="color: #d97706; margin: 0;">RISIKO SEDANG</h3>
                        <p style="color: #92400e; margin: 0.2rem 0 0 0;">Perlu perhatian dan pemantauan rutin.</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background: #d1fae5; padding: 1.5rem; border-radius: 12px; border: 2px solid #10b981; margin-bottom: 1.5rem;">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <span style="font-size: 2.5rem;">✅</span>
                    <div>
                        <h3 style="color: #059669; margin: 0;">RISIKO RENDAH</h3>
                        <p style="color: #065f46; margin: 0.2rem 0 0 0;">Pertahankan gaya hidup sehat.</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Probabilitas
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 1.5rem; border-radius: 12px; border: 1px solid #e2e8f0; margin-bottom: 1.5rem;">
            <div style="text-align: center;">
                <h4 style="color: #64748b; margin-bottom: 0.5rem;">Probabilitas Risiko Kolesterol</h4>
                <h2 style="color: #4f46e5; font-size: 3rem; margin: 0.5rem 0;">{d['probability']}%</h2>
                <p style="color: #94a3b8; font-size: 0.9rem; margin: 0;">
                    Prediksi: <strong>{'Kolesterol Tinggi' if d['prediction'] == 1 else 'Kolesterol Normal'}</strong>
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Progress Bar
        st.progress(int(d['probability']))
        
        cols = st.columns(3)
        with cols[0]: 
            st.markdown("""
            <div style="text-align: center;">
                <small style="color: #10b981;">Rendah<br>(0-39%)</small>
            </div>
            """, unsafe_allow_html=True)
        with cols[1]: 
            st.markdown("""
            <div style="text-align: center;">
                <small style="color: #f59e0b;">Sedang<br>(40-69%)</small>
            </div>
            """, unsafe_allow_html=True)
        with cols[2]: 
            st.markdown("""
            <div style="text-align: center;">
                <small style="color: #ef4444;">Tinggi<br>(70-100%)</small>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        # Detail Parameter dengan Kategori
        st.markdown("### 📋 Data Pemeriksaan & Status")
        
        # Hitung kategori untuk setiap parameter
        age_status, age_color = get_age_status(d['age'])
        bp_status, bp_color = get_bp_status(d['systolic'], d['diastolic'])
        glucose_status, glucose_color = get_glucose_status(d['glucose'])
        bmi_color = get_bmi_color(d['bmi_status'])
        
        details = [
            ("👤 Usia", f"{d['age']} tahun", age_status, age_color),
            ("⚖️ Berat Badan", f"{d['weight']} kg", f"BMI: {d['bmi']:.1f}", "#4f46e5"),
            ("📏 Tinggi Badan", f"{d['height']} cm", "", "#64748b"),
            ("📊 BMI", f"{d['bmi']:.1f}", d['bmi_status'], bmi_color),
            ("❤️ Sistolik", f"{d['systolic']} mmHg", bp_status, bp_color),
            ("💓 Diastolik", f"{d['diastolic']} mmHg", "", "#64748b"),
            ("🍬 Gula Darah", f"{d['glucose']} mg/dL", glucose_status, glucose_color),
        ]
        
        for icon_text, value, status, color in details:
            if status:  # Jika ada status
                st.markdown(f"""
                <div style="background: #f8fafc; padding: 0.8rem; border-radius: 8px; margin-bottom: 0.5rem; border: 1px solid #e2e8f0;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="color: #64748b; font-size: 0.9rem;">{icon_text}</span>
                        </div>
                        <div style="text-align: right;">
                            <div style="font-weight: 600; font-size: 0.95rem; color: #1e293b;">{value}</div>
                            <div style="font-size: 0.8rem; color: {color}; font-weight: 600; margin-top: 2px;">
                                {status}
                            </div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:  # Jika tidak ada status
                st.markdown(f"""
                <div style="background: #f8fafc; padding: 0.8rem; border-radius: 8px; margin-bottom: 0.5rem; border: 1px solid #e2e8f0;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="color: #64748b; font-size: 0.9rem;">{icon_text}</span>
                        <div style="text-align: right;">
                            <span style="font-weight: 600; font-size: 0.95rem; color: #1e293b;">{value}</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    # Separator
    st.markdown("---")
    
    # Rekomendasi
    st.markdown("### 🎯 Rekomendasi Kesehatan")
    
    # Tampilkan rekomendasi sesuai status
    if d['status'] == 'tinggi':
        st.error(d['advice'])
    elif d['status'] == 'sedang':
        st.warning(d['advice'])
    else:
        st.success(d['advice'])
    
    # Informasi Model
    with st.expander("ℹ️ Informasi Teknis Model"):
        st.markdown("""
        **Model yang digunakan:** Logistic Regression  
        **Training data:** `kolesterol.csv` (usia 18-80 tahun)  
        **Jumlah data:** 63 samples  
        **Fitur yang digunakan:**
        - Usia (tahun)
        - Berat Badan (kg)
        - Tinggi Badan (cm)
        - BMI
        - Tekanan Darah Sistolik (mmHg)
        - Tekanan Darah Diastolik (mmHg)
        - Gula Darah (mg/dL)
        
        **Preprocessing:** StandardScaler  
        **Class weight:** Balanced  
        **Update terakhir:** Model dilatih dengan dataset extend_kolesterol_csv.py
        """)
    
    # Action Buttons - FINAL FIXED VERSION
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Analisis Baru", use_container_width=True, key="btn_new_analysis"):
            st.session_state.mode = "input"
            st.session_state.hasil = None
            st.rerun()
    
    with col2:
        if st.button("📥 Simpan Hasil", use_container_width=True,       disabled=not st.session_state.login, key="btn_save_result"):
            # Hasil sudah otomatis tersimpan ketika dibuat
            st.success("✅ Hasil telah tersimpan di riwayat!")
            time.sleep(0.5)
    
    with col3:
        if st.button("📜 Lihat Riwayat", use_container_width=True, disabled=not st.session_state.login, key="btn_view_history"):
            # Gunakan query parameter untuk navigasi ke history
            st.query_params["page"] = "riwayat"
            st.rerun()

# ======================================================
# HISTORY PAGE - SEDERHANA
# ======================================================
def history_page():
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    
    st.subheader("📜 Riwayat Pemeriksaan")
    
    if not st.session_state.login:
        st.warning("⚠️ Silakan login terlebih dahulu untuk melihat riwayat.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    if not st.session_state.current_user_history:
        st.info("📭 Belum ada riwayat pemeriksaan. Lakukan pemeriksaan pertama Anda!")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Statistik
    total_checks = len(st.session_state.current_user_history)
    avg_prob = np.mean([h['probability'] for h in st.session_state.current_user_history])
    latest_status = st.session_state.current_user_history[-1]['status']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Pemeriksaan", total_checks)
    with col2:
        st.metric("Rata-rata Risiko", f"{avg_prob:.1f}%")
    with col3:
        status_text = "Tinggi" if latest_status == 'tinggi' else "Sedang" if latest_status == 'sedang' else "Rendah"
        st.metric("Status Terakhir", status_text)
    
    # Tabel Riwayat
    st.markdown("### 📋 Daftar Pemeriksaan")
    
    history_df = pd.DataFrame(st.session_state.current_user_history)
    display_df = history_df[['timestamp', 'probability', 'kondisi', 'bmi', 'age']].copy()
    display_df.columns = ['Waktu', 'Risiko (%)', 'Kategori', 'BMI', 'Usia']
    display_df['Risiko (%)'] = display_df['Risiko (%)'].apply(lambda x: f"{x:.1f}%")
    display_df['BMI'] = display_df['BMI'].apply(lambda x: f"{x:.1f}")
    display_df = display_df.sort_values('Waktu', ascending=False)
    
    # Tampilkan tabel
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )
    
    # Detail
    st.markdown("### 🔍 Detail Pemeriksaan")
    for i, h in enumerate(reversed(st.session_state.current_user_history[-5:]), 1):
        with st.expander(f"Pemeriksaan {i} - {h['timestamp']}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Probabilitas**: {h['probability']}%")
                st.write(f"**Prediksi**: {'Kolesterol Tinggi' if h['prediction'] == 1 else 'Kolesterol Normal'}")
                st.write(f"**Kategori**: {h['kondisi']}")
                st.write(f"**Usia**: {h['age']} tahun")
            with col2:
                st.write(f"**BMI**: {h['bmi']} ({h['bmi_status']})")
                st.write(f"**Berat/Tinggi**: {h['weight']} kg / {h['height']} cm")
                st.write(f"**Tekanan Darah**: {h['systolic']}/{h['diastolic']}")
                st.write(f"**Gula Darah**: {h['glucose']} mg/dL")
    
    # Tombol Clear - WORKING VERSION
    st.markdown("---")
    
    if st.button("🗑️ Hapus Semua Riwayat", type="secondary", use_container_width=True, key="btn_delete_history"):
        st.session_state.show_delete_confirm = True
    
    # Tampilkan konfirmasi jika tombol ditekan
    if st.session_state.show_delete_confirm:
        st.warning("⚠️ Anda yakin ingin menghapus SEMUA riwayat pemeriksaan?")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Ya, Hapus", key="yes_delete", use_container_width=True):
                # Hapus history
                st.session_state.current_user_history = []
                st.session_state.history = [
                    h for h in st.session_state.history 
                    if h.get("user") != st.session_state.user_email
                ]
                st.session_state.show_delete_confirm = False
                st.success("✅ Riwayat telah dihapus!")
                time.sleep(1)
                st.rerun()
        
        with col2:
            if st.button("❌ Batal", key="no_delete", use_container_width=True):
                st.session_state.show_delete_confirm = False
                st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

# ======================================================
# ROUTING
# ======================================================
if menu == "🔐 Login":
    login_page()
elif menu == "📝 Pemeriksaan":
    if st.session_state.mode == "input":
        input_page()
    else:
        if st.session_state.hasil:
            result_page()
        else:
            st.session_state.mode = "input"
            st.rerun()
elif menu == "📜 Riwayat":
    history_page()

# ======================================================
# FOOTER
# ======================================================
st.markdown("---")

footer_html = """
<div style="
    background-color: #f8fafc;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
    padding: 1.5rem;
    margin-top: 2rem;
">
    <div style="text-align: center;">
        <p style="color: #1e293b; font-size: 1rem; font-weight: 700; margin-bottom: 0.5rem;">
            🩺 <span style="color: #4f46e5;">Klinik Sehat</span> | Sistem Prediksi Kolesterol v3.0
        </p>
        <p style="color: #64748b; font-size: 0.9rem; margin: 0;">
            © 2024 - Model Logistic Regression | Dataset: kolesterol.csv (63 samples)
        </p>
        <p style="color: #94a3b8; font-size: 0.8rem; margin: 0.2rem 0 0 0;">
            Usia 18-80 tahun | Menggunakan StandardScaler | Fitur: 7 variabel kesehatan
        </p>
    </div>
</div>
"""

st.markdown(footer_html, unsafe_allow_html=True)