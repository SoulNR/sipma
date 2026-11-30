"""Aplikasi web SIPMA — Sistem Informasi Prediksi Mahasiswa dan Akademik (Shadcn UI)."""

from __future__ import annotations

import base64
import hmac
import json
import textwrap
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
import streamlit_shadcn_ui as ui

from utils import (
    APPLICATION_MODE_MAP,
    ATTENDANCE_MAP,
    BINARY_YES_NO_MAP,
    COURSE_MAP,
    DATA_PATH,
    FEATURE_LABELS_ID,
    GENDER_MAP,
    MARITAL_STATUS_MAP,
    METRICS_PATH,
    MODEL_PATH,
    classify_dropout_risk,
    explain_local_factors,
    load_dataset,
    validate_and_prepare_input,
)

LOGO_PATH = Path(__file__).resolve().parent / "assets" / "sipma_logo.png"

st.set_page_config(
    page_title="SIPMA — Sistem Informasi Prediksi Mahasiswa dan Akademik",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)

SHADCN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --background: #ffffff;
    --foreground: #09090b;
    --muted: #f4f4f5;
    --muted-foreground: #71717a;
    --border: #e4e4e7;
    --primary: #18181b;
    --primary-foreground: #fafafa;
}

*, *::before, *::after {
    box-sizing: border-box;
}

html, body, .stApp {
    color: var(--foreground);
}

html, body, .stApp, h1, h2, h3, h4, p, label, input, select, textarea, button {
    font-family: 'Geist', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
}

[data-testid="stIconMaterial"],
.material-symbols-rounded {
    font-family: 'Material Symbols Rounded' !important;
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: #ffffff !important;
    overflow-x: hidden !important;
    max-width: 100vw !important;
}

[data-testid="stMain"],
[data-testid="stHorizontalBlock"],
[data-testid="stColumn"],
[data-testid="stVerticalBlock"],
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stElementContainer"],
[data-testid="stForm"],
[data-testid="stIFrame"],
[data-testid="stCustomComponentV2"],
iframe {
    min-width: 0 !important;
    max-width: 100% !important;
}

.stApp {
    background-color: #ffffff;
}

/* Sembunyikan toolbar kanan (Running/Stop, Deploy, Menu 3 titik) dan footer; pertahankan header agar toggle sidebar berfungsi */
[data-testid="stAppDeployButton"],
.stAppDeployButton,
[data-testid="stStatusWidget"],
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
#MainMenu,
footer {
    display: none !important;
    visibility: hidden !important;
}

[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.96) !important;
    border-bottom: 1px solid #e4e4e7;
    height: 3.1rem !important;
    min-height: 3.1rem !important;
}

/* Sidebar Shadcn dashboard-01: hanya lebar 245px saat terbuka; 0px saat tertutup */
[data-testid="stSidebar"] {
    background-color: #fafafa !important;
    border-right: 1px solid #e4e4e7 !important;
}

[data-testid="stSidebar"][aria-expanded="true"] {
    min-width: 245px !important;
    max-width: 260px !important;
}

[data-testid="stSidebar"][aria-expanded="false"] {
    min-width: 0 !important;
    width: 0 !important;
    border-right: none !important;
}

.eg-sidebar-brand-row {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.15rem;
}

.eg-brand-mark {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background-color: #18181b;
    color: #fafafa;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    flex-shrink: 0;
}

.eg-sidebar-brand {
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #09090b;
    margin: 0;
    line-height: 1.2;
}

.eg-sidebar-sub {
    font-size: 0.78rem;
    color: #71717a;
    margin: 0;
}

.eg-sidebar-section {
    display: block;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #71717a;
    padding: 0.65rem 0 0.35rem 0.15rem;
    margin: 0 !important;
    line-height: 1.25;
}

/* Grid KPI responsif ala Shadcn dashboard-01 (4 col -> 2 col -> 1 col, tanpa terpotong) */
.eg-kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.9rem;
    margin-bottom: 1.15rem;
}

@media (max-width: 1024px) {
    .eg-kpi-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 540px) {
    .eg-kpi-grid {
        grid-template-columns: 1fr;
    }
}

.eg-kpi-card {
    background: linear-gradient(180deg, #ffffff 0%, #fafafa 100%);
    border: 1px solid #e4e4e7;
    border-radius: 12px;
    padding: 1rem 1.15rem;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03);
    min-width: 0;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.eg-kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.5rem;
    margin-bottom: 0.45rem;
}

.eg-kpi-label {
    font-size: 0.79rem;
    font-weight: 500;
    color: #71717a;
    margin: 0;
    line-height: 1.25;
}

.eg-kpi-pill {
    font-size: 0.7rem;
    font-weight: 500;
    color: #09090b;
    background-color: #ffffff;
    border: 1px solid #e4e4e7;
    border-radius: 999px;
    padding: 0.12rem 0.5rem;
    white-space: nowrap;
    flex-shrink: 0;
}

.eg-kpi-value {
    font-size: 1.45rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #09090b;
    margin: 0 0 0.4rem 0;
    line-height: 1.2;
    font-variant-numeric: tabular-nums;
}

.eg-kpi-foot {
    font-size: 0.76rem;
    color: #71717a;
    margin: 0;
    line-height: 1.35;
}

.eg-sidebar-user {
    background-color: #ffffff;
    border: 1px solid #e4e4e7;
    border-radius: 10px;
    padding: 0.55rem 0.7rem;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}

.eg-user-avatar {
    width: 30px;
    height: 30px;
    border-radius: 999px;
    background-color: #18181b;
    color: #fafafa;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    flex-shrink: 0;
}

.eg-sidebar-user-label {
    font-size: 0.68rem;
    color: #71717a;
    margin: 0;
    line-height: 1.2;
}

.eg-sidebar-user-name {
    font-size: 0.84rem;
    font-weight: 600;
    color: #09090b;
    margin: 0;
    line-height: 1.3;
}

/* Navigasi sidebar rata kiri dengan ikon ala Shadcn dashboard-01 */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.35rem !important;
}

[data-testid="stSidebar"] div.stButton {
    margin-bottom: 0.05rem !important;
}

[data-testid="stSidebar"] [data-testid="stBaseButton-primary"],
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"],
[data-testid="stSidebar"] div.stButton > button {
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    text-align: left !important;
    width: 100% !important;
    gap: 0.55rem !important;
    min-height: 36px !important;
    height: 36px !important;
    padding: 0.35rem 0.7rem !important;
    font-size: 0.855rem !important;
    font-weight: 500 !important;
    border-radius: 8px !important;
    box-shadow: none !important;
    transition: background-color 0.15s ease, color 0.15s ease !important;
}

[data-testid="stSidebar"] div.stButton > button > div,
[data-testid="stSidebar"] div.stButton > button [data-testid="stMarkdownContainer"] {
    display: flex !important;
    justify-content: flex-start !important;
    text-align: left !important;
}

[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
    background-color: #18181b !important;
    color: #fafafa !important;
    border: 1px solid #18181b !important;
}

[data-testid="stSidebar"] div.stButton > button[kind="primary"] p,
[data-testid="stSidebar"] div.stButton > button[kind="primary"] span {
    color: #fafafa !important;
}

[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {
    background-color: transparent !important;
    color: #3f3f46 !important;
    border: 1px solid transparent !important;
}

[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {
    background-color: #f4f4f5 !important;
    color: #09090b !important;
}

[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 1280px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding-top: 3.75rem !important;
    padding-bottom: 2.75rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    font-variant-numeric: tabular-nums;
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"],
    .block-container {
        width: 100% !important;
        max-width: 100% !important;
        padding-top: 3.4rem !important;
        padding-bottom: 2rem !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
    }
    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 0.75rem !important;
    }
    [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
    }
    h1.eg-page-title {
        font-size: 1.35rem !important;
    }
}

/* Tipografi header bersih ala Shadcn Dashboard */
.eg-header-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 1rem;
    flex-wrap: wrap;
    padding-bottom: 1rem;
    margin-bottom: 1.25rem;
    border-bottom: 1px solid #e4e4e7;
}

h1.eg-page-title {
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em !important;
    color: #09090b !important;
    margin: 0 0 0.25rem 0 !important;
    padding: 0 !important;
    line-height: 1.2 !important;
}

.eg-page-desc {
    font-size: 0.92rem;
    color: #71717a;
    margin: 0 0 0.4rem 0;
    line-height: 1.5;
}

.eg-card-title {
    font-size: 1.05rem;
    font-weight: 600;
    letter-spacing: -0.015em;
    color: #09090b;
    margin: 0 0 0.2rem 0;
}

.eg-card-desc {
    font-size: 0.84rem;
    color: #71717a;
    margin: 0 0 0.95rem 0;
}

.eg-chart-heading {
    font-size: 0.94rem;
    font-weight: 600;
    color: #09090b;
    margin: 0.65rem 0 0.35rem 0;
}

/* Container Streamlit menyatu dengan border Shadcn 1px solid #e4e4e7 */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff !important;
    border: 1px solid #e4e4e7 !important;
    border-radius: 12px !important;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03) !important;
}

/* Input form gaya Shadcn: latar putih bersih, border #e4e4e7, radius 8px */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    border-radius: 8px !important;
    border-color: #e4e4e7 !important;
    background-color: #ffffff !important;
}

/* Tombol form submit & tombol utama bawaan Streamlit mengikuti warna primary Shadcn */
div.stFormSubmitButton > button,
div.stButton > button[kind="primary"],
[data-testid="stBaseButton-primary"] {
    background-color: #18181b !important;
    color: #fafafa !important;
    border: 1px solid #18181b !important;
    border-radius: 8px !important;
    min-height: 44px !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    box-shadow: none !important;
}

div.stFormSubmitButton > button *,
div.stButton > button[kind="primary"] *,
[data-testid="stBaseButton-primary"] * {
    color: #fafafa !important;
}

div.stFormSubmitButton > button:hover,
div.stButton > button[kind="primary"]:hover {
    background-color: #27272a !important;
}

div.stButton > button[kind="secondary"] {
    background-color: #ffffff !important;
    color: #09090b !important;
    border: 1px solid #e4e4e7 !important;
    border-radius: 8px !important;
    min-height: 40px !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    box-shadow: none !important;
}

/* Daftar 3 faktor ringkas */
.eg-factor-list {
    margin: 0.45rem 0 0.65rem 0;
    padding-left: 1.2rem;
    color: #09090b;
    font-size: 0.9rem;
    line-height: 1.6;
}

.eg-factor-list li {
    margin-bottom: 0.3rem;
}

/* Status inline pada Cek Risiko */
.eg-status-inline {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    margin-bottom: 0.45rem;
}

.eg-status-dot {
    width: 10px;
    height: 10px;
    border-radius: 999px;
    display: inline-block;
    flex-shrink: 0;
}

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    overflow-x: auto;
}

/* Responsif HP (390px) */
@media (max-width: 768px) {
    .block-container {
        padding-top: 3rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    h1.eg-page-title {
        font-size: 1.45rem !important;
    }
    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 0.75rem !important;
    }
    [data-testid="column"] {
        width: 100% !important;
        flex: 1 1 100% !important;
    }
}
</style>
"""

st.markdown(SHADCN_CSS, unsafe_allow_html=True)

DEMO_ACCOUNTS = {
    "mahasiswa": "eduguard123",
    "dosen": "eduguard123",
}


@st.cache_resource(show_spinner=False)
def load_model_bundle() -> dict[str, Any] | None:
    """Memuat artefak model terlatih jika tersedia."""
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


@st.cache_data(show_spinner=False)
def load_metrics_summary() -> dict[str, Any]:
    """Memuat ringkasan metrik eksperimen dan EDA."""
    with open(METRICS_PATH, encoding="utf-8") as f:
        return json.load(f)


@st.cache_data(show_spinner=False)
def load_raw_eda_df() -> pd.DataFrame:
    """Memuat dataset UCI untuk tab Eksplorasi Data."""
    return load_dataset(DATA_PATH)


def _format_option(code: int, mapping: dict[int, str], fallback_prefix: str = "Kode") -> str:
    return mapping.get(code, f"{fallback_prefix} {code}")


def _wrap_label(text: str, width: int = 26) -> str:
    return "<br>".join(textwrap.wrap(text, width=width))


def _render_shadcn_header(title: str, description: str, badge_items: list[tuple[str, str]]) -> None:
    col_t, col_b = st.columns([2.4, 1.0], vertical_alignment="center")
    with col_t:
        st.markdown(
            f"""
            <div>
                <h1 class="eg-page-title">{title}</h1>
                <p class="eg-page-desc">{description}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_b:
        ui.badges(items=badge_items, key=f"hdr_badges_{title}")
    st.markdown('<hr style="border:none;border-top:1px solid #e4e4e7;margin:0.4rem 0 1.25rem 0;">', unsafe_allow_html=True)


def _format_cautious_factor(f_item: dict[str, Any]) -> str:
    """Mengubah faktor model menjadi kalimat bahasa sehari-hari yang hati-hati (non-kausal)."""
    feat = f_item["feature"]
    delta = f_item["delta_dropout"]
    val = f_item["input_value"]

    if feat == "Curricular units 1st sem (grade)":
        if delta > 0:
            return f"Nilai rata-rata semester 1 relatif rendah ({val} pada skala 0–20)"
        return f"Nilai rata-rata semester 1 tergolong baik ({val} pada skala 0–20)"
    if feat == "Curricular units 1st sem (approved)":
        if delta > 0:
            return f"Jumlah mata kuliah lulus semester 1 masih sedikit ({val} mata kuliah)"
        return f"Jumlah mata kuliah lulus semester 1 cukup tinggi ({val} mata kuliah)"
    if feat == "Curricular units 1st sem (enrolled)":
        return f"Beban mata kuliah yang diambil pada semester 1 ({val} mata kuliah)"
    if feat == "Tuition fees up to date":
        if delta > 0:
            return "Pembayaran kuliah pada semester berjalan tercatat belum lancar"
        return "Pembayaran kuliah pada semester berjalan tercatat lancar"
    if feat == "Debtor":
        if delta > 0:
            return "Mahasiswa tercatat memiliki tunggakan biaya kuliah"
        return "Mahasiswa tidak memiliki catatan tunggakan biaya kuliah"
    if feat == "Scholarship holder":
        if delta > 0:
            return "Tidak terdaftar sebagai penerima beasiswa pada data simulasi"
        return "Status penerima beasiswa tercatat sebagai faktor pelindung dalam pola data"
    if feat == "Age at enrollment":
        return f"Usia saat masuk kuliah ({val} tahun) berbeda dari rata-rata mahasiswa reguler"
    direction = "berkaitan dengan peluang putus kuliah lebih tinggi" if delta > 0 else "berkaitan dengan peluang bertahan lebih baik"
    return f"{f_item['label_id']} ({direction})"


@st.cache_data(show_spinner=False)
def _get_logo_b64() -> str:
    """Membaca logo SIPMA menjadi base64 data URI agar tampil stabil di semua rute."""
    if not LOGO_PATH.exists():
        return ""
    return base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")


def _get_logo_html(size_px: int = 32) -> str:
    b64 = _get_logo_b64()
    if not b64:
        return '<span class="eg-brand-mark">SP</span>'
    return (
        f'<img src="data:image/png;base64,{b64}" alt="Logo SIPMA" '
        f'style="width:{size_px}px;height:{size_px}px;border-radius:8px;'
        f'border:1px solid #e4e4e7;object-fit:cover;flex-shrink:0;background:#fafafa;" />'
    )


def render_login_page() -> None:
    """Menampilkan halaman login simulasi bersih bergaya Shadcn UI."""
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"],
        [data-testid="stHeader"] { display: none !important; }
        [data-testid="stMainBlockContainer"],
        .block-container {
            max-width: 880px !important;
            margin-left: auto !important;
            margin-right: auto !important;
            padding-top: 4.5rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }
        @media (max-width: 768px) {
            [data-testid="stMainBlockContainer"],
            .block-container {
                width: 100% !important;
                max-width: 100% !important;
                padding-top: 1.25rem !important;
                padding-left: 0.85rem !important;
                padding-right: 0.85rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col_login, col_info = st.columns([1.05, 1.0], gap="large")

    with col_login:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="eg-sidebar-brand-row" style="margin-bottom:0.35rem;">
                    {_get_logo_html(36)}
                    <h1 class="eg-page-title" style="font-size:1.45rem !important;margin:0 !important;">SIPMA</h1>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                '<p class="eg-page-desc" style="margin-bottom:1.1rem;">Sistem Informasi Prediksi Mahasiswa dan Akademik</p>',
                unsafe_allow_html=True,
            )

            with st.form("login_form", border=False):
                username = st.text_input("Username", placeholder="Contoh: mahasiswa")
                password = st.text_input("Password", type="password", placeholder="Masukkan password")
                login_btn = st.form_submit_button("Masuk", type="primary", use_container_width=True)

            if login_btn:
                u_clean = username.strip().lower()
                expected = DEMO_ACCOUNTS.get(u_clean)
                if expected is not None and hmac.compare_digest(password, expected):
                    st.session_state["auth_user"] = u_clean
                    st.rerun()
                else:
                    ui.alert(
                        title="Login gagal",
                        description="Username atau password salah. Gunakan akun demo atau klik Masuk Cepat.",
                        variant="destructive",
                        key="login_err_alert",
                    )

            if ui.button("Masuk Cepat (Mode Demo)", variant="outline", width="stretch", key="quick_demo_login"):
                st.session_state["auth_user"] = "tamu-demo"
                st.rerun()

    with col_info:
        ui.card(
            title="Info Singkat Akun Demo",
            description="Akses pengujian aplikasi tugas kuliah Machine Learning",
            content="Username: mahasiswa atau dosen  |  Password: eduguard123. Anda juga dapat menekan Masuk Cepat (Mode Demo) tanpa mengetik password.",
            footer="Dataset publik UCI #697 (bukan sistem akademik resmi kampus).",
            key="login_info_card",
        )


def page_mulai_di_sini(bundle: dict[str, Any] | None) -> None:
    _render_shadcn_header(
        "Prediksi Risiko Putus Kuliah",
        "Masukkan data mahasiswa untuk melihat peluang status akademik dan faktor yang paling berpengaruh.",
        [("SIPMA", "default"), ("UCI #697", "secondary"), ("Semester 1", "outline")],
    )

    kpi_placeholder = st.empty()

    col_left, col_right = st.columns([1.0, 1.15], gap="large")

    with col_left:
        with st.container(border=True):
            st.markdown('<p class="eg-card-title">Data Mahasiswa</p>', unsafe_allow_html=True)
            st.markdown(
                '<p class="eg-card-desc">Isi profil akademik awal (skala nilai UCI 0–20).</p>',
                unsafe_allow_html=True,
            )

            with st.form("quick_predict_form", border=False):
                sem1_grade = st.number_input(
                    "Nilai Rata-rata Semester 1 (skala 0–20)",
                    min_value=0.0,
                    max_value=20.0,
                    value=12.30,
                    step=0.10,
                    format="%.2f",
                    help="Dataset UCI memakai skala nilai 0 sampai 20 (bukan IPK 0–4,0).",
                )
                sem2_note_grade = st.number_input(
                    "Nilai Rata-rata Semester 2 (skala 0–20, catatan pembanding)",
                    min_value=0.0,
                    max_value=20.0,
                    value=12.20,
                    step=0.10,
                    format="%.2f",
                    help="Disimpan sebagai pembanding; model peringatan dini hanya memakai data Semester 1.",
                )
                approved_sem1 = st.number_input(
                    "Jumlah Mata Kuliah Lulus",
                    min_value=0,
                    max_value=30,
                    value=5,
                    step=1,
                )
                scholarship_opt = st.selectbox(
                    "Status Beasiswa",
                    options=["Tidak Memiliki Beasiswa", "Memiliki Beasiswa"],
                )
                payment_opt = st.selectbox(
                    "Status Pembayaran Kuliah",
                    options=["Lancar", "Belum Lunas", "Menunggak"],
                )
                age_val = st.number_input(
                    "Usia Saat Masuk",
                    min_value=16,
                    max_value=80,
                    value=18,
                    step=1,
                )
                submitted = st.form_submit_button(
                    "Lihat Hasil Prediksi",
                    type="primary",
                    use_container_width=True,
                )

            if submitted:
                with st.spinner("Menghitung peluang status akademik..."):
                    st.session_state["quick_submitted"] = True
                    st.session_state["quick_inputs"] = {
                        "sem1_grade": sem1_grade,
                        "sem2_grade": sem2_note_grade,
                        "approved": approved_sem1,
                        "scholarship": scholarship_opt,
                        "payment": payment_opt,
                        "age": age_val,
                    }

    with col_right:
        with st.container(border=True):
            st.markdown('<p class="eg-card-title">Hasil Prediksi</p>', unsafe_allow_html=True)
            st.markdown(
                '<p class="eg-card-desc">Distribusi peluang 3 status akademik dan faktor dominan.</p>',
                unsafe_allow_html=True,
            )

            if not st.session_state.get("quick_submitted", False):
                ui.alert(
                    title="Belum ada data yang diproses",
                    description="Isi Data Mahasiswa di sebelah kiri lalu tekan tombol Lihat Hasil Prediksi.",
                    key="quick_empty_alert",
                )
                st.caption(
                    "Catatan skala: Nilai memakai skala dataset UCI 0–20. Untuk simulasi lengkap "
                    "10 faktor utama dan 20 fitur lanjutan, buka menu Cek Risiko di sidebar."
                )
            else:
                q = st.session_state["quick_inputs"]

                if bundle is None:
                    p_drop, p_enr, p_grad = 18.7, 67.5, 13.8
                    factors_list = [
                        "Nilai rata-rata semester yang rendah",
                        "Jumlah mata kuliah lulus yang sedikit",
                        "Status pembayaran kuliah tidak lancar",
                    ]
                    is_demo = True
                else:
                    defaults = bundle["defaults"]
                    feature_cols = bundle["feature_cols"]
                    valid_categories = bundle["valid_categories"]

                    enrolled_est = max(int(defaults["Curricular units 1st sem (enrolled)"]), int(q["approved"]))
                    tuition_up = 1 if q["payment"] == "Lancar" else 0
                    debtor_flag = 1 if q["payment"] == "Menunggak" else 0
                    scholar_flag = 1 if q["scholarship"] == "Memiliki Beasiswa" else 0

                    raw_dict = dict(defaults)
                    raw_dict["Curricular units 1st sem (grade)"] = q["sem1_grade"]
                    raw_dict["Curricular units 1st sem (enrolled)"] = enrolled_est
                    raw_dict["Curricular units 1st sem (approved)"] = q["approved"]
                    raw_dict["Scholarship holder"] = scholar_flag
                    raw_dict["Tuition fees up to date"] = tuition_up
                    raw_dict["Debtor"] = debtor_flag
                    raw_dict["Age at enrollment"] = q["age"]

                    input_df, warns = validate_and_prepare_input(
                        raw_dict,
                        defaults=defaults,
                        feature_cols=feature_cols,
                        valid_categories=valid_categories,
                    )
                    if warns:
                        for w in warns:
                            st.warning(w)

                    pipeline = bundle["pipeline"]
                    cls_order = list(pipeline.classes_)
                    probs_raw = pipeline.predict_proba(input_df[feature_cols])[0]
                    probs_map = {c: float(p) * 100.0 for c, p in zip(cls_order, probs_raw)}

                    p_drop = round(probs_map["Dropout"], 1)
                    p_enr = round(probs_map["Enrolled"], 1)
                    p_grad = round(100.0 - p_drop - p_enr, 1)
                    if p_grad < 0:
                        p_grad = 0.0

                    dropout_idx = cls_order.index("Dropout")
                    raw_factors = explain_local_factors(
                        pipeline=pipeline,
                        input_df=input_df,
                        defaults=defaults,
                        feature_cols=feature_cols,
                        dropout_class_idx=dropout_idx,
                        top_n=6,
                    )
                    seen_texts: set[str] = set()
                    factors_list = []
                    for f_item in raw_factors:
                        txt = _format_cautious_factor(f_item)
                        if txt not in seen_texts:
                            seen_texts.add(txt)
                            factors_list.append(txt)
                        if len(factors_list) == 3:
                            break
                    if not factors_list:
                        factors_list = [
                            "Profil input mendekati nilai rata-rata mahasiswa pada data latih",
                            "Tidak ada faktor ekstrem yang mendorong perubahan peluang secara tajam",
                        ]
                    is_demo = False

                bars = [
                    ("Putus Kuliah", p_drop),
                    ("Masih Kuliah", p_enr),
                    ("Lulus", p_grad),
                ]
                top_label, top_pct = max(bars, key=lambda x: x[1])
                st.session_state["quick_top_label"] = top_label
                st.session_state["quick_top_pct"] = top_pct
                st.session_state["quick_p_drop"] = p_drop

                for idx_b, (lbl, pct) in enumerate(bars):
                    ui.progress(
                        value=round(min(max(pct, 0.0), 100.0), 1),
                        label=f"{lbl} — {pct:.1f}%",
                        show_value=False,
                        key=f"res_prog_{idx_b}",
                    )

                st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
                ui.card(
                    title=f"Peluang {top_label}",
                    content=f"{top_pct:.1f}%",
                    description="Status dengan peluang tertinggi berdasarkan data yang dimasukkan.",
                    key="top_outcome_card",
                )

                st.markdown('<p class="eg-card-title" style="margin-top:0.85rem;">Faktor yang Paling Berpengaruh</p>', unsafe_allow_html=True)
                items_html = "".join(f"<li>{txt}</li>" for txt in factors_list[:3])
                st.markdown(f'<ol class="eg-factor-list">{items_html}</ol>', unsafe_allow_html=True)

                if is_demo:
                    ui.alert(
                        title="Mode DEMO",
                        description="Model terlatih belum ditemukan; angka di atas adalah simulasi demonstrasi.",
                        key="demo_mode_alert",
                    )
                else:
                    st.caption(
                        "Hasil merupakan prediksi pola statistik dari model peringatan dini Semester 1 "
                        "(bukan kepastian masa depan dan bukan hubungan sebab-akibat)."
                    )

    # Render 4 kartu metric Shadcn di baris paling atas setelah state terbaru dihitung
    q_state = st.session_state.get("quick_inputs", {})
    kpi_grade = float(q_state.get("sem1_grade", 12.30))
    kpi_pay = str(q_state.get("payment", "Lancar"))
    kpi_app = int(q_state.get("approved", 5))
    kpi_age = int(q_state.get("age", 18))

    if st.session_state.get("quick_submitted", False) and st.session_state.get("quick_top_label"):
        top_lbl = st.session_state["quick_top_label"]
        top_pct = st.session_state["quick_top_pct"]
        p_drop_val = st.session_state.get("quick_p_drop", 0.0)
        kpi4_val = f"{top_lbl}"
        kpi4_delta = f"{top_pct:.1f}%"
        kpi4_sub = f"Peluang Putus Kuliah: {p_drop_val:.1f}%"
    else:
        kpi4_val = "Siap Simulasi"
        kpi4_delta = f"Usia {kpi_age}"
        kpi4_sub = "Tekan Lihat Hasil Prediksi"

    with kpi_placeholder.container():
        st.markdown(
            f"""
            <div class="eg-kpi-grid">
                <div class="eg-kpi-card">
                    <div class="eg-kpi-top">
                        <p class="eg-kpi-label">Nilai Semester 1</p>
                        <span class="eg-kpi-pill">Skala 0–20</span>
                    </div>
                    <p class="eg-kpi-value">{kpi_grade:.2f} / 20</p>
                    <p class="eg-kpi-foot">Rata-rata nilai awal ↗</p>
                </div>
                <div class="eg-kpi-card">
                    <div class="eg-kpi-top">
                        <p class="eg-kpi-label">Pembayaran Kuliah</p>
                        <span class="eg-kpi-pill">UKT</span>
                    </div>
                    <p class="eg-kpi-value">{kpi_pay}</p>
                    <p class="eg-kpi-foot">Status administrasi biaya</p>
                </div>
                <div class="eg-kpi-card">
                    <div class="eg-kpi-top">
                        <p class="eg-kpi-label">Mata Kuliah Lulus</p>
                        <span class="eg-kpi-pill">Sem 1</span>
                    </div>
                    <p class="eg-kpi-value">{kpi_app} Matkul</p>
                    <p class="eg-kpi-foot">Capaian kelulusan awal</p>
                </div>
                <div class="eg-kpi-card">
                    <div class="eg-kpi-top">
                        <p class="eg-kpi-label">Status Prediksi</p>
                        <span class="eg-kpi-pill">{kpi4_delta}</span>
                    </div>
                    <p class="eg-kpi-value">{kpi4_val}</p>
                    <p class="eg-kpi-foot">{kpi4_sub}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _apply_preset(preset_name: str, defaults: dict[str, Any]) -> None:
    for k, v in defaults.items():
        st.session_state[f"inp_{k}"] = v
    if preset_name == "low_risk":
        st.session_state["inp_Curricular units 1st sem (enrolled)"] = 6
        st.session_state["inp_Curricular units 1st sem (approved)"] = 6
        st.session_state["inp_Curricular units 1st sem (evaluations)"] = 7
        st.session_state["inp_Curricular units 1st sem (grade)"] = 14.5
        st.session_state["inp_Tuition fees up to date"] = 1
        st.session_state["inp_Debtor"] = 0
        st.session_state["inp_Scholarship holder"] = 1
        st.session_state["inp_Age at enrollment"] = 19
        st.session_state["inp_Admission grade"] = 142.0
    elif preset_name == "high_risk":
        st.session_state["inp_Curricular units 1st sem (enrolled)"] = 6
        st.session_state["inp_Curricular units 1st sem (approved)"] = 1
        st.session_state["inp_Curricular units 1st sem (evaluations)"] = 8
        st.session_state["inp_Curricular units 1st sem (grade)"] = 8.5
        st.session_state["inp_Tuition fees up to date"] = 0
        st.session_state["inp_Debtor"] = 1
        st.session_state["inp_Scholarship holder"] = 0
        st.session_state["inp_Age at enrollment"] = 27
        st.session_state["inp_Admission grade"] = 115.0


def page_cek_risiko(bundle: dict[str, Any] | None) -> None:
    _render_shadcn_header(
        "Cek Risiko Lengkap",
        "Simulasi 10 fitur paling penting sesuai skala asli dataset UCI (nilai 0–20) dan 20 fitur pengaturan lanjutan.",
        [("30 Fitur Awal", "default"), ("Skala 0–20", "secondary")],
    )

    if bundle is None:
        ui.alert(
            title="Model belum tersedia",
            description="File model.joblib tidak ditemukan. Jalankan train_model.py terlebih dahulu.",
            variant="destructive",
            key="cek_no_model_alert",
        )
        return

    defaults: dict[str, Any] = bundle["defaults"]
    feature_cols: list[str] = bundle["feature_cols"]
    valid_categories: dict[str, list[int]] = bundle["valid_categories"]
    thresholds: dict[str, float] = bundle["risk_thresholds"]

    for col in feature_cols:
        key = f"inp_{col}"
        if key not in st.session_state:
            st.session_state[key] = defaults[col]

    with st.container(border=True):
        st.markdown('<p class="eg-card-title">10 Faktor Utama Mahasiswa</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="eg-card-desc">Pilih contoh profil cepat atau sesuaikan nilai di bawah ini.</p>',
            unsafe_allow_html=True,
        )
        p1, p2, p3 = st.columns(3)
        with p1:
            if ui.button("Contoh Profil Risiko Rendah", variant="outline", width="stretch", key="btn_preset_low"):
                _apply_preset("low_risk", defaults)
                st.session_state["has_predicted"] = False
                st.rerun()
        with p2:
            if ui.button("Contoh Profil Risiko Tinggi", variant="outline", width="stretch", key="btn_preset_high"):
                _apply_preset("high_risk", defaults)
                st.session_state["has_predicted"] = False
                st.rerun()
        with p3:
            if ui.button("Reset ke Profil Umum (Default)", variant="outline", width="stretch", key="btn_preset_def"):
                _apply_preset("default", defaults)
                st.session_state["has_predicted"] = False
                st.rerun()

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        col_left, col_right = st.columns(2)

        with col_left:
            st.number_input(
                FEATURE_LABELS_ID["Curricular units 1st sem (enrolled)"],
                min_value=0, max_value=30, step=1,
                key="inp_Curricular units 1st sem (enrolled)",
            )
            st.number_input(
                FEATURE_LABELS_ID["Curricular units 1st sem (approved)"],
                min_value=0, max_value=30, step=1,
                key="inp_Curricular units 1st sem (approved)",
            )
            st.number_input(
                FEATURE_LABELS_ID["Curricular units 1st sem (grade)"],
                min_value=0.0, max_value=20.0, step=0.5, format="%.2f",
                help="Skala nilai Portugal 0 sampai 20 (bukan IPK 4,0).",
                key="inp_Curricular units 1st sem (grade)",
            )
            st.number_input(
                FEATURE_LABELS_ID["Curricular units 1st sem (evaluations)"],
                min_value=0, max_value=50, step=1,
                key="inp_Curricular units 1st sem (evaluations)",
            )
            course_codes = valid_categories.get("Course", list(COURSE_MAP.keys()))
            st.selectbox(
                FEATURE_LABELS_ID["Course"],
                options=course_codes,
                format_func=lambda c: _format_option(c, COURSE_MAP, "Prodi"),
                key="inp_Course",
            )

        with col_right:
            st.selectbox(
                FEATURE_LABELS_ID["Tuition fees up to date"],
                options=[1, 0],
                format_func=lambda v: BINARY_YES_NO_MAP[v],
                key="inp_Tuition fees up to date",
            )
            st.selectbox(
                FEATURE_LABELS_ID["Debtor"],
                options=[0, 1],
                format_func=lambda v: BINARY_YES_NO_MAP[v],
                key="inp_Debtor",
            )
            st.selectbox(
                FEATURE_LABELS_ID["Scholarship holder"],
                options=[0, 1],
                format_func=lambda v: BINARY_YES_NO_MAP[v],
                key="inp_Scholarship holder",
            )
            st.number_input(
                FEATURE_LABELS_ID["Age at enrollment"],
                min_value=16, max_value=80, step=1,
                key="inp_Age at enrollment",
            )
            st.number_input(
                FEATURE_LABELS_ID["Admission grade"],
                min_value=0.0, max_value=200.0, step=1.0, format="%.1f",
                key="inp_Admission grade",
            )

        with st.expander("Pengaturan lanjutan (20 fitur pelengkap otomatis terisi median/modus data latih)"):
            st.caption(
                "Seluruh fitur di bawah terisi otomatis dengan nilai median (angka) atau modus (kategori) "
                "dari data training."
            )
            adv_l, adv_r = st.columns(2)
            with adv_l:
                st.number_input(
                    FEATURE_LABELS_ID["Curricular units 1st sem (credited)"],
                    min_value=0, max_value=30, step=1, key="inp_Curricular units 1st sem (credited)",
                )
                st.number_input(
                    FEATURE_LABELS_ID["Curricular units 1st sem (without evaluations)"],
                    min_value=0, max_value=30, step=1, key="inp_Curricular units 1st sem (without evaluations)",
                )
                st.number_input(
                    FEATURE_LABELS_ID["Previous qualification (grade)"],
                    min_value=0.0, max_value=200.0, step=1.0, key="inp_Previous qualification (grade)",
                )
                st.number_input(
                    FEATURE_LABELS_ID["Application order"],
                    min_value=0, max_value=9, step=1, key="inp_Application order",
                )
                app_modes = valid_categories.get("Application mode", list(APPLICATION_MODE_MAP.keys()))
                st.selectbox(
                    FEATURE_LABELS_ID["Application mode"],
                    options=app_modes,
                    format_func=lambda c: _format_option(c, APPLICATION_MODE_MAP, "Jalur"),
                    key="inp_Application mode",
                )
                marital_codes = valid_categories.get("Marital status", list(MARITAL_STATUS_MAP.keys()))
                st.selectbox(
                    FEATURE_LABELS_ID["Marital status"],
                    options=marital_codes,
                    format_func=lambda c: _format_option(c, MARITAL_STATUS_MAP, "Status"),
                    key="inp_Marital status",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Daytime/evening attendance"],
                    options=[1, 0],
                    format_func=lambda v: ATTENDANCE_MAP[v],
                    key="inp_Daytime/evening attendance",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Gender"],
                    options=[0, 1],
                    format_func=lambda v: GENDER_MAP[v],
                    key="inp_Gender",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Displaced"],
                    options=[0, 1],
                    format_func=lambda v: BINARY_YES_NO_MAP[v],
                    key="inp_Displaced",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["International"],
                    options=[0, 1],
                    format_func=lambda v: BINARY_YES_NO_MAP[v],
                    key="inp_International",
                )
            with adv_r:
                st.selectbox(
                    FEATURE_LABELS_ID["Educational special needs"],
                    options=[0, 1],
                    format_func=lambda v: BINARY_YES_NO_MAP[v],
                    key="inp_Educational special needs",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Previous qualification"],
                    options=valid_categories.get("Previous qualification", [1]),
                    key="inp_Previous qualification",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Nacionality"],
                    options=valid_categories.get("Nacionality", [1]),
                    key="inp_Nacionality",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Mother's qualification"],
                    options=valid_categories.get("Mother's qualification", [1]),
                    key="inp_Mother's qualification",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Father's qualification"],
                    options=valid_categories.get("Father's qualification", [1]),
                    key="inp_Father's qualification",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Mother's occupation"],
                    options=valid_categories.get("Mother's occupation", [5]),
                    key="inp_Mother's occupation",
                )
                st.selectbox(
                    FEATURE_LABELS_ID["Father's occupation"],
                    options=valid_categories.get("Father's occupation", [7]),
                    key="inp_Father's occupation",
                )
                st.number_input(
                    FEATURE_LABELS_ID["Unemployment rate"],
                    min_value=0.0, max_value=40.0, step=0.1, key="inp_Unemployment rate",
                )
                st.number_input(
                    FEATURE_LABELS_ID["Inflation rate"],
                    min_value=-10.0, max_value=30.0, step=0.1, key="inp_Inflation rate",
                )
                st.number_input(
                    FEATURE_LABELS_ID["GDP"],
                    min_value=-20.0, max_value=20.0, step=0.1, key="inp_GDP",
                )

        st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
        if ui.button("Hitung Simulasi Risiko", variant="default", width="stretch", key="btn_run_cek_risiko"):
            st.session_state["has_predicted"] = True

    if not st.session_state.get("has_predicted", False):
        ui.alert(
            title="Siap disimulasikan",
            description="Periksa atau ubah data di atas, lalu tekan Hitung Simulasi Risiko untuk melihat status Aman/Waspada/Berisiko dan 5 faktor paling berpengaruh.",
            key="cek_waiting_alert",
        )
        return

    with st.spinner("Memproses simulasi risiko..."):
        raw_inputs = {col: st.session_state.get(f"inp_{col}", defaults[col]) for col in feature_cols}
        input_df, input_warnings = validate_and_prepare_input(
            raw_inputs, defaults=defaults, feature_cols=feature_cols, valid_categories=valid_categories
        )
        if input_warnings:
            for w in input_warnings:
                st.warning(w)

        pipeline = bundle["pipeline"]
        cls_order = list(pipeline.classes_)
        probs_raw = pipeline.predict_proba(input_df[feature_cols])[0]
        probs_map = {cls_name: float(prob) for cls_name, prob in zip(cls_order, probs_raw)}

        p_dropout = probs_map["Dropout"]
        p_enrolled = probs_map["Enrolled"]
        p_graduate = probs_map["Graduate"]
        risk = classify_dropout_risk(p_dropout, thresholds=thresholds)
        status_color = "#16A34A" if risk["status"] == "Aman" else ("#F59E0B" if risk["status"] == "Waspada" else "#DC2626")

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<p class="eg-card-title">Hasil Simulasi Risiko</p>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="eg-status-inline">
                <span class="eg-status-dot" style="background-color: {status_color};"></span>
                <span style="font-size: 1.2rem; font-weight: 700; color: {status_color};">Status: {risk['status']}</span>
            </div>
            <p style="margin: 0 0 0.3rem 0; font-size: 0.92rem; color: #09090b;">{risk['summary']}</p>
            <p style="margin: 0 0 1rem 0; font-size: 0.85rem; color: #71717a;">Saran simulasi: {risk['action']}</p>
            """,
            unsafe_allow_html=True,
        )

        m1, m2, m3 = st.columns(3)
        with m1:
            ui.metric_card(
                label="Putus Kuliah (Dropout)",
                value=f"{p_dropout * 100:.1f}%",
                delta="Sorotan Utama",
                variant="dashboard",
                key="cek_m_drop",
            )
        with m2:
            ui.metric_card(
                label="Masih Kuliah (Enrolled)",
                value=f"{p_enrolled * 100:.1f}%",
                variant="dashboard",
                key="cek_m_enr",
            )
        with m3:
            ui.metric_card(
                label="Lulus (Graduate)",
                value=f"{p_graduate * 100:.1f}%",
                variant="dashboard",
                key="cek_m_grad",
            )

        st.markdown('<p class="eg-chart-heading">Distribusi Peluang 3 Kelas (Sorotan pada Putus Kuliah)</p>', unsafe_allow_html=True)
        chart_df = pd.DataFrame(
            {
                "Status": ["Putus Kuliah", "Masih Kuliah", "Lulus"],
                "Peluang (%)": [p_dropout * 100, p_enrolled * 100, p_graduate * 100],
                "Warna": ["#09090b", "#e4e4e7", "#e4e4e7"],
            }
        )
        fig = go.Figure(
            data=[
                go.Bar(
                    x=chart_df["Status"],
                    y=chart_df["Peluang (%)"],
                    marker_color=chart_df["Warna"],
                    text=[f"{v:.1f}%" for v in chart_df["Peluang (%)"]],
                    textposition="outside",
                    hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
                )
            ]
        )
        fig.update_layout(
            yaxis=dict(range=[0, 114], title="Peluang (%)", gridcolor="#f4f4f5"),
            xaxis=dict(title=""),
            plot_bgcolor="#ffffff",
            paper_bgcolor="#ffffff",
            margin=dict(l=8, r=8, t=12, b=28),
            height=255,
            font=dict(family="Inter, sans-serif", color="#09090b"),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

        st.caption(
            f"Aturan simulasi ambang: Aman (< {thresholds['safe_max']*100:.0f}%), "
            f"Waspada ({thresholds['safe_max']*100:.0f}%–{thresholds['warn_max']*100:.0f}%), "
            f"Berisiko (>= {thresholds['warn_max']*100:.0f}%). Ini aturan simulasi pada data latih, bukan aturan resmi kampus."
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<p class="eg-card-title">5 Faktor Paling Berpengaruh untuk Input Ini</p>', unsafe_allow_html=True)
        dropout_idx = cls_order.index("Dropout")
        factors = explain_local_factors(
            pipeline=pipeline,
            input_df=input_df,
            defaults=defaults,
            feature_cols=feature_cols,
            dropout_class_idx=dropout_idx,
            top_n=5,
        )
        if not factors:
            st.write("Input Anda sama dengan nilai umum data latih sehingga tidak ada penyimpangan fitur.")
        else:
            rows = []
            for idx_f, f_item in enumerate(factors, start=1):
                delta_pct = f_item["delta_dropout"] * 100
                sign = "+" if delta_pct > 0 else ""
                rows.append(
                    {
                        "No": str(idx_f),
                        "Faktor": f_item["label_id"],
                        "Nilai Input": str(f_item["input_value"]),
                        "Acuan Umum": str(f_item["baseline_value"]),
                        "Arah Pengaruh": f"{'Mendorong risiko naik' if delta_pct > 0 else 'Menahan risiko turun'} ({sign}{delta_pct:.1f} poin %)",
                    }
                )
            ui.table(data=rows, key="cek_factors_table")
            st.caption("Faktor di atas menunjukkan asosiasi statistik model, bukan hubungan sebab-akibat.")


def page_perbandingan_model(metrics: dict[str, Any]) -> None:
    _render_shadcn_header(
        "Perbandingan Model & Eksplorasi Data",
        "Evaluasi 3 algoritma dalam Pipeline, CV 5-fold, uji kebocoran Semester 2, error analysis, serta audit data UCI.",
        [("3 Model", "default"), ("5-Fold CV", "secondary"), ("885 Data Uji", "outline")],
    )

    early_none = metrics["experiments"]["early_no_sem2_unweighted"]
    early_bal = metrics["experiments"]["early_no_sem2_balanced"]
    full_bal = metrics["experiments"]["full_with_sem2_balanced"]
    eda = metrics["eda"]

    selected_tab = ui.tabs(
        options=["3 Model & Imbalance", "Uji Kebocoran Sem 2", "Evaluasi & Faktor", "Eksplorasi Data (EDA)"],
        value="3 Model & Imbalance",
        key="model_cmp_tabs",
    )
    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    if selected_tab == "3 Model & Imbalance":
        with st.container(border=True):
            st.markdown('<p class="eg-card-title">Perbandingan 3 Model Peringatan Dini & Efek class_weight</p>', unsafe_allow_html=True)
            rows = []
            for rec in early_none + early_bal:
                tm = rec["test_metrics"]
                rows.append(
                    {
                        "Model": rec["model_name"],
                        "class_weight": rec["class_weight"],
                        "CV Macro-F1": f"{rec['cv_macro_f1_mean']:.4f} ± {rec['cv_macro_f1_std']:.4f}",
                        "Test Accuracy": round(tm["accuracy"], 4),
                        "Test Macro-F1": round(tm["macro_f1"], 4),
                        "Test Weighted-F1": round(tm["weighted_f1"], 4),
                        "Recall Dropout": round(tm["dropout_recall"], 4),
                        "Recall Enrolled": round(tm["enrolled_recall"], 4),
                        "ROC-AUC OvR": round(tm["roc_auc_ovr_macro"], 4),
                        "Waktu (dtk)": rec["tuning_seconds"],
                    }
                )
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            st.write(
                "Mengaktifkan class_weight='balanced' menaikkan tebakan kelas minoritas Enrolled (dari 33,96% ke 59,12% pada "
                "Logistic Regression), tetapi menurunkan Recall Dropout dari 73,59% menjadi 66,55%. Karena melewatkan mahasiswa "
                "Dropout paling berbahaya, Logistic Regression (class_weight=none, C=10.0, solver=lbfgs) dipilih: Accuracy tertinggi "
                "(74,35%), Recall Dropout tertinggi (73,59%), Dropout ROC-AUC 0,9004, dan stabil di 5-fold CV."
            )

            st.markdown('<p class="eg-chart-heading">Ruang Pencarian Hyperparameter & Parameter Terbaik</p>', unsafe_allow_html=True)
            tune_rows = [
                {
                    "Model": rec["model_name"],
                    "class_weight": rec["class_weight"],
                    "Ruang Pencarian": json.dumps(rec["search_space"]),
                    "Parameter Terbaik": json.dumps(rec["best_params"]),
                }
                for rec in early_none + early_bal
            ]
            st.dataframe(pd.DataFrame(tune_rows), use_container_width=True, hide_index=True)

    elif selected_tab == "Uji Kebocoran Sem 2":
        with st.container(border=True):
            st.markdown('<p class="eg-card-title">Dampak Kebocoran Data: Tanpa vs Dengan Fitur Semester 2</p>', unsafe_allow_html=True)
            leak_rows = []
            for e_rec, f_rec in zip(early_bal, full_bal):
                leak_rows.append(
                    {
                        "Model": e_rec["model_name"],
                        "Macro-F1 Tanpa Sem 2": round(e_rec["test_metrics"]["macro_f1"], 4),
                        "Macro-F1 Dengan Sem 2": round(f_rec["test_metrics"]["macro_f1"], 4),
                        "Accuracy Tanpa Sem 2": round(e_rec["test_metrics"]["accuracy"], 4),
                        "Accuracy Dengan Sem 2": round(f_rec["test_metrics"]["accuracy"], 4),
                        "ROC-AUC Tanpa Sem 2": round(e_rec["test_metrics"]["roc_auc_ovr_macro"], 4),
                        "ROC-AUC Dengan Sem 2": round(f_rec["test_metrics"]["roc_auc_ovr_macro"], 4),
                    }
                )
            st.dataframe(pd.DataFrame(leak_rows), use_container_width=True, hide_index=True)

            st.markdown('<p class="eg-chart-heading">Perbandingan Macro-F1 Tanpa vs Dengan Semester 2</p>', unsafe_allow_html=True)
            leak_chart_df = pd.DataFrame(
                [{"Model": r["Model"], "Skenario": "Tanpa Sem 2 (Peringatan Dini)", "Macro-F1": r["Macro-F1 Tanpa Sem 2"]} for r in leak_rows]
                + [{"Model": r["Model"], "Skenario": "Dengan Sem 2 (Bocor Masa Depan)", "Macro-F1": r["Macro-F1 Dengan Sem 2"]} for r in leak_rows]
            )
            fig_leak = px.bar(
                leak_chart_df,
                x="Model",
                y="Macro-F1",
                color="Skenario",
                barmode="group",
                color_discrete_map={
                    "Tanpa Sem 2 (Peringatan Dini)": "#18181b",
                    "Dengan Sem 2 (Bocor Masa Depan)": "#d4d4d8",
                },
            )
            fig_leak.update_layout(
                plot_bgcolor="#ffffff",
                paper_bgcolor="#ffffff",
                yaxis=dict(range=[0, 0.85], gridcolor="#f4f4f5"),
                xaxis=dict(title=""),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=""),
                margin=dict(l=8, r=8, t=35, b=24),
                height=320,
                font=dict(family="Inter, sans-serif", color="#09090b"),
            )
            st.plotly_chart(fig_leak, use_container_width=True, config={"displayModeBar": False, "responsive": True})

    elif selected_tab == "Evaluasi & Faktor":
        with st.container(border=True):
            c_left, c_right = st.columns(2)
            best_rec = [r for r in early_none if r["model_name"] == metrics["metadata"]["selected_model"]][0]
            cm = best_rec["test_metrics"]["confusion_matrix"]
            with c_left:
                st.markdown('<p class="eg-chart-heading">Confusion Matrix Data Uji (885 Mahasiswa)</p>', unsafe_allow_html=True)
                fig_cm = px.imshow(
                    cm,
                    text_auto=True,
                    x=["Dropout", "Enrolled", "Graduate"],
                    y=["Asli Dropout", "Asli Enrolled", "Asli Graduate"],
                    color_continuous_scale=[[0, "#f4f4f5"], [1, "#18181b"]],
                )
                fig_cm.update_layout(
                    coloraxis_showscale=False,
                    xaxis=dict(title="Prediksi Model"),
                    yaxis=dict(title=""),
                    margin=dict(l=8, r=8, t=12, b=24),
                    height=330,
                    font=dict(family="Inter, sans-serif", color="#09090b"),
                )
                st.plotly_chart(fig_cm, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            with c_right:
                st.markdown('<p class="eg-chart-heading">Top 10 Permutation Importance</p>', unsafe_allow_html=True)
                perm_top = pd.DataFrame(metrics["permutation_importance"]).head(10).iloc[::-1].copy()
                perm_top["short_label"] = perm_top["label_id"].apply(lambda s: _wrap_label(s, width=26))
                fig_perm = px.bar(
                    perm_top,
                    x="importance_mean",
                    y="short_label",
                    orientation="h",
                    labels={"importance_mean": "Delta Macro-F1", "short_label": ""},
                    color_discrete_sequence=["#18181b"],
                )
                fig_perm.update_layout(
                    plot_bgcolor="#ffffff",
                    paper_bgcolor="#ffffff",
                    xaxis=dict(gridcolor="#f4f4f5"),
                    yaxis=dict(automargin=True),
                    margin=dict(l=8, r=14, t=12, b=24),
                    height=430,
                    font=dict(family="Inter, sans-serif", color="#09090b", size=11),
                )
                st.plotly_chart(fig_perm, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            ea = metrics["error_analysis"]
            fn = ea["false_negative_dropout_as_graduate"]
            st.markdown('<p class="eg-chart-heading">Ringkasan Error Analysis</p>', unsafe_allow_html=True)
            st.write(
                f"Tingkat kesalahan total di data uji adalah {ea['overall_error_rate']*100:.2f}%. "
                "Kelas paling sulit ditebak adalah Enrolled (recall 33,96%: 67 dari 159 ditebak Graduate dan 38 ditebak Dropout). "
                f"Terdapat {fn['count']} kasus Dropout yang ditebak Graduate dengan median nilai Sem 1 {fn['median_sem1_grade']:.2f} "
                f"dan {fn['pct_tuition_up_to_date']:.1f}% lancar membayar kuliah, menunjukkan faktor eksternal sesudah semester 1."
            )

    else:
        df = load_raw_eda_df()
        e1, e2, e3 = st.columns(3)
        with e1:
            ui.metric_card(
                label="Total Baris Data UCI",
                value=f"{eda['n_rows']:,}",
                description="Dataset terverifikasi",
                variant="dashboard",
                key="eda_m_rows",
            )
        with e2:
            ui.metric_card(
                label="Missing & Duplikat",
                value=f"{eda['missing_values']} / {eda['duplicate_rows']}",
                description="Kualitas data bersih",
                variant="dashboard",
                key="eda_m_clean",
            )
        with e3:
            ui.metric_card(
                label="Fitur Peringatan Dini",
                value=f"{eda['n_features_early']} / {eda['n_features_total']}",
                description="6 fitur Sem 2 disisihkan",
                variant="dashboard",
                key="eda_m_feat",
            )

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown('<p class="eg-chart-heading">Distribusi Kelas Target</p>', unsafe_allow_html=True)
                tc = eda["target_counts"]
                dist_df = pd.DataFrame(
                    {
                        "Kelas": ["Putus Kuliah", "Masih Kuliah", "Lulus"],
                        "Jumlah": [tc["Dropout"], tc["Enrolled"], tc["Graduate"]],
                        "Warna": ["#18181b", "#e4e4e7", "#d4d4d8"],
                    }
                )
                fig_dist = go.Figure(
                    data=[
                        go.Bar(
                            x=dist_df["Kelas"],
                            y=dist_df["Jumlah"],
                            marker_color=dist_df["Warna"],
                            text=[f"{v:,} ({v/eda['n_rows']*100:.1f}%)" for v in dist_df["Jumlah"]],
                            textposition="outside",
                        )
                    ]
                )
                fig_dist.update_layout(
                    yaxis=dict(range=[0, 2650], title="Jumlah Mahasiswa", gridcolor="#f4f4f5"),
                    plot_bgcolor="#ffffff",
                    paper_bgcolor="#ffffff",
                    margin=dict(l=8, r=8, t=12, b=24),
                    height=310,
                    font=dict(family="Inter, sans-serif", color="#09090b"),
                )
                st.plotly_chart(fig_dist, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            with c2:
                st.markdown('<p class="eg-chart-heading">Sebaran Nilai Semester 1 (Skala 0–20)</p>', unsafe_allow_html=True)
                fig_grade = px.box(
                    df,
                    x="Target",
                    y="Curricular units 1st sem (grade)",
                    category_orders={"Target": ["Dropout", "Enrolled", "Graduate"]},
                    labels={"Target": "Status Akhir", "Curricular units 1st sem (grade)": "Nilai Sem 1 (0–20)"},
                    color="Target",
                    color_discrete_map={"Dropout": "#18181b", "Enrolled": "#a1a1aa", "Graduate": "#d4d4d8"},
                )
                fig_grade.update_layout(
                    showlegend=False,
                    plot_bgcolor="#ffffff",
                    paper_bgcolor="#ffffff",
                    yaxis=dict(gridcolor="#f4f4f5"),
                    margin=dict(l=8, r=8, t=12, b=24),
                    height=310,
                    font=dict(family="Inter, sans-serif", color="#09090b"),
                )
                st.plotly_chart(fig_grade, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            qual_df = pd.DataFrame(eda["feature_quality_table"]).rename(
                columns={
                    "feature": "Fitur (Asli)",
                    "label_id": "Arti Fitur",
                    "dtype": "Tipe",
                    "min": "Min",
                    "median": "Median",
                    "max": "Maks",
                    "iqr_outliers": "Outlier IQR",
                }
            )
            st.dataframe(qual_df, use_container_width=True, hide_index=True)


def page_tentang_dan_batasan() -> None:
    _render_shadcn_header(
        "Tentang dan Batasan",
        "Transparansi asal data, etika penggunaan, keterbatasan model, dan prinsip non-kausalitas.",
        [("CC BY 4.0", "secondary"), ("Simulasi Akademik", "outline")],
    )

    with st.container(border=True):
        st.markdown('<p class="eg-card-title">Asal Data Terverifikasi</p>', unsafe_allow_html=True)
        st.write(
            "Dataset berasal dari UCI Machine Learning Repository (ID 697: Predict Students' Dropout and "
            "Academic Success, DOI: 10.24432/C5MC89) di bawah lisensi Creative Commons Attribution 4.0 "
            "International (CC BY 4.0). Data dikumpulkan oleh Valentim Realinho, Mónica Vieira Martins, "
            "Jorge Machado, dan Luís Baptista dari Instituto Politécnico de Portalegre, Portugal (4.424 baris, 36 fitur)."
        )
        ui.alert(
            title="Bukan Data Kampus Lokal",
            description="Data ini BUKAN berasal dari kampus Indonesia ataupun universitas mana pun tempat Anda berkuliah, sehingga skala nilai (0–20 Portugal) dan pola sosial-ekonominya tidak mewakili kondisi kampus lain.",
            key="about_origin_alert",
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<p class="eg-card-title">Etika Penggunaan & Batasan Model</p>', unsafe_allow_html=True)
        st.markdown(
            """
1. **Hanya alat bantu belajar dan simulasi akademik:** SIPMA tidak boleh digunakan untuk menilai, memberi sanksi, atau menentukan nasib mahasiswa sungguhan.
2. **Prediksi dapat keliru dan mengandung bias:** Pada data uji terverifikasi, model masih keliru sekitar 25,6% kasus (terutama kelas Enrolled) serta tidak menangkap kejadian mendadak di luar data semester 1.
3. **Bukan hubungan sebab-akibat:** Faktor yang muncul menunjukkan pola statistik historis, bukan kepastian bahwa satu variabel menyebabkan kelulusan atau putus kuliah.
4. **Ambang risiko adalah aturan simulasi:** Pembagian status Aman, Waspada, dan Berisiko merupakan aturan simulasi pembelajaran yang perlu dikalibrasi ulang oleh pakar pendidikan untuk penggunaan nyata.
5. **Privasi terjaga:** Login menggunakan akun demo simulasi; tidak ada pengiriman data ke cloud pihak ketiga dan tidak ada penyimpanan data pribadi mahasiswa.
            """
        )


def _inject_no_translate() -> None:
    """Mencegah Google Translate otomatis & mengatur metadata PWA SIPMA (nama & ikon aplikasi)."""
    b64_logo = _get_logo_b64()
    icon_uri = f"data:image/png;base64,{b64_logo}" if b64_logo else ""
    manifest_obj = {
        "name": "SIPMA",
        "short_name": "SIPMA",
        "description": "Sistem Informasi Prediksi Mahasiswa dan Akademik",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#ffffff",
        "icons": (
            [
                {"src": icon_uri, "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
            ]
            if icon_uri
            else []
        ),
    }
    manifest_json = json.dumps(manifest_obj)
    components.html(
        f"""
        <script>
        try {{
            const doc = window.parent.document;
            doc.documentElement.setAttribute('lang', 'id');
            doc.documentElement.setAttribute('translate', 'no');
            doc.documentElement.classList.add('notranslate');

            const upsertMeta = (attrName, attrVal, content) => {{
                let el = doc.querySelector(`meta[${{attrName}}="${{attrVal}}"]`);
                if (!el) {{
                    el = doc.createElement('meta');
                    el.setAttribute(attrName, attrVal);
                    doc.head.appendChild(el);
                }}
                el.setAttribute('content', content);
            }};

            upsertMeta('name', 'google', 'notranslate');
            upsertMeta('name', 'application-name', 'SIPMA');
            upsertMeta('name', 'apple-mobile-web-app-title', 'SIPMA');
            upsertMeta('name', 'apple-mobile-web-app-capable', 'yes');
            upsertMeta('name', 'theme-color', '#ffffff');

            const iconUri = {json.dumps(icon_uri)};
            if (iconUri) {{
                let appleIcon = doc.querySelector('link[rel="apple-touch-icon"]');
                if (!appleIcon) {{
                    appleIcon = doc.createElement('link');
                    appleIcon.rel = 'apple-touch-icon';
                    doc.head.appendChild(appleIcon);
                }}
                appleIcon.href = iconUri;
            }}

            const manifestData = {manifest_json};
            manifestData.start_url = window.parent.location.origin + '/';
            const blob = new Blob([JSON.stringify(manifestData)], {{ type: 'application/manifest+json' }});
            const manifestUrl = URL.createObjectURL(blob);
            let manifestLink = doc.querySelector('link[rel="manifest"]');
            if (!manifestLink) {{
                manifestLink = doc.createElement('link');
                manifestLink.rel = 'manifest';
                doc.head.appendChild(manifestLink);
            }}
            manifestLink.href = manifestUrl;
        }} catch (e) {{}}
        </script>
        """,
        height=0,
    )


def main() -> None:
    _inject_no_translate()
    if not st.session_state.get("auth_user"):
        render_login_page()
        return

    pages = [
        "Mulai Di Sini",
        "Cek Risiko",
        "Perbandingan Model",
        "Tentang dan Batasan",
    ]

    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Mulai Di Sini"

    page_icons = {
        "Mulai Di Sini": ":material/space_dashboard:",
        "Cek Risiko": ":material/verified_user:",
        "Perbandingan Model": ":material/bar_chart_4_bars:",
        "Tentang dan Batasan": ":material/info:",
    }

    with st.sidebar:
        st.markdown(
            f"""
            <div class="eg-sidebar-brand-row">
                {_get_logo_html(32)}
                <div>
                    <p class="eg-sidebar-brand">SIPMA</p>
                    <p class="eg-sidebar-sub">Prediksi Mahasiswa & Akademik</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div style="border-top:1px solid #e4e4e7;margin-top:0.65rem;padding:0.85rem 0 0.75rem 0.15rem;">'
            '<span class="eg-sidebar-section" style="padding:0;margin:0 !important;display:block;">Menu Utama</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        for p_name in pages[:2]:
            is_active = st.session_state["nav_page"] == p_name
            if st.button(
                p_name,
                key=f"nav_btn_{p_name}",
                icon=page_icons[p_name],
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["nav_page"] = p_name
                st.rerun()

        st.markdown('<div class="eg-sidebar-section">Analisis & Info</div>', unsafe_allow_html=True)
        for p_name in pages[2:]:
            is_active = st.session_state["nav_page"] == p_name
            if st.button(
                p_name,
                key=f"nav_btn_{p_name}",
                icon=page_icons[p_name],
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["nav_page"] = p_name
                st.rerun()

        selected_page = st.session_state["nav_page"]
        active_user = st.session_state["auth_user"]
        user_initial = active_user[0].upper() if active_user else "U"
        st.markdown('<hr style="border:none;border-top:1px solid #e4e4e7;margin:0.85rem 0 0.7rem 0;">', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="eg-sidebar-user">
                <span class="eg-user-avatar">{user_initial}</span>
                <div>
                    <p class="eg-sidebar-user-label">Akun Aktif</p>
                    <p class="eg-sidebar-user-name">{active_user}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Keluar (Logout)", key="btn_logout", icon=":material/logout:", type="secondary", use_container_width=True):
            for k in (
                "auth_user",
                "quick_submitted",
                "quick_inputs",
                "quick_top_label",
                "quick_top_pct",
                "quick_p_drop",
                "has_predicted",
            ):
                st.session_state.pop(k, None)
            st.session_state["nav_page"] = "Mulai Di Sini"
            st.rerun()
        st.caption(
            "Alat simulasi tugas kuliah Machine Learning. Bukan sistem resmi kampus."
        )

    bundle = load_model_bundle()
    metrics = load_metrics_summary()

    if selected_page == "Mulai Di Sini":
        page_mulai_di_sini(bundle)
    elif selected_page == "Cek Risiko":
        page_cek_risiko(bundle)
    elif selected_page == "Perbandingan Model":
        page_perbandingan_model(metrics)
    else:
        page_tentang_dan_batasan()


if __name__ == "__main__":
    main()
