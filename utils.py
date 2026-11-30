"""Utilitas bersama untuk pipeline pelatihan dan aplikasi EduGuard."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "raw_uci" / "data.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
MODEL_PATH = BASE_DIR / "model.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics_summary.json"

TARGET_COL = "Target"
CLASSES = ["Dropout", "Enrolled", "Graduate"]

CLASS_LABELS_ID = {
    "Dropout": "Putus kuliah (Dropout)",
    "Enrolled": "Masih kuliah (Enrolled)",
    "Graduate": "Lulus tepat waktu (Graduate)",
}

SEM2_FEATURES = [
    "Curricular units 2nd sem (credited)",
    "Curricular units 2nd sem (enrolled)",
    "Curricular units 2nd sem (evaluations)",
    "Curricular units 2nd sem (approved)",
    "Curricular units 2nd sem (grade)",
    "Curricular units 2nd sem (without evaluations)",
]

CATEGORICAL_FEATURES = [
    "Marital status",
    "Application mode",
    "Course",
    "Previous qualification",
    "Nacionality",
    "Mother's qualification",
    "Father's qualification",
    "Mother's occupation",
    "Father's occupation",
]

BINARY_FEATURES = [
    "Daytime/evening attendance",
    "Displaced",
    "Educational special needs",
    "Debtor",
    "Tuition fees up to date",
    "Gender",
    "Scholarship holder",
    "International",
]

NUMERIC_FEATURES = [
    "Application order",
    "Previous qualification (grade)",
    "Admission grade",
    "Age at enrollment",
    "Curricular units 1st sem (credited)",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (evaluations)",
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
    "Curricular units 1st sem (without evaluations)",
    "Curricular units 2nd sem (credited)",
    "Curricular units 2nd sem (enrolled)",
    "Curricular units 2nd sem (evaluations)",
    "Curricular units 2nd sem (approved)",
    "Curricular units 2nd sem (grade)",
    "Curricular units 2nd sem (without evaluations)",
    "Unemployment rate",
    "Inflation rate",
    "GDP",
]

ALL_FEATURES = CATEGORICAL_FEATURES + BINARY_FEATURES + NUMERIC_FEATURES
EARLY_FEATURES = [f for f in ALL_FEATURES if f not in SEM2_FEATURES]

# 10 fitur utama untuk formulir Streamlit (skala asli dataset UCI, tanpa fitur semester 2)
MAIN_FORM_FEATURES = [
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (evaluations)",
    "Tuition fees up to date",
    "Debtor",
    "Scholarship holder",
    "Age at enrollment",
    "Admission grade",
    "Course",
]

FEATURE_LABELS_ID = {
    "Marital status": "Status pernikahan",
    "Application mode": "Jalur pendaftaran",
    "Application order": "Urutan pilihan prodi (0 = utama)",
    "Course": "Program studi",
    "Daytime/evening attendance": "Waktu kuliah (1 = pagi/siang, 0 = malam)",
    "Previous qualification": "Pendidikan terakhir sebelum masuk",
    "Previous qualification (grade)": "Nilai pendidikan sebelumnya (skala 0–200)",
    "Nacionality": "Kewarganegaraan (kode UCI)",
    "Mother's qualification": "Pendidikan ibu (kode UCI)",
    "Father's qualification": "Pendidikan ayah (kode UCI)",
    "Mother's occupation": "Pekerjaan ibu (kode UCI)",
    "Father's occupation": "Pekerjaan ayah (kode UCI)",
    "Admission grade": "Nilai ujian masuk (skala 0–200)",
    "Displaced": "Mahasiswa perantau / luar daerah",
    "Educational special needs": "Kebutuhan pendidikan khusus",
    "Debtor": "Memiliki tunggakan biaya kuliah",
    "Tuition fees up to date": "Pembayaran UKT / biaya kuliah lancar",
    "Gender": "Jenis kelamin (1 = laki-laki, 0 = perempuan)",
    "Scholarship holder": "Penerima beasiswa",
    "Age at enrollment": "Usia saat mendaftar (tahun)",
    "International": "Mahasiswa internasional",
    "Curricular units 1st sem (credited)": "Mata kuliah diakui (konversi) Sem 1",
    "Curricular units 1st sem (enrolled)": "Jumlah mata kuliah diambil Sem 1",
    "Curricular units 1st sem (evaluations)": "Jumlah ujian/evaluasi diikuti Sem 1",
    "Curricular units 1st sem (approved)": "Jumlah mata kuliah lulus Sem 1",
    "Curricular units 1st sem (grade)": "Rata-rata nilai Sem 1 (skala 0–20)",
    "Curricular units 1st sem (without evaluations)": "Mata kuliah tanpa ujian/nilai Sem 1",
    "Curricular units 2nd sem (credited)": "Mata kuliah diakui (konversi) Sem 2",
    "Curricular units 2nd sem (enrolled)": "Jumlah mata kuliah diambil Sem 2",
    "Curricular units 2nd sem (evaluations)": "Jumlah ujian/evaluasi diikuti Sem 2",
    "Curricular units 2nd sem (approved)": "Jumlah mata kuliah lulus Sem 2",
    "Curricular units 2nd sem (grade)": "Rata-rata nilai Sem 2 (skala 0–20)",
    "Curricular units 2nd sem (without evaluations)": "Mata kuliah tanpa ujian/nilai Sem 2",
    "Unemployment rate": "Tingkat pengangguran daerah (%)",
    "Inflation rate": "Tingkat inflasi (%)",
    "GDP": "Pertumbuhan PDB regional",
}

COURSE_MAP = {
    33: "33 - Teknologi Produksi Biofuel",
    171: "171 - Desain Animasi & Multimedia",
    8014: "8014 - Layanan Sosial (Kelas Malam)",
    9003: "9003 - Agronomi",
    9070: "9070 - Desain Komunikasi",
    9085: "9085 - Keperawatan Hewan",
    9119: "9119 - Teknik Informatika",
    9130: "9130 - Ilmu Peternakan Kuda",
    9147: "9147 - Manajemen",
    9238: "9238 - Layanan Sosial",
    9254: "9254 - Pariwisata",
    9500: "9500 - Keperawatan",
    9556: "9556 - Kesehatan Gigi & Mulut",
    9670: "9670 - Manajemen Periklanan & Pemasaran",
    9773: "9773 - Jurnalisme & Komunikasi",
    9853: "9853 - Pendidikan Dasar",
    9991: "9991 - Manajemen (Kelas Malam)",
}

MARITAL_STATUS_MAP = {
    1: "1 - Belum menikah",
    2: "2 - Menikah",
    3: "3 - Duda / Janda",
    4: "4 - Cerai",
    5: "5 - Hidup bersama (kohabitasi)",
    6: "6 - Pisah secara hukum",
}

APPLICATION_MODE_MAP = {
    1: "1 - Jalur reguler tahap 1",
    2: "2 - Peraturan khusus No. 612/93",
    5: "5 - Jalur khusus (Azores)",
    7: "7 - Lulusan perguruan tinggi lain",
    10: "10 - Peraturan khusus No. 854-B/99",
    15: "15 - Mahasiswa internasional (S1)",
    16: "16 - Jalur khusus (Madeira)",
    17: "17 - Jalur reguler tahap 2",
    18: "18 - Jalur reguler tahap 3",
    26: "26 - Alih rencana studi (533-A/99 b2)",
    27: "27 - Pindahan kampus lain (533-A/99 b3)",
    39: "39 - Jalur usia di atas 23 tahun",
    42: "42 - Transfer program",
    43: "43 - Pindah jurusan internal",
    44: "44 - Lulusan diploma teknologi",
    51: "51 - Pindah kampus dan jurusan",
    53: "53 - Lulusan diploma singkat",
    57: "57 - Pindah kampus/jurusan (Internasional)",
}

BINARY_YES_NO_MAP = {0: "Tidak (0)", 1: "Ya (1)"}
GENDER_MAP = {0: "Perempuan (0)", 1: "Laki-laki (1)"}
ATTENDANCE_MAP = {1: "Pagi / Siang (1)", 0: "Malam (0)"}

# Batas validasi keras sesuai domain UCI
FEATURE_BOUNDS: dict[str, tuple[float, float, bool]] = {
    "Application order": (0, 9, True),
    "Previous qualification (grade)": (0.0, 200.0, False),
    "Admission grade": (0.0, 200.0, False),
    "Age at enrollment": (16, 80, True),
    "Curricular units 1st sem (credited)": (0, 30, True),
    "Curricular units 1st sem (enrolled)": (0, 30, True),
    "Curricular units 1st sem (evaluations)": (0, 50, True),
    "Curricular units 1st sem (approved)": (0, 30, True),
    "Curricular units 1st sem (grade)": (0.0, 20.0, False),
    "Curricular units 1st sem (without evaluations)": (0, 30, True),
    "Curricular units 2nd sem (credited)": (0, 30, True),
    "Curricular units 2nd sem (enrolled)": (0, 30, True),
    "Curricular units 2nd sem (evaluations)": (0, 50, True),
    "Curricular units 2nd sem (approved)": (0, 30, True),
    "Curricular units 2nd sem (grade)": (0.0, 20.0, False),
    "Curricular units 2nd sem (without evaluations)": (0, 30, True),
    "Unemployment rate": (0.0, 40.0, False),
    "Inflation rate": (-10.0, 30.0, False),
    "GDP": (-20.0, 20.0, False),
}

DEFAULT_RISK_THRESHOLDS = {
    "safe_max": 0.25,
    "warn_max": 0.50,
}


def load_dataset(csv_path: Path | str = DATA_PATH) -> pd.DataFrame:
    """Memuat dataset UCI mentah dengan pembersihan spasi/tab nama kolom."""
    df = pd.read_csv(csv_path, sep=";")
    df.columns = [col.strip() for col in df.columns]
    return df


def build_preprocessor(feature_cols: list[str]) -> ColumnTransformer:
    """Membangun ColumnTransformer identik untuk training dan inferensi."""
    cat_cols = [c for c in CATEGORICAL_FEATURES if c in feature_cols]
    bin_cols = [c for c in BINARY_FEATURES if c in feature_cols]
    num_cols = [c for c in NUMERIC_FEATURES if c in feature_cols]

    cat_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "ohe",
                OneHotEncoder(
                    handle_unknown="ignore",
                    min_frequency=15,
                    sparse_output=False,
                ),
            ),
        ]
    )
    bin_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
        ]
    )
    num_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("cat", cat_pipe, cat_cols),
            ("bin", bin_pipe, bin_cols),
            ("num", num_pipe, num_cols),
        ],
        remainder="drop",
    )


def compute_training_defaults(X_train: pd.DataFrame) -> dict[str, Any]:
    """Menghitung nilai default (modus untuk kategorikal/biner, median untuk numerik)."""
    defaults: dict[str, Any] = {}
    for col in X_train.columns:
        if col in CATEGORICAL_FEATURES or col in BINARY_FEATURES:
            defaults[col] = int(X_train[col].mode().iloc[0])
        else:
            val = float(X_train[col].median())
            if col in FEATURE_BOUNDS and FEATURE_BOUNDS[col][2]:
                defaults[col] = int(round(val))
            else:
                defaults[col] = round(val, 2)
    return defaults


def validate_and_prepare_input(
    raw_inputs: dict[str, Any],
    defaults: dict[str, Any],
    feature_cols: list[str],
    valid_categories: dict[str, list[int]] | None = None,
) -> tuple[pd.DataFrame, list[str]]:
    """Memvalidasi input pengguna agar aman dari nilai kosong, NaN, atau di luar rentang."""
    warnings: list[str] = []
    cleaned: dict[str, Any] = {}

    for col in feature_cols:
        val = raw_inputs.get(col, defaults[col])
        label = FEATURE_LABELS_ID.get(col, col)

        if val is None or (isinstance(val, float) and np.isnan(val)):
            cleaned[col] = defaults[col]
            warnings.append(f"{label} kosong, diisi otomatis nilai default ({defaults[col]}).")
            continue

        if col in CATEGORICAL_FEATURES:
            try:
                ival = int(val)
                if valid_categories and col in valid_categories and ival not in valid_categories[col]:
                    warnings.append(
                        f"Kode {label} ({ival}) tidak dikenal, diganti nilai umum ({defaults[col]})."
                    )
                    ival = int(defaults[col])
                cleaned[col] = ival
            except (TypeError, ValueError):
                cleaned[col] = int(defaults[col])
                warnings.append(f"Input {label} tidak valid, dikembalikan ke nilai default.")
        elif col in BINARY_FEATURES:
            try:
                ival = int(val)
                if ival not in (0, 1):
                    ival = 1 if ival > 0 else 0
                    warnings.append(f"{label} disesuaikan ke nilai biner ({ival}).")
                cleaned[col] = ival
            except (TypeError, ValueError):
                cleaned[col] = int(defaults[col])
                warnings.append(f"Input {label} tidak valid, dikembalikan ke nilai default.")
        else:
            try:
                fval = float(val)
                if not np.isfinite(fval):
                    raise ValueError("non-finite")
            except (TypeError, ValueError):
                cleaned[col] = defaults[col]
                warnings.append(f"Input {label} bukan angka valid, diisi nilai median ({defaults[col]}).")
                continue

            if col in FEATURE_BOUNDS:
                low, high, is_int = FEATURE_BOUNDS[col]
                if fval < low:
                    warnings.append(f"{label} ({fval}) di bawah batas minimum {low}, disesuaikan ke {low}.")
                    fval = float(low)
                elif fval > high:
                    warnings.append(f"{label} ({fval}) melebihi batas maksimum {high}, disesuaikan ke {high}.")
                    fval = float(high)
                cleaned[col] = int(round(fval)) if is_int else round(fval, 2)
            else:
                cleaned[col] = round(fval, 2)

    # Konsistensi logis: jumlah mata kuliah lulus tidak boleh melebihi yang diambil
    if "Curricular units 1st sem (approved)" in cleaned and "Curricular units 1st sem (enrolled)" in cleaned:
        if cleaned["Curricular units 1st sem (approved)"] > cleaned["Curricular units 1st sem (enrolled)"]:
            enrolled = cleaned["Curricular units 1st sem (enrolled)"]
            warnings.append(
                f"Mata kuliah lulus Sem 1 ({cleaned['Curricular units 1st sem (approved)']}) "
                f"melebihi yang diambil ({enrolled}); disesuaikan ke {enrolled}."
            )
            cleaned["Curricular units 1st sem (approved)"] = enrolled

    # Jika tidak ada mata kuliah lulus dan nilai > 0 tidak dilarang, tetapi jika enrolled == 0 maka grade = 0
    if cleaned.get("Curricular units 1st sem (enrolled)", 1) == 0 and cleaned.get("Curricular units 1st sem (grade)", 0) > 0:
        warnings.append("Mata kuliah diambil Sem 1 bernilai 0, maka rata-rata nilai Sem 1 disesuaikan ke 0.")
        cleaned["Curricular units 1st sem (grade)"] = 0.0

    df_row = pd.DataFrame([cleaned], columns=feature_cols)
    return df_row, warnings


def classify_dropout_risk(
    dropout_prob: float,
    thresholds: dict[str, float] | None = None,
) -> dict[str, str]:
    """Mengelompokkan peluang putus kuliah menjadi status Aman / Waspada / Berisiko (aturan simulasi)."""
    thr = thresholds or DEFAULT_RISK_THRESHOLDS
    safe_max = float(thr.get("safe_max", 0.25))
    warn_max = float(thr.get("warn_max", 0.50))

    if dropout_prob < safe_max:
        return {
            "status": "Aman",
            "color": "#1D8A4E",
            "bg": "#EDF7F1",
            "summary": "Peluang risiko putus kuliah berada di zona rendah pada simulasi ini.",
            "action": "Pertahankan ritme belajar, lanjutkan pemantauan rutin di akhir semester.",
        }
    if dropout_prob < warn_max:
        return {
            "status": "Waspada",
            "color": "#B7791F",
            "bg": "#FEF8EC",
            "summary": "Terdapat sinyal risiko sedang yang perlu diperhatikan lebih awal.",
            "action": "Disarankan konsultasi dengan dosen pembimbing akademik dan cek beban SKS atau administrasi.",
        }
    return {
        "status": "Berisiko",
        "color": "#C93B32",
        "bg": "#FDF0EF",
        "summary": "Peluang putus kuliah tergolong tinggi dibandingkan pola historis data latih.",
        "action": "Prioritaskan pendampingan akademik, evaluasi kendala kuliah/biaya, dan susun rencana perbaikan studi.",
    }


def explain_local_factors(
    pipeline: Any,
    input_df: pd.DataFrame,
    defaults: dict[str, Any],
    feature_cols: list[str],
    dropout_class_idx: int = 0,
    top_n: int = 5,
) -> list[dict[str, Any]]:
    """Menghitung sensitivitas lokal tiap fitur terhadap peluang Dropout dibanding profil default training."""
    base_probs = pipeline.predict_proba(input_df[feature_cols])[0]
    p_drop_input = float(base_probs[dropout_class_idx])

    perturbed_rows = []
    tested_cols = []
    for col in feature_cols:
        cur_val = input_df.iloc[0][col]
        def_val = defaults[col]
        try:
            if abs(float(cur_val) - float(def_val)) < 1e-6:
                continue
        except (TypeError, ValueError):
            if str(cur_val) == str(def_val):
                continue
        row_copy = input_df.iloc[0].copy()
        row_copy[col] = def_val
        perturbed_rows.append(row_copy)
        tested_cols.append(col)

    if not perturbed_rows:
        return []

    batch_df = pd.DataFrame(perturbed_rows, columns=feature_cols)
    batch_probs = pipeline.predict_proba(batch_df)[:, dropout_class_idx]

    factors = []
    for col, p_without in zip(tested_cols, batch_probs):
        delta = p_drop_input - float(p_without)
        if abs(delta) < 1e-4:
            continue
        raw_in = input_df.iloc[0][col]
        fmt_in = int(round(float(raw_in))) if col in CATEGORICAL_FEATURES or col in BINARY_FEATURES or (col in FEATURE_BOUNDS and FEATURE_BOUNDS[col][2]) else round(float(raw_in), 2)
        factors.append(
            {
                "feature": col,
                "label_id": FEATURE_LABELS_ID.get(col, col),
                "input_value": fmt_in,
                "baseline_value": defaults[col],
                "delta_dropout": delta,
                "abs_delta": abs(delta),
                "direction": "Menaikkan risiko" if delta > 0 else "Menurunkan risiko",
            }
        )

    factors.sort(key=lambda x: x["abs_delta"], reverse=True)
    return factors[:top_n]
