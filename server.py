"""Backend FastAPI untuk SIPMA — Sistem Informasi Prediksi Mahasiswa dan Akademik."""

from __future__ import annotations

import hashlib
import hmac
import io
import json
import re
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pydantic import BaseModel
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as RLImage, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from utils import (
    APPLICATION_MODE_MAP,
    ATTENDANCE_MAP,
    BINARY_YES_NO_MAP,
    COURSE_MAP,
    DATA_PATH,
    FEATURE_BOUNDS,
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

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "sipma.db"
LOGO_PATH = BASE_DIR / "assets" / "sipma_logo.png"
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

def _hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    s = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), s.encode("utf-8"), 120_000)
    return dk.hex(), s


def init_db() -> None:
    """Membuat tabel SQLite lokal untuk akun tim & riwayat lengkap simulasi prediksi."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                display_name TEXT NOT NULL,
                role TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                username TEXT NOT NULL,
                source TEXT NOT NULL,
                student_label TEXT NOT NULL,
                sem1_grade REAL NOT NULL,
                sem1_approved INTEGER NOT NULL,
                tuition_ok INTEGER NOT NULL,
                p_dropout REAL NOT NULL,
                p_enrolled REAL NOT NULL,
                p_graduate REAL NOT NULL,
                risk_status TEXT NOT NULL,
                top_factor TEXT NOT NULL
            )
            """
        )
        # Migrasi aman kolom detail tambahan pada database yang sudah ada
        extra_cols = [
            ("sem1_enrolled", "INTEGER DEFAULT 6"),
            ("scholarship", "INTEGER DEFAULT 0"),
            ("debtor", "INTEGER DEFAULT 0"),
            ("age", "INTEGER DEFAULT 18"),
            ("factors_json", "TEXT DEFAULT '[]'"),
            ("raw_inputs_json", "TEXT DEFAULT '{}'"),
        ]
        for col_name, col_def in extra_cols:
            try:
                conn.execute(f"ALTER TABLE prediction_history ADD COLUMN {col_name} {col_def}")
            except sqlite3.OperationalError:
                pass

        # Seed akun tim & demo jika belum ada
        seed_users = [
            ("admin", "Ketua / Pengelola Tim", "tim", "sipma2026"),
            ("luisz", "Luisz", "tim", "sipma2026"),
            ("syamsul", "Syamsul", "tim", "sipma2026"),
            ("dimas", "Dimas", "tim", "sipma2026"),
            ("alip", "Alip", "tim", "sipma2026"),
            ("dosen", "Dosen Penguji", "tim", "sipma2026"),
            ("mahasiswa", "Mahasiswa Demo", "tamu", "eduguard123"),
        ]
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for uname, dname, urole, upw in seed_users:
            exists = conn.execute("SELECT 1 FROM users WHERE username = ?", (uname,)).fetchone()
            if not exists:
                pw_hash, salt = _hash_password(upw)
                conn.execute(
                    "INSERT INTO users (username, display_name, role, password_hash, salt, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (uname, dname, urole, pw_hash, salt, now_str),
                )
        conn.commit()


app = FastAPI(title="SIPMA API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


def _get_bundle() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        raise HTTPException(status_code=500, detail="File model.joblib tidak ditemukan.")
    return joblib.load(MODEL_PATH)


def _get_metrics() -> dict[str, Any]:
    if not METRICS_PATH.exists():
        raise HTTPException(status_code=500, detail="File metrics_summary.json tidak ditemukan.")
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


def _format_cautious_factor(f_item: dict[str, Any]) -> str:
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
    direction = (
        "berkaitan dengan peluang putus kuliah lebih tinggi"
        if delta > 0
        else "berkaitan dengan peluang bertahan lebih baik"
    )
    return f"{f_item['label_id']} ({direction})"


def _predict_single_row(
    bundle: dict[str, Any],
    raw_inputs: dict[str, Any],
    student_label: str = "Simulasi Manual",
) -> dict[str, Any]:
    feature_cols = bundle["feature_cols"]
    defaults = bundle["defaults"]
    valid_categories = bundle.get("valid_categories", {})
    thresholds = bundle.get("risk_thresholds")

    input_df, warns = validate_and_prepare_input(
        raw_inputs,
        defaults=defaults,
        feature_cols=feature_cols,
        valid_categories=valid_categories,
    )
    pipeline = bundle["pipeline"]
    cls_order = list(pipeline.classes_)
    probs_raw = pipeline.predict_proba(input_df[feature_cols])[0]
    probs_map = {c: float(p) * 100.0 for c, p in zip(cls_order, probs_raw)}

    p_drop = round(probs_map["Dropout"], 1)
    p_enr = round(probs_map["Enrolled"], 1)
    p_grad = round(max(0.0, 100.0 - p_drop - p_enr), 1)

    risk_info = classify_dropout_risk(probs_map["Dropout"] / 100.0, thresholds=thresholds)
    dropout_idx = cls_order.index("Dropout")
    raw_factors = explain_local_factors(
        pipeline=pipeline,
        input_df=input_df,
        defaults=defaults,
        feature_cols=feature_cols,
        dropout_class_idx=dropout_idx,
        top_n=6,
    )
    seen: set[str] = set()
    factors_text: list[str] = []
    for item in raw_factors:
        txt = _format_cautious_factor(item)
        if txt not in seen:
            seen.add(txt)
            factors_text.append(txt)
        if len(factors_text) == 5:
            break
    if not factors_text:
        factors_text = [
            "Profil input mendekati nilai rata-rata mahasiswa pada data latih",
            "Tidak ada faktor ekstrem yang mendorong perubahan peluang secara tajam",
        ]

    outcomes = [
        {"label": "Putus Kuliah", "key": "Dropout", "pct": p_drop},
        {"label": "Masih Kuliah", "key": "Enrolled", "pct": p_enr},
        {"label": "Lulus", "key": "Graduate", "pct": p_grad},
    ]
    top_outcome = max(outcomes, key=lambda x: x["pct"])

    cleaned = input_df.iloc[0].to_dict()
    return {
        "student_label": student_label,
        "probabilities": {
            "dropout": p_drop,
            "enrolled": p_enr,
            "graduate": p_grad,
        },
        "outcomes": outcomes,
        "top_outcome": top_outcome,
        "risk": risk_info,
        "factors": factors_text,
        "warnings": warns,
        "cleaned": {
            "sem1_grade": float(cleaned.get("Curricular units 1st sem (grade)", 0.0)),
            "sem1_enrolled": int(cleaned.get("Curricular units 1st sem (enrolled)", 0)),
            "sem1_approved": int(cleaned.get("Curricular units 1st sem (approved)", 0)),
            "tuition_ok": int(cleaned.get("Tuition fees up to date", 1)),
            "scholarship": int(cleaned.get("Scholarship holder", 0)),
            "debtor": int(cleaned.get("Debtor", 0)),
            "age": int(cleaned.get("Age at enrollment", 18)),
        },
    }


def _save_history(
    username: str,
    source: str,
    result: dict[str, Any],
) -> None:
    cleaned = result["cleaned"]
    probs = result["probabilities"]
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO prediction_history (
                created_at, username, source, student_label,
                sem1_grade, sem1_approved, tuition_ok,
                p_dropout, p_enrolled, p_graduate,
                risk_status, top_factor,
                sem1_enrolled, scholarship, debtor, age,
                factors_json, raw_inputs_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                username or "tamu-demo",
                source,
                result["student_label"],
                cleaned["sem1_grade"],
                cleaned["sem1_approved"],
                cleaned["tuition_ok"],
                probs["dropout"],
                probs["enrolled"],
                probs["graduate"],
                result["risk"]["status"],
                result["factors"][0] if result["factors"] else "-",
                cleaned.get("sem1_enrolled", 6),
                cleaned.get("scholarship", 0),
                cleaned.get("debtor", 0),
                cleaned.get("age", 18),
                json.dumps(result.get("factors", []), ensure_ascii=False),
                json.dumps(cleaned, ensure_ascii=False),
            ),
        )
        conn.commit()


# --- Normalisasi kolom bebas/berantakan untuk upload Excel/CSV/PDF ---
COLUMN_ALIASES: dict[str, list[str]] = {
    "_name": ["nama", "name", "mahasiswa", "student", "nim", "id_mahasiswa"],
    "Curricular units 1st sem (grade)": [
        "nilai sem 1", "nilai semester 1", "nilai_sem1", "sem1_grade", "grade",
        "nilai", "ip_sem1", "ipk", "rata_nilai", "curricular units 1st sem (grade)",
    ],
    "Curricular units 1st sem (approved)": [
        "matkul lulus", "lulus sem 1", "jumlah lulus", "approved", "sem1_approved",
        "sks lulus", "curricular units 1st sem (approved)",
    ],
    "Curricular units 1st sem (enrolled)": [
        "matkul diambil", "diambil sem 1", "enrolled", "sem1_enrolled", "beban matkul",
        "curricular units 1st sem (enrolled)",
    ],
    "Curricular units 1st sem (evaluations)": [
        "evaluasi sem 1", "evaluations", "ujian sem 1", "curricular units 1st sem (evaluations)",
    ],
    "Tuition fees up to date": [
        "pembayaran", "status pembayaran", "ukt", "spp", "bayar", "tuition",
        "tuition fees up to date", "lancar",
    ],
    "Scholarship holder": [
        "beasiswa", "status beasiswa", "scholarship", "scholarship holder",
    ],
    "Debtor": [
        "tunggakan", "utang", "hutang", "debtor", "menunggak",
    ],
    "Age at enrollment": [
        "usia", "umur", "age", "usia masuk", "age at enrollment",
    ],
    "Admission grade": [
        "nilai masuk", "admission", "admission grade", "skor masuk",
    ],
    "Previous qualification (grade)": [
        "nilai sebelumnya", "nilai sekolah", "previous grade", "previous qualification (grade)",
    ],
    "Daytime/evening attendance": [
        "waktu kuliah", "kelas", "shift", "attendance", "daytime/evening attendance",
    ],
    "Gender": ["gender", "jenis kelamin", "kelamin"],
}


def _clean_col_key(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[_\-]+", " ", str(text).strip().lower()))


def _map_column_name(raw_col: str) -> str | None:
    norm = _clean_col_key(raw_col)
    for target_col, aliases in COLUMN_ALIASES.items():
        if norm == target_col.lower() or norm in aliases:
            return target_col
    for target_col, aliases in COLUMN_ALIASES.items():
        if any(a in norm for a in aliases):
            return target_col
    return None


def _parse_flexible_number(val: Any) -> float | None:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().lower()
    if not s or s in {"nan", "none", "null", "-", "n/a"}:
        return None
    if s in {"ya", "yes", "true", "lancar", "ada", "aktif", "penerima", "lunas", "pagi", "reguler", "laki-laki", "pria"}:
        return 1.0
    if s in {"tidak", "no", "false", "menunggak", "belum", "tidak ada", "non-beasiswa", "malam", "perempuan", "wanita"}:
        return 0.0
    # Tangani format desimal koma Indonesia seperti "12,30"
    s_num = s.replace(",", ".")
    m = re.search(r"-?\d+(?:\.\d+)?", s_num)
    return float(m.group(0)) if m else None


def _df_to_raw_rows(df: pd.DataFrame) -> list[tuple[str, dict[str, Any]]]:
    df = df.dropna(how="all").copy()
    col_map: dict[str, str] = {}
    for col in df.columns:
        mapped = _map_column_name(str(col))
        if mapped and mapped not in col_map.values():
            col_map[col] = mapped

    results: list[tuple[str, dict[str, Any]]] = []
    for idx, row in df.iterrows():
        raw_dict: dict[str, Any] = {}
        label = f"Mahasiswa #{len(results) + 1}"
        for orig_col, target_col in col_map.items():
            cell = row.get(orig_col)
            if target_col == "_name":
                if cell is not None and str(cell).strip() and str(cell).lower() != "nan":
                    label = str(cell).strip()
                continue
            parsed = _parse_flexible_number(cell)
            if parsed is not None:
                raw_dict[target_col] = parsed
        if raw_dict or len(col_map) > 0:
            results.append((label, raw_dict))
    return results


def _extract_rows_from_pdf(pdf_bytes: bytes) -> list[tuple[str, dict[str, Any]]]:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    lines: list[str] = []
    for page in reader.pages:
        txt = page.extract_text() or ""
        for ln in txt.splitlines():
            clean_ln = ln.strip()
            if clean_ln:
                lines.append(clean_ln)

    if not lines:
        raise HTTPException(
            status_code=400,
            detail="PDF tidak memiliki lapisan teks (kemungkinan hasil scan gambar). Gunakan PDF teks atau file Excel/CSV.",
        )

    # Coba deteksi baris bertabular (dipisah |, ;, tab, atau >=2 spasi)
    split_rows: list[list[str]] = []
    for ln in lines:
        if "|" in ln:
            parts = [p.strip() for p in ln.strip("|").split("|") if p.strip()]
        elif ";" in ln:
            parts = [p.strip() for p in ln.split(";")]
        elif "\t" in ln:
            parts = [p.strip() for p in ln.split("\t")]
        else:
            parts = [p.strip() for p in re.split(r"\s{2,}", ln) if p.strip()]
        if len(parts) >= 2:
            split_rows.append(parts)

    # Cari baris header yang cocok dengan minimal 2 kolom fitur
    for i, parts in enumerate(split_rows):
        matched = sum(1 for p in parts if _map_column_name(p) is not None)
        if matched >= 2 and i + 1 < len(split_rows):
            headers = parts
            data_rows = [r for r in split_rows[i + 1 :] if len(r) == len(headers)]
            if data_rows:
                df = pd.DataFrame(data_rows, columns=headers)
                parsed = _df_to_raw_rows(df)
                if parsed:
                    return parsed

    # Fallback: baca pola "Label: Nilai"
    kv_dict: dict[str, Any] = {}
    label = "Ekstrak PDF #1"
    for ln in lines:
        if ":" in ln:
            k, v = ln.split(":", 1)
            mapped = _map_column_name(k)
            if mapped == "_name" and v.strip():
                label = v.strip()
            elif mapped:
                num = _parse_flexible_number(v)
                if num is not None:
                    kv_dict[mapped] = num
    if kv_dict:
        return [(label, kv_dict)]

    raise HTTPException(
        status_code=400,
        detail="Format tabel/kolom pada PDF tidak dikenali. Pastikan ada header seperti Nama, Nilai Sem 1, Lulus, UKT, Usia.",
    )


class LoginRequest(BaseModel):
    username: str = ""
    password: str = ""
    demo: bool = False


class PredictRequest(BaseModel):
    inputs: dict[str, Any]
    username: str = "tamu-demo"
    student_label: str = "Simulasi Manual"
    save_history: bool = True


class ExportRequest(BaseModel):
    rows: list[dict[str, Any]]


@app.post("/api/login")
def api_login(req: LoginRequest) -> dict[str, Any]:
    if req.demo:
        return {"ok": True, "username": "tamu-demo", "role": "tamu", "display_name": "Tamu Demo"}
    u_clean = req.username.strip().lower()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM users WHERE username = ?", (u_clean,)).fetchone()
    if row is not None:
        calc_hash, _ = _hash_password(req.password, row["salt"])
        if hmac.compare_digest(calc_hash, row["password_hash"]):
            return {
                "ok": True,
                "username": row["username"],
                "role": row["role"],
                "display_name": row["display_name"],
            }
    raise HTTPException(status_code=401, detail="Username atau password salah.")


@app.get("/api/meta")
def api_meta() -> dict[str, Any]:
    bundle = _get_bundle()
    return {
        "defaults": bundle["defaults"],
        "valid_categories": bundle.get("valid_categories", {}),
        "bounds": {k: {"min": v[0], "max": v[1], "is_int": v[2]} for k, v in FEATURE_BOUNDS.items()},
        "labels_id": FEATURE_LABELS_ID,
        "options": {
            "course": [{"value": k, "label": v} for k, v in COURSE_MAP.items()],
            "application_mode": [{"value": k, "label": v} for k, v in APPLICATION_MODE_MAP.items()],
            "marital_status": [{"value": k, "label": v} for k, v in MARITAL_STATUS_MAP.items()],
            "gender": [{"value": k, "label": v} for k, v in GENDER_MAP.items()],
            "attendance": [{"value": k, "label": v} for k, v in ATTENDANCE_MAP.items()],
            "binary": [{"value": k, "label": v} for k, v in BINARY_YES_NO_MAP.items()],
        },
    }


@app.get("/api/metrics")
def api_metrics() -> dict[str, Any]:
    metrics = _get_metrics()
    eda_summary = {}
    if DATA_PATH.exists():
        df = load_dataset(DATA_PATH)
        vc = df["Target"].value_counts().to_dict()
        scatter_sample = []
        for target_name in ("Graduate", "Dropout", "Enrolled"):
            sub = df[df["Target"] == target_name]
            if len(sub) > 80:
                sub = sub.sample(n=80, random_state=42)
            for idx_row, row in sub.iterrows():
                scatter_sample.append(
                    {
                        "id": int(idx_row) + 1,
                        "target": target_name,
                        "x": int(row["Curricular units 1st sem (approved)"]),
                        "y": round(float(row["Curricular units 1st sem (grade)"]), 2),
                        "age": int(row["Age at enrollment"]),
                        "tuition_ok": int(row["Tuition fees up to date"]),
                        "scholarship": int(row["Scholarship holder"]),
                    }
                )
        eda_summary = {
            "total_rows": int(len(df)),
            "total_cols": int(df.shape[1]),
            "target_counts": [
                {"name": k, "count": int(vc.get(k, 0)), "pct": round(vc.get(k, 0) / len(df) * 100, 1)}
                for k in ("Graduate", "Dropout", "Enrolled")
            ],
            "scatter_sample": scatter_sample,
        }
    return {"metrics": metrics, "eda": eda_summary}


@app.post("/api/predict")
def api_predict(req: PredictRequest) -> dict[str, Any]:
    bundle = _get_bundle()
    result = _predict_single_row(bundle, req.inputs, student_label=req.student_label)
    if req.save_history:
        _save_history(req.username, "manual", result)
    return result


@app.post("/api/batch-upload")
async def api_batch_upload(
    file: UploadFile = File(...),
    username: str = "tamu-demo",
) -> dict[str, Any]:
    filename = file.filename or "upload"
    ext = Path(filename).suffix.lower()
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="File kosong.")

    if ext in {".xlsx", ".xls"}:
        df = pd.read_excel(io.BytesIO(raw_bytes))
        extracted = _df_to_raw_rows(df)
    elif ext == ".csv":
        text = raw_bytes.decode("utf-8", errors="replace")
        sep = ";" if text.count(";") > text.count(",") else ","
        df = pd.read_csv(io.StringIO(text), sep=sep)
        extracted = _df_to_raw_rows(df)
    elif ext == ".pdf":
        extracted = _extract_rows_from_pdf(raw_bytes)
    else:
        raise HTTPException(
            status_code=400,
            detail="Format file tidak didukung. Gunakan .xlsx, .xls, .csv, atau .pdf.",
        )

    if not extracted:
        raise HTTPException(
            status_code=400,
            detail="Tidak ada baris data mahasiswa yang berhasil dibaca dari file.",
        )

    bundle = _get_bundle()
    results = []
    for label, raw_inputs in extracted[:300]:
        res = _predict_single_row(bundle, raw_inputs, student_label=label)
        results.append(res)
        _save_history(username, f"batch:{filename}", res)

    summary = {
        "total": len(results),
        "aman": sum(1 for r in results if r["risk"]["status"] == "Aman"),
        "waspada": sum(1 for r in results if r["risk"]["status"] == "Waspada"),
        "berisiko": sum(1 for r in results if r["risk"]["status"] == "Berisiko"),
    }
    return {"filename": filename, "summary": summary, "rows": results}


@app.get("/api/batch-template")
def api_batch_template() -> Response:
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Mahasiswa"
    headers = [
        "Nama",
        "Nilai Sem 1",
        "Matkul Diambil",
        "Matkul Lulus",
        "Pembayaran",
        "Beasiswa",
        "Tunggakan",
        "Usia",
    ]
    ws.append(headers)
    samples = [
        ["Andi Pratama", 14.50, 6, 6, "Lancar", "Ya", "Tidak", 19],
        ["Budi Santoso", 11.25, 6, 3, "Lancar", "Tidak", "Tidak", 20],
        ["Citra Dewi", 7.80, 6, 1, "Menunggak", "Tidak", "Ya", 22],
    ]
    for s in samples:
        ws.append(s)

    thin_side = Side(style="thin", color="E4E4E7")
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    hdr_fill = PatternFill("solid", fgColor="18181B")
    hdr_font = Font(bold=True, size=10, color="FAFAFA")
    ws.row_dimensions[1].height = 24
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.border = cell_border
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for r_idx in range(2, len(samples) + 2):
        ws.row_dimensions[r_idx].height = 20
        for c_idx, cell in enumerate(ws[r_idx], start=1):
            cell.border = cell_border
            cell.font = Font(size=9.5, color="09090B")
            cell.alignment = Alignment(horizontal="left" if c_idx == 1 else "center", vertical="center")
            if c_idx == 2:
                cell.number_format = "0.00"

    for col_letter, width in [("A", 22), ("B", 13), ("C", 15), ("D", 14), ("E", 14), ("F", 12), ("G", 13), ("H", 10)]:
        ws.column_dimensions[col_letter].width = width

    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="template_sipma.xlsx"'},
    )


@app.post("/api/export/excel")
def api_export_excel(req: ExportRequest) -> Response:
    wb = Workbook()
    ws = wb.active
    ws.title = "Hasil Prediksi SIPMA"
    ws.views.sheetView[0].showGridLines = True

    aman_n = sum(1 for r in req.rows if r.get("risk", {}).get("status") == "Aman")
    wasp_n = sum(1 for r in req.rows if r.get("risk", {}).get("status") == "Waspada")
    risk_n = sum(1 for r in req.rows if r.get("risk", {}).get("status") == "Berisiko")

    # Kop resmi lembaga/lab pada baris 1-3 dengan logo SIPMA di A1
    if LOGO_PATH.exists():
        ws.merge_cells("A1:A2")
        xl_img = XLImage(str(LOGO_PATH))
        xl_img.width = 40
        xl_img.height = 40
        ws.add_image(xl_img, "A1")
        title_range = "B1:J1"
        sub_range = "B2:J2"
        title_cell = "B1"
        sub_cell = "B2"
    else:
        title_range = "A1:J1"
        sub_range = "A2:J2"
        title_cell = "A1"
        sub_cell = "A2"

    ws.merge_cells(title_range)
    ws[title_cell] = "SIPMA"
    ws[title_cell].font = Font(bold=True, size=14, color="09090B")
    ws[title_cell].alignment = Alignment(horizontal="left", vertical="bottom")
    ws.row_dimensions[1].height = 22

    ws.merge_cells(sub_range)
    ws[sub_cell] = "Sistem Informasi Prediksi Mahasiswa dan Akademik  |  Model: Logistic Regression (UCI #697 Sem 1)"
    ws[sub_cell].font = Font(size=9.5, color="52525B")
    ws[sub_cell].alignment = Alignment(horizontal="left", vertical="top")
    ws.row_dimensions[2].height = 18

    ws.merge_cells("A3:J3")
    ws["A3"] = (
        f"Tanggal Cetak: {datetime.now().strftime('%d-%m-%Y %H:%M')}   |   "
        f"Total Dianalisis: {len(req.rows)}   |   Aman: {aman_n}   |   Waspada: {wasp_n}   |   Berisiko: {risk_n}"
    )
    ws["A3"].font = Font(size=9, bold=True, color="18181B")
    ws["A3"].alignment = Alignment(horizontal="left", vertical="center")
    ws["A3"].fill = PatternFill("solid", fgColor="F4F4F5")
    ws.row_dimensions[3].height = 20

    ws.row_dimensions[4].height = 8

    headers = [
        "No",
        "Mahasiswa",
        "Nilai Sem 1",
        "Matkul Lulus",
        "UKT Lancar",
        "Putus Kuliah (%)",
        "Masih Kuliah (%)",
        "Lulus (%)",
        "Status Risiko",
        "Faktor Utama",
    ]
    ws.append([])  # baris 4 pemisah
    ws.append(headers)  # baris 5 header tabel

    thin_side = Side(style="thin", color="E4E4E7")
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    hdr_fill = PatternFill("solid", fgColor="18181B")
    hdr_font = Font(bold=True, size=9.5, color="FAFAFA")
    ws.row_dimensions[5].height = 25
    for cell in ws[5]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.border = cell_border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    zebra_fill = PatternFill("solid", fgColor="FAFAFA")
    risk_styles = {
        "Aman": (PatternFill("solid", fgColor="ECFDF5"), Font(bold=True, size=9.5, color="15803D")),
        "Waspada": (PatternFill("solid", fgColor="FFFBEB"), Font(bold=True, size=9.5, color="B45309")),
        "Berisiko": (PatternFill("solid", fgColor="FEF2F2"), Font(bold=True, size=9.5, color="B91C1C")),
    }

    for idx, r in enumerate(req.rows, start=1):
        c = r.get("cleaned", {})
        p = r.get("probabilities", {})
        risk = r.get("risk", {})
        status_str = risk.get("status", "-")
        factors = r.get("factors", [])
        top_factor = factors[0] if factors else "-"
        ws.append(
            [
                idx,
                r.get("student_label", f"Mahasiswa #{idx}"),
                round(float(c.get("sem1_grade", 0)), 2),
                int(c.get("sem1_approved", 0)),
                "Lancar" if c.get("tuition_ok", 1) == 1 else "Menunggak",
                round(float(p.get("dropout", 0)), 1),
                round(float(p.get("enrolled", 0)), 1),
                round(float(p.get("graduate", 0)), 1),
                status_str,
                top_factor,
            ]
        )
        row_num = idx + 5
        for col_idx, cell in enumerate(ws[row_num], start=1):
            cell.border = cell_border
            cell.font = Font(size=9.5, color="09090B")
            if idx % 2 == 0:
                cell.fill = zebra_fill
            horiz = "left" if col_idx in (2, 10) else "center"
            cell.alignment = Alignment(horizontal=horiz, vertical="center", wrap_text=True)
            if col_idx == 3:
                cell.number_format = "0.00"
            elif col_idx in (6, 7, 8):
                cell.number_format = '0.0"%"'
            elif col_idx == 9 and status_str in risk_styles:
                cell.fill, cell.font = risk_styles[status_str]
        est_lines = max(1, (len(top_factor) // 42) + 1)
        ws.row_dimensions[row_num].height = max(21, est_lines * 15)

    footer_row = len(req.rows) + 7
    ws.merge_cells(f"A{footer_row}:J{footer_row}")
    ws[f"A{footer_row}"] = (
        "Catatan: Hasil merupakan simulasi pola statistik tugas kuliah Machine Learning "
        "(bukan sistem resmi kampus dan bukan hubungan sebab-akibat)."
    )
    ws[f"A{footer_row}"].font = Font(italic=True, size=8.5, color="71717A")

    col_widths = {
        "A": 6,
        "B": 22,
        "C": 12,
        "D": 13,
        "E": 13,
        "F": 15,
        "G": 15,
        "H": 12,
        "I": 14,
        "J": 46,
    }
    for letter, width in col_widths.items():
        ws.column_dimensions[letter].width = width

    # Siap cetak langsung (A4 Landscape, muat 1 halaman lebar tanpa setting manual di Excel)
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_margins.left = 0.35
    ws.page_margins.right = 0.35
    ws.page_margins.top = 0.45
    ws.page_margins.bottom = 0.45
    ws.page_margins.header = 0.2
    ws.page_margins.footer = 0.2
    ws.print_title_rows = "1:5"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="hasil_prediksi_sipma.xlsx"'},
    )


@app.post("/api/export/pdf")
def api_export_pdf(req: ExportRequest) -> Response:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(A4),
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SipmaTitle",
        parent=styles["Heading1"],
        fontSize=14,
        leading=17,
        textColor=colors.HexColor("#09090B"),
        spaceAfter=2,
    )
    sub_style = ParagraphStyle(
        "SipmaSub",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#71717A"),
        spaceAfter=2,
    )
    cell_style = ParagraphStyle(
        "SipmaCell",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#09090B"),
    )
    kpi_lbl_style = ParagraphStyle(
        "KpiLbl",
        parent=styles["Normal"],
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#71717A"),
    )
    kpi_val_style = ParagraphStyle(
        "KpiVal",
        parent=styles["Normal"],
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#09090B"),
    )

    aman_n = sum(1 for r in req.rows if r.get("risk", {}).get("status") == "Aman")
    wasp_n = sum(1 for r in req.rows if r.get("risk", {}).get("status") == "Waspada")
    risk_n = sum(1 for r in req.rows if r.get("risk", {}).get("status") == "Berisiko")

    # Kop resmi lembaga / laboratorium dengan logo SIPMA
    logo_cell: Any = ""
    if LOGO_PATH.exists():
        logo_cell = RLImage(str(LOGO_PATH), width=13 * mm, height=13 * mm)

    kop_text = [
        Paragraph("<b>SIPMA</b>", title_style),
        Paragraph(
            f"Sistem Informasi Prediksi Mahasiswa dan Akademik &nbsp;|&nbsp; Model: Logistic Regression (UCI #697 Sem 1) &nbsp;|&nbsp; Dicetak: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            sub_style,
        ),
    ]
    kop_tbl = Table([[logo_cell, kop_text]], colWidths=[16 * mm, 253 * mm])
    kop_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LINEBELOW", (0, 0), (-1, 0), 1.2, colors.HexColor("#18181B")),
            ]
        )
    )

    # 4 kartu ringkasan monokrom ala Shadcn dashboard-01
    kpi_tbl = Table(
        [
            [
                [Paragraph("TOTAL DIANALISIS", kpi_lbl_style), Paragraph(f"<b>{len(req.rows)} Mahasiswa</b>", kpi_val_style)],
                [Paragraph("STATUS AMAN", kpi_lbl_style), Paragraph(f"<b>{aman_n}</b>", kpi_val_style)],
                [Paragraph("STATUS WASPADA", kpi_lbl_style), Paragraph(f"<b>{wasp_n}</b>", kpi_val_style)],
                [Paragraph("STATUS BERISIKO", kpi_lbl_style), Paragraph(f"<b>{risk_n}</b>", kpi_val_style)],
            ]
        ],
        colWidths=[65 * mm, 65 * mm, 65 * mm, 65 * mm],
    )
    kpi_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FAFAFA")),
                ("BOX", (0, 0), (0, 0), 0.6, colors.HexColor("#E4E4E7")),
                ("BOX", (1, 0), (1, 0), 0.6, colors.HexColor("#E4E4E7")),
                ("BOX", (2, 0), (2, 0), 0.6, colors.HexColor("#E4E4E7")),
                ("BOX", (3, 0), (3, 0), 0.6, colors.HexColor("#E4E4E7")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    elements = [kop_tbl, Spacer(1, 4 * mm), kpi_tbl, Spacer(1, 5 * mm)]

    table_data = [
        ["No", "Mahasiswa", "Nilai", "Lulus", "UKT", "Putus (%)", "Masih (%)", "Lulus (%)", "Risiko", "Faktor Dominan"]
    ]
    risk_color_map = {
        "Aman": "#15803D",
        "Waspada": "#B45309",
        "Berisiko": "#B91C1C",
    }
    for idx, r in enumerate(req.rows, start=1):
        c = r.get("cleaned", {})
        p = r.get("probabilities", {})
        risk = r.get("risk", {})
        status_str = str(risk.get("status", "-"))
        factors = r.get("factors", [])
        student_lbl = escape(str(r.get("student_label", f"#{idx}")))
        top_f = escape(str(factors[0] if factors else "-"))
        r_col = risk_color_map.get(status_str, "#09090B")
        risk_para = Paragraph(f'<font color="{r_col}"><b>{escape(status_str)}</b></font>', cell_style)
        table_data.append(
            [
                str(idx),
                Paragraph(student_lbl, cell_style),
                f"{c.get('sem1_grade', 0):.2f}",
                str(c.get("sem1_approved", 0)),
                "Lancar" if c.get("tuition_ok", 1) == 1 else "Tunggak",
                f"{p.get('dropout', 0):.1f}%",
                f"{p.get('enrolled', 0):.1f}%",
                f"{p.get('graduate', 0):.1f}%",
                risk_para,
                Paragraph(top_f, cell_style),
            ]
        )

    col_widths = [10 * mm, 36 * mm, 16 * mm, 14 * mm, 18 * mm, 20 * mm, 20 * mm, 20 * mm, 20 * mm, 95 * mm]
    tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#18181B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("ALIGN", (0, 1), (0, -1), "CENTER"),
                ("ALIGN", (2, 1), (8, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E4E4E7")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAFAFA")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(tbl)
    elements.append(Spacer(1, 5 * mm))
    elements.append(
        Paragraph(
            "Catatan Metodologi: Hasil merupakan simulasi pola statistik tugas kuliah Machine Learning "
            "(bukan sistem resmi kampus dan bukan hubungan sebab-akibat).",
            sub_style,
        )
    )
    doc.build(elements)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="laporan_sipma.pdf"'},
    )


@app.get("/api/history")
def api_history(username: str = "tamu-demo", role: str = "tamu", limit: int = 100) -> dict[str, Any]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        if role == "tim":
            rows = conn.execute(
                "SELECT * FROM prediction_history ORDER BY id DESC LIMIT ?",
                (min(max(limit, 1), 500),),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM prediction_history WHERE username = ? ORDER BY id DESC LIMIT ?",
                (username, min(max(limit, 1), 100)),
            ).fetchall()
    return {"items": [dict(r) for r in rows]}


@app.get("/api/export/database/excel")
def api_export_database_excel(role: str = "tamu") -> Response:
    if role != "tim":
        raise HTTPException(status_code=403, detail="Akses unduh database hanya untuk akun tim.")
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        db_rows = [dict(r) for r in conn.execute("SELECT * FROM prediction_history ORDER BY id DESC").fetchall()]

    export_rows = []
    for r in db_rows:
        try:
            factors = json.loads(r.get("factors_json") or "[]")
        except Exception:
            factors = []
        if not factors and r.get("top_factor"):
            factors = [r["top_factor"]]
        export_rows.append(
            {
                "student_label": f"{r['student_label']} ({r['username']})",
                "cleaned": {
                    "sem1_grade": r.get("sem1_grade", 0),
                    "sem1_approved": r.get("sem1_approved", 0),
                    "tuition_ok": r.get("tuition_ok", 1),
                },
                "probabilities": {
                    "dropout": r.get("p_dropout", 0),
                    "enrolled": r.get("p_enrolled", 0),
                    "graduate": r.get("p_graduate", 0),
                },
                "risk": {"status": r.get("risk_status", "-")},
                "factors": factors,
            }
        )
    return api_export_excel(ExportRequest(rows=export_rows))


@app.get("/api/export/database/sqlite")
def api_export_database_sqlite(role: str = "tamu") -> FileResponse:
    if role != "tim":
        raise HTTPException(status_code=403, detail="Akses unduh database hanya untuk akun tim.")
    if not DB_PATH.exists():
        raise HTTPException(status_code=404, detail="File database belum tersedia.")
    return FileResponse(DB_PATH, media_type="application/octet-stream", filename="sipma.db")


@app.delete("/api/history")
def api_clear_history(role: str = "tamu") -> dict[str, Any]:
    if role != "tim":
        raise HTTPException(status_code=403, detail="Hanya akun tim yang dapat membersihkan database.")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM prediction_history")
        conn.commit()
    return {"ok": True}


@app.get("/sipma_logo.png")
@app.get("/favicon.png")
def serve_logo() -> FileResponse:
    if LOGO_PATH.exists():
        return FileResponse(LOGO_PATH, media_type="image/png")
    raise HTTPException(status_code=404, detail="Logo tidak ditemukan.")


if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str) -> FileResponse:
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.exists() and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8501)
