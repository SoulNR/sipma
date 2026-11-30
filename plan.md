# Rencana Kerja End-to-End Proyek EduGuard (8 Tahap)

**Judul Proyek:** Prediksi Risiko Putus Kuliah dan Keberhasilan Akademik Mahasiswa Menggunakan Machine Learning  
**Nama Aplikasi:** EduGuard — *Sistem Peringatan Dini Risiko Putus Kuliah*  
**Lokasi Proyek:** `C:\Projects\eduguard`  
**Prinsip Kerja:** Semua keputusan teknis dicatat beserta alasannya, setiap output diverifikasi dengan dijalankan langsung, tanpa deep learning/cloud/login, dan siap deploy di aaPanel (Linux, CPU-only, path relatif).

---

## Tahap 1: Riset Referensi, Verifikasi Dataset UCI, & Persiapan Lingkungan
- **Tujuan:** Menyiapkan folder proyek dan virtual environment, mengunduh & memverifikasi dataset asli UCI *"Predict Students' Dropout and Academic Success"* (jumlah baris, kolom, distribusi kelas, ukuran file, lisensi, asal data), serta mempelajari referensi tanpa menyalin kode/identitas.
- **Aktivitas:**
  1. Membuat folder `C:\Projects\eduguard` beserta struktur awal (`data/`, `models/`, `assets/`, `qa_screenshots/`, `.streamlit/`).
  2. Mengunduh dataset UCI (via `ucimlrepo` atau unduhan langsung arsip resmi UCI ID 697) dan memverifikasi metadata + hash/ukurannya.
  3. Mempelajari referensi GitHub (`dahimbis/Predicting-student-performance-using-Machine-Learning---Streamlit-App`) dan proyek pembanding lainnya di GitHub untuk `riset_pembanding.md`.
  4. Mempelajari struktur menu publik & istilah pada SIKA Unindra (dari screenshot yang dilampirkan pengguna & halaman publik non-login jika ada) untuk inspirasi istilah yang akrab bagi mahasiswa, sekaligus mencatat kekurangan tampilannya agar desain EduGuard jauh lebih bersih.
- **Keputusan & Alasan:** Menggunakan virtual environment lokal agar versi library terkunci dan dapat direplikasi bersih saat deploy di aaPanel.

## Tahap 2: Eksplorasi Data (EDA) & Analisis Kebocoran Data (Data Leakage)
- **Tujuan:** Memenuhi rubrik *Business & Data (20%)* secara menyeluruh.
- **Aktivitas:**
  1. Merumuskan masalah bisnis: deteksi dini mahasiswa berisiko putus kuliah agar kampus dapat memberi pendampingan lebih awal.
  2. Audit kualitas data: missing values, baris duplikat, tipe data, outlier (IQR), distribusi kelas target (`Dropout`, `Enrolled`, `Graduate`), serta korelasi antar fitur.
  3. Analisis *Data Leakage*: menguji hipotesis bahwa fitur semester 2 (nilai, SKS lulus, evaluasi) membuat prediksi terlalu mudah karena sudah mendekati akhir tahun pertama. Membandingkan performa model **dengan** vs **tanpa** fitur semester 2 dan menjelaskan konsekuensi praktisnya untuk sistem peringatan dini.

## Tahap 3: Pemodelan & Tuning (3 Model + Pipeline + Imbalance)
- **Tujuan:** Memenuhi rubrik *Model & Tuning (30%)*.
- **Aktivitas:**
  1. Split data awal menjadi Train (80%) dan Test (20%) menggunakan `stratify=y` dan `random_state=42`. Data Test dikunci dan tidak disentuh selama tuning.
  2. Membangun `scikit-learn Pipeline` (termasuk `ColumnTransformer` untuk encoding fitur kategorikal/biner dan `StandardScaler` untuk fitur numerik) bagi tepat 3 model:
     - `LogisticRegression`
     - `RandomForestClassifier`
     - `HistGradientBoostingClassifier`
  3. Melakukan `StratifiedKFold(n_splits=5)` + `RandomizedSearchCV` dengan metrik utama `f1_macro` (sambil mencatat `accuracy` dan waktu proses).
  4. Menyusun tabel ruang pencarian hyperparameter, parameter terbaik, serta membandingkan efek penanganan ketidakseimbangan kelas (`class_weight='balanced'` vs tanpa pembobotan).

## Tahap 4: Evaluasi Mendalam, Error Analysis, & Interpretasi
- **Tujuan:** Memenuhi rubrik *Evaluasi & Interpretasi (25%)*.
- **Aktivitas:**
  1. Evaluasi pada data Test: `accuracy`, `macro-F1`, `weighted-F1`, `precision` & `recall` per kelas, `confusion matrix 3x3`, dan `ROC-AUC One-vs-Rest (OvR)`.
  2. Menekankan `recall` kelas `Dropout` (false negative pada `Dropout` paling berbahaya bagi sistem peringatan dini).
  3. *Error Analysis*: mengidentifikasi kelompok mahasiswa yang paling sering salah ditebak (terutama kelas `Enrolled` yang berada di antara `Dropout` dan `Graduate`).
  4. Interpretasi fitur dengan `permutation_importance` (tanpa klaim sebab-akibat).
  5. Menetapkan ambang risiko simulasi (`Aman`, `Waspada`, `Berisiko`) berdasarkan probabilitas kelas `Dropout` dan memilih model terbaik berdasarkan kombinasi performa, stabilitas CV, recall Dropout, dan kesederhanaan.

## Tahap 5: Notebook Teruji & Pipeline Produksi (`train_model.py`, `utils.py`, `model.joblib`)
- **Tujuan:** Menghasilkan kode modular yang bersih, reproducible, dan teruji.
- **Aktivitas:**
  1. Menyusun `utils.py` untuk pemuatan data, definisi grup fitur, validasi input, ringkasan kontribusi faktor lokal untuk input pengguna, dan definisi aturan ambang risiko.
  2. Menyusun `train_model.py` untuk melatih, mengevaluasi, menyimpan ringkasan metrik/grafik (`artifacts/metrics.json`), dan mengekspor `model.joblib` berukuran < 50 MB (berisi pipeline lengkap + metadata median/modus fitur default).
  3. Menyusun dan **mengeksekusi penuh** Jupyter Notebook `eduguard_pipeline.ipynb` dari sel pertama sampai terakhir sehingga seluruh output dan grafik tersimpan di dalam `.ipynb`.

## Tahap 6: Aplikasi Web Streamlit "EduGuard"
- **Tujuan:** Memenuhi rubrik *Deployment (15%)* dan spesifikasi desain minimalis Apple.
- **Aktivitas:**
  1. Konfigurasi `.streamlit/config.toml` (tema terang, latar putih, headless, tanpa telemetry).
  2. Desain CSS khusus di `app.py`: font `Inter`, satu warna aksen biru (`#0071E3` / biru Apple bersih), banyak ruang kosong, tanpa emoji, tanpa ilustrasi, tanpa kartu di dalam kartu, hanya menyembunyikan menu Deploy & footer (header/tombol sidebar tetap terlihat), responsif 390px & 1440px.
  3. 5 halaman di sidebar (menu aktif konsisten):
     - **Mulai Di Sini** (alur 4 langkah + glosarium bahasa sehari-hari)
     - **Cek Risiko** (halaman utama: form 10 fitur paling penting skala asli 0–20 + "Pengaturan lanjutan" berisi fitur lainnya terisi median/modus training, validasi input aman, hasil utama titik warna + status Aman/Waspada/Berisiko, grafik bar peluang 3 kelas menyorot hanya Putus kuliah, dan 5 faktor paling berpengaruh)
     - **Perbandingan Model** (tabel CV, tuning, perbandingan leakage vs non-leakage, efek `class_weight`, confusion matrix, ROC-AUC)
     - **Eksplorasi Data** (EDA interaktif Plotly: distribusi kelas, kualitas data, korelasi, fitur semester 1 vs 2)
     - **Tentang dan Batasan** (asal data terverifikasi, bukan dari kampus tertentu, etika penggunaan, keterbatasan, non-kausalitas).

## Tahap 7: Dokumentasi, Materi Belajar, Riset Pembanding, & Panduan Deploy
- **Tujuan:** Memenuhi rubrik *Laporan & Presentasi (10%)* dan seluruh file pendukung.
- **Aktivitas:**
  1. `laporan.md`: laporan ilmiah lengkap + outline 10 slide + naskah video demo kreatif 5–7 menit untuk 4 anggota kelompok.
  2. `BELAJAR.md`: maksimal 3 halaman, bahasa awam + analogi, penjelasan angka asli proyek, 15 tanya-jawab dosen, dan 5 kuis latihan.
  3. `riset_pembanding.md`: ulasan jujur 3–4 proyek GitHub serupa pada dataset UCI ini.
  4. `DEPLOY_AAPANEL.md`: langkah deploy awam di aaPanel (upload, venv, pip install, systemd/supervisor service, Nginx reverse proxy **dengan dukungan WebSocket**, SSL).
  5. `Jalankan EduGuard.bat` + shortcut di Desktop pengguna, serta `requirements.txt` dengan versi di-pin.

## Tahap 8: Verifikasi Clean Venv & QA Visual Wajib (Browser Tool)
- **Tujuan:** Memastikan nol error di lingkungan bersih dan tampilan sempurna di desktop maupun HP.
- **Aktivitas:**
  1. Menguji instalasi `requirements.txt` dan menjalankan `train_model.py` + `app.py` di venv baru yang bersih.
  2. Menjalankan Streamlit secara lokal dan melakukan QA visual dengan `browser` subagent pada ukuran **Desktop (1440x900)** dan **HP (390x844)** untuk seluruh 5 halaman (sebelum dan sesudah klik tombol prediksi pada halaman Cek Risiko), menyimpan tangkapan layar di `qa_screenshots/`.
  3. Memeriksa setiap screenshot, memperbaiki bug tata letak/kontras/overflow/konsol yang ditemukan, lalu mengulangi verifikasi hingga bersih.
