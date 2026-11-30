# SIPMA — Sistem Informasi Prediksi Mahasiswa dan Akademik

Aplikasi web peringatan dini berbasis Machine Learning untuk memprediksi peluang status akademik mahasiswa (**Dropout / Putus Kuliah**, **Enrolled / Masih Kuliah**, atau **Graduate / Lulus**) menggunakan data awal Semester 1 dan latar belakang sosio-ekonomi.

---

## Ringkasan Proyek
- **Dataset:** *Predict Students' Dropout and Academic Success* (UCI Machine Learning Repository ID `#697`, lisensi **CC BY 4.0** — Instituto Politécnico de Portalegre, Portugal; `4.424` baris, `36` fitur + `1` target, `0` missing & `0` duplikat).
- **Model Terpilih:** `Logistic Regression` (`class_weight=none`, `C=10.0`, `solver=lbfgs`) melalui `sklearn.pipeline.Pipeline`, `StratifiedKFold(5)`, `RandomizedSearchCV`, serta uji anti-kebocoran fitur Semester 2:
  - **Test Accuracy:** `74.35%`
  - **Macro-F1:** `0.6631`
  - **Dropout Recall:** `73.59%`
  - **Dropout ROC-AUC (OvR):** `0.9004`
- **Arsitektur Aplikasi:**
  - **Backend:** FastAPI ([server.py](server.py)) + SQLite (`sipma.db`)
  - **Frontend:** React + Vite + Tailwind CSS + komponen gaya Shadcn UI `dashboard-01` ([frontend/](frontend))

---

## Fitur Utama
1. **Simulasi Manual & Profil Lengkap:** Prediksi cepat 6 fitur inti (*Mulai Di Sini*) dan simulasi lengkap 10 fitur utama + fitur lanjutan Semester 1 (*Cek Risiko*) lengkap dengan 3 preset profil dan 3–5 faktor lokal paling berpengaruh.
2. **Upload & Auto-Rapikan Excel / CSV / PDF:** Unggah file `.xlsx`, `.xls`, `.csv`, atau `.pdf` teks (termasuk kolom acak atau koma desimal Indonesia), dirapikan otomatis melalui `validate_and_prepare_input()` di [utils.py](utils.py), lalu diprediksi sekaligus (*batch*).
3. **Ekspor Laporan Siap Cetak:** Unduh hasil prediksi ke **Excel (`.xlsx`)** (otomatis A4 Landscape & *fit-to-width*, lengkap dengan logo SIPMA) maupun **PDF (`.pdf`)** berformat kop resmi.
4. **Evaluasi & Perbandingan Model:** Menampilkan ringkasan 3 model (`Logistic Regression`, `Random Forest`, `HistGradientBoostingClassifier`), uji kebocoran Semester 2, Confusion Matrix, Top 10 Permutation Importance, dan EDA dataset.
5. **Manajemen Akses & Database Lokal:** Akun tim (`role: tim`, password ter-hash `pbkdf2_hmac` di SQLite) dapat melihat seluruh riwayat detail dan mengunduh database (`.xlsx` / `.db`) langsung dari web, sedangkan mode demo (`tamu-demo`) dibatasi hanya untuk simulasi.

---

## Struktur Folder Utama
```text
├── server.py                 # Backend FastAPI, SQLite, upload & ekspor Excel/PDF
├── utils.py                  # Validasi input, preprocessing, klasifikasi & faktor lokal
├── train_model.py            # Pelatihan, CV, tuning, uji leakage & penyimpanan model
├── model.joblib              # Pipeline model Logistic Regression terlatih
├── eduguard_colab.ipynb      # Notebook pipeline lengkap (siap Google Colab)
├── frontend/                 # Frontend React + Tailwind + Shadcn UI (termasuk dist/)
├── data/raw_uci/data.csv     # Dataset UCI #697 terverifikasi
├── artifacts/                # Ringkasan metrik & EDA (metrics_summary.json)
├── assets/sipma_logo.png     # Logo aplikasi SIPMA
├── requirements.txt          # Dependensi Python
└── Jalankan SIPMA.bat        # Launcher lokal Windows
```

---

## Cara Menjalankan Secara Lokal
1. Pastikan Python virtual environment aktif dan dependensi terpasang:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan server FastAPI (otomatis melayani API & frontend di `http://localhost:8501`):
   ```bash
   python server.py
   ```
   *(Atau klik dua kali `Jalankan SIPMA.bat` di Windows.)*

---

## Batasan & Etika Penggunaan
- **Alat simulasi tugas kuliah:** Bukan sistem akademik resmi kampus dan tidak boleh digunakan untuk menilai atau memberi sanksi kepada mahasiswa sungguhan.
- **Konteks data:** Dataset berasal dari Portugal (skala nilai `0–20`) sehingga bukan representasi langsung kondisi kampus Indonesia.
- **Non-kausal:** Faktor yang ditampilkan menunjukkan pola statistik historis, bukan hubungan sebab-akibat.
