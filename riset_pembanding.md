# Riset Pembanding Proyek Serupa (Dataset UCI #697 & Referensi Aplikasi)

Dokumen ini merangkum hasil penelusuran langsung terhadap **4 repositori GitHub** yang menggunakan dataset UCI *"Predict Students' Dropout and Academic Success"* (ID 697) serta **1 referensi aplikasi Streamlit** performa akademik (`dahimbis`). Seluruh temuan dicatat secara jujur berdasarkan isi repositori dan kode yang diperiksa, tanpa menyalin kode, tata letak, maupun identitas visualnya.

---

## 1. Ringkasan Perbandingan 4 Proyek UCI #697 + 1 Referensi Streamlit

| Aspek | Proyek 1: `ranga4all1/student-dropout-and-success-prediction` | Proyek 2: `antoniomacu/End-to-end-Drop-Out-Project` | Proyek 3: `annakepowicz/Students-dropout-prediction` | Proyek 4: `alecngo/Predict-students-dropout-and-academic-success` | Referensi UI: `dahimbis/Predicting-student-performance-using-Machine-Learning---Streamlit-App` | **EduGuard (Proyek Ini)** |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Dataset** | UCI #697 (4.424 baris) | UCI #697 (4.424 baris) | UCI #697 (4.424 baris) | UCI #697 (4.424 baris) | Dataset skor belajar & CGPA skala 5.0 (berbeda) | **UCI #697 terverifikasi (4.424 baris, 36 fitur)** |
| **Model yang Diuji** | Logistic Regression, Decision Tree, Random Forest, XGBoost | XGBoost & pembanding klasik | Logistic Regression (custom & sklearn), ablatif L1/L2/Poly | LogReg, KNN, Decision Tree, Random Forest, SVM, Keras Deep Learning | Linear Regression & Random Forest | **Tepat 3 model: Logistic Regression, Random Forest, HistGradientBoosting** |
| **Pipeline & Preprocessing** | *Kurang rapi*: di `train.py`, `StandardScaler` di-fit ulang secara manual tanpa `Pipeline`, dan `train_test_split` tidak memakai `stratify=y` | Memakai pipeline untuk model terbaik (`best_model.joblib`) | Sangat rapi: `Pipeline` + `ColumnTransformer` + `stratify=y` | Pembersihan manual (ubah `;` ke `,`), hapus outlier global | Kamus pemetaan manual (*feature dictionaries*) | **`sklearn.pipeline.Pipeline` penuh (encoding + scaling di dalam CV), split terstratifikasi dari awal** |
| **Cross-Validation & Tuning** | `cross_val_score` dasar | RandomSearch, GridSearch, Optuna | Optimasi & studi ablasi sistematis | GridSearchCV | Tidak dirinci | **`StratifiedKFold(5)` + `RandomizedSearchCV` (ruang pencarian, waktu, & parameter terbaik tercatat)** |
| **Penanganan Imbalance** | `compute_class_weight('balanced')` | SMOTE | SMOTE & Tomek Links (Tomek Links + L2 jadi pemenang) | Tidak fokus ke metrik kelas minoritas | Tidak relevan (regresi/multikelas CGPA) | **Perbandingan terkontrol `class_weight='balanced'` vs tanpa bobot** |
| **Metrik Evaluasi** | ROC-AUC & akurasi | Train F1 (82.9%) vs Test F1 (70.4%) | Accuracy (~77.3%), F1-score (~0.765), Log-loss | Accuracy (RF 0.78, DL diklaim 0.92) | MAE, MSE | **Accuracy, Macro-F1, Weighted-F1, Precision/Recall per kelas (fokus Recall Dropout), CM 3x3, ROC-AUC OvR** |
| **Cek Data Leakage (Sem 2)** | **Tidak ada** — langsung memakai fitur semester 2 (`curricular_units_2nd_sem_*`) dalam API | **Tidak ada** pemisahan skenario semester 1 vs semester 2 | Mencatat korelasi Sem 1 -> Sem 2 (0.90), tetapi tidak memisah model peringatan dini | **Tidak ada** — juga menghapus outlier sebelum split (berpotensi bocor distribusi) | Tidak ada | **Eksperimen langsung Dengan vs Tanpa fitur Semester 2 + analisis konsekuensi peringatan dini** |
| **Antarmuka (UI) & Deploy** | Flask REST API + Docker (tanpa antarmuka visual untuk awam) | Hanya Notebook `.ipynb` (tanpa UI) | Hanya skrip CLI & laporan PDF bahasa Polandia (tanpa UI) | Hanya Notebook `.ipynb` (tanpa UI) | Streamlit + SQLite Login/Signup + Matplotlib/Seaborn + banyak emoji | **Streamlit responsif gaya minimalis terang tanpa login, 5 halaman jelas, Plotly interaktif, siap aaPanel** |

---

## 2. Kelebihan dan Kekurangan Jujur Tiap Referensi

### A. `ranga4all1/student-dropout-and-success-prediction`
- **Kelebihan:** Sudah memikirkan sisi produksi dengan membungkus prediksi menjadi REST API Flask, menyediakan pengujian lokal/request, dan menyiapkan `Dockerfile` untuk deploy.
- **Kekurangan:**
  1. Tidak ada antarmuka web bagi pengguna awam (dosen wali atau mahasiswa).
  2. Terdapat celah metodologi pada `train.py`: pembagian data tidak menggunakan `stratify=y` dan penskalaan `StandardScaler` dilakukan di luar `Pipeline` (`fit_transform` dipanggil dua kali pada variabel `scaler` yang sama).
  3. Mengandalkan fitur semester 2 tanpa memisahkan skenario peringatan dini semester 1.

### B. `antoniomacu/End-to-end-Drop-Out-Project`
- **Kelebihan:** Alur kerja cukup lengkap dari EDA hingga *error analysis* dan perbandingan teknik tuning (RandomSearch, GridSearch, Optuna), serta jujur menampilkan kesenjangan performa (*Train F1* 82.9% vs *Test F1* 70.4%).
- **Kekurangan:**
  1. Kesenjangan 12,5 poin antara F1 latih dan F1 uji menandakan *overfitting* yang cukup tinggi akibat SMOTE + tuning agresif.
  2. Berhenti di notebook dan file `.joblib`; belum ada aplikasi interaktif untuk dipakai pengguna akhir.

### C. `annakepowicz/Students-dropout-prediction`
- **Kelebihan:** Secara rekayasa perangkat lunak dan disiplin ML merupakan pembanding terkuat: menggunakan `Pipeline`, `stratify=y`, struktur folder modular (`src/`, `scripts/`), serta studi ablasi yang membandingkan L1/L2, Polynomial Features, SMOTE, dan Tomek Links.
- **Kekurangan:**
  1. Tidak memiliki aplikasi web interaktif (hanya CLI dan laporan PDF berbahasa Polandia).
  2. Walaupun menemukan korelasi sangat tinggi antara Semester 1 dan Semester 2 (0,90), tidak membandingkan secara eksplisit performa sistem **tanpa** fitur Semester 2 untuk kebutuhan peringatan dini.

### D. `alecngo/Predict-students-dropout-and-academic-success`
- **Kelebihan:** Mengeksplorasi banyak algoritma termasuk pembandingan model klasik dan jaringan saraf tiruan (*Deep Learning*) dengan visualisasi TensorBoard.
- **Kekurangan:**
  1. Memakai *Deep Learning* (TensorFlow/Keras) untuk data tabular kecil (4.424 baris), yang lebih berat, sulit dijelaskan ke pihak kampus, dan tidak sesuai prinsip kesederhanaan.
  2. Menghapus outlier secara global di tahap awal berisiko membuang kasus mahasiswa ekstrem yang justru penting dideteksi di dunia nyata.
  3. Fokus pada *accuracy* tanpa analisis *data leakage* semester 2 maupun aplikasi siap pakai.

### E. Referensi UI: `dahimbis/Predicting-student-performance-using-Machine-Learning---Streamlit-App`
- **Kelebihan:** Menunjukkan alur sederhana aplikasi prediksi pendidikan di Streamlit (`predict.py` & `managed_db.py` pada screenshot): pengguna mengisi form 22 input akademik/kebiasaan lalu langsung melihat kategori kelas serta bobot fitur.
- **Kekurangan (hasil inspeksi `README.md` dan seluruh 17 screenshot `pro1.png`–`pro17.png`):**
  1. Repositori hanya berisi `README.md` dan tangkapan layar (`pro1.png`–`pro17.png`); file `.py` tidak diunggah sebagai kode sumber.
  2. Dari screenshot kode `pro14.png`–`pro16.png`, pelatihan model (`RandomForestClassifier` dengan split 75:25 tanpa `stratify`, tanpa `Pipeline`, tanpa CV/tuning) dijalankan langsung di dalam Streamlit saat tombol ditekan, serta ditemukan bug pemetaan kamus (`'Bad': 1` sama dengan `'Good': 1` di `health_dict`, dan nilai `Yes`/`No` tertukar antara `feature_dict` dan `get_fvalue`).
  3. Di layar hasil (`pro8.png`, `pr010.png`), aplikasi menampilkan dump `st.json` mentah 24 fitur, array angka mentah `[4.08064812]`, dan laporan teks mentah `classification_report`.
  4. Memaksa adanya sistem login/daftar SQLite (`usersdata.db`, `pro17.png`), grafik statis Matplotlib/Seaborn, banyak emoji, serta memakai skala CGPA `5.0` (berbeda dari dataset UCI yang berskala `0–20`).

---

## 3. Kesimpulan Posisi EduGuard
Dari keempat proyek UCI #697 dan referensi UI di atas, hampir semuanya **berhenti di notebook/API** atau **kurang memperhatikan kebocoran informasi semester 2** serta **kurang ramah bagi pengguna awam**. **EduGuard** menggabungkan disiplin ML yang bersih (`Pipeline`, `StratifiedKFold`, `RandomizedSearchCV`, uji kebocoran fitur semester 2, evaluasi fokus `Recall Dropout` dan `Macro-F1`, serta `permutation_importance`) dengan antarmuka Streamlit minimalis berbahasa Indonesia sederhana yang dapat langsung diuji lewat komputer lokal maupun server aaPanel.
