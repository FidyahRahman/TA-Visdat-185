import pandas as pd
import streamlit as st
import plotly.express as px

# ==============================================================================
# 1. CONFIGURASI HALAMAN STREAMLIT
# ==============================================================================
st.set_page_config(
    page_title="Dashboard Performa Mahasiswa",
    page_icon="🎓",
    layout="wide"
)

# ==============================================================================
# 2. LOAD & WRANGLING DATASET (DENGAN CACHING)
# ==============================================================================
@st.cache_data
def load_and_clean_data():
    # Load dataset
    file_path = "global_university_students_performance_habits_10000.csv"
    df = pd.read_csv(file_path)
    
    # 1. Standardisasi Nama Kolom (Snake Case)
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    
    # 2. Handling Missing Values pada AI tool
    df['favorite_ai_tool'] = df['favorite_ai_tool'].fillna('None')
    
    # 3. Validasi & Clipping Outliers
    df['gpa'] = df['gpa'].clip(lower=0.0, upper=4.0)
    df['class_attendance_percent'] = df['class_attendance_percent'].clip(lower=0, upper=100)
    
    # 4. Feature Engineering
    df['total_academic_hours'] = df['study_hours_per_day'] + df['ai_tool_usage_hours']
    
    return df

# Memanggil fungsi load data
try:
    df = load_and_clean_data()
except FileNotFoundError:
    st.error("❌ File 'global_university_students_performance_habits_10000.csv' tidak ditemukan. Pastikan ditaruh di folder yang sama!")
    st.stop()

# ==============================================================================
# 3. SIDEBAR (FILTER DATA)
# ==============================================================================
st.sidebar.header("🔍 Filter Data")

# Filter Jurusan
all_majors = df['major'].unique().tolist()
selected_majors = st.sidebar.multiselect(
    "Pilih Jurusan:",
    options=all_majors,
    default=all_majors[:4]
)

# Filter Negara
all_countries = df['country'].unique().tolist()
selected_countries = st.sidebar.multiselect(
    "Pilih Negara:",
    options=all_countries,
    default=all_countries[:5]
)

# Penerapan Filter
filtered_df = df[
    (df['major'].isin(selected_majors)) & 
    (df['country'].isin(selected_countries))
]

# ==============================================================================
# 4. TAMPILAN DASHBOARD UTAMA
# ==============================================================================
st.title("🎓 Dashboard Performa & Kebiasaan Mahasiswa Global")
st.markdown("Analisis interaktif mengenai pengaruh kebiasaan belajar, penggunaan AI, dan kesehatan mental terhadap prestasi akademik.")

st.divider()

# --- METRIK UTAMA (KPIs) ---
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Mahasiswa (Filtered)", f"{len(filtered_df):,} orang")
m2.metric("Rata-rata GPA", f"{filtered_df['gpa'].mean():.2f}")
m3.metric("Rata-rata Jam Belajar", f"{filtered_df['study_hours_per_day'].mean():.1f} jam/hari")
m4.metric("Rata-rata Jam Tidur", f"{filtered_df['sleep_hours'].mean():.1f} jam/hari")

st.divider()

# --- VISUALISASI ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📌 Hubungan Jam Belajar vs Nilai Ujian Akhir")
    fig_scatter = px.scatter(
        filtered_df,
        x="study_hours_per_day",
        y="final_exam_score",
        color="favorite_ai_tool",
        hover_data=["major", "gpa"],
        labels={"study_hours_per_day": "Jam Belajar per Hari", "final_exam_score": "Nilai Ujian Akhir"},
        template="plotly_white"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

with col_right:
    st.subheader("📌 Distribusi GPA berdasarkan Jurusan")
    fig_box = px.box(
        filtered_df,
        x="major",
        y="gpa",
        color="major",
        labels={"major": "Jurusan", "gpa": "GPA"},
        template="plotly_white"
    )
    st.plotly_chart(fig_box, use_container_width=True)

col_bottom1, col_bottom2 = st.columns(2)

with col_bottom1:
    st.subheader("📌 Popularitas Penggunaan Tool AI")
    ai_data = filtered_df['favorite_ai_tool'].value_counts().reset_index()
    ai_data.columns = ['Tool AI', 'Jumlah Mahasiswa']
    fig_bar = px.bar(
        ai_data,
        x='Tool AI',
        y='Jumlah Mahasiswa',
        color='Tool AI',
        template="plotly_white"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_bottom2:
    st.subheader("📌 Jam Tidur vs Tingkat Stress Mental")
    fig_stress = px.density_heatmap(
        filtered_df,
        x="mental_stress_level",
        y="sleep_hours",
        labels={"mental_stress_level": "Tingkat Stress Mental", "sleep_hours": "Jam Tidur"},
        color_continuous_scale="Viridis",
        template="plotly_white"
    )
    st.plotly_chart(fig_stress, use_container_width=True)

# --- TABEL DATA WRANGLED ---
with st.expander("👀 Lihat Sampel Data Hasil Pembersihan (Data Wrangled)"):
    st.dataframe(filtered_df.head(50))