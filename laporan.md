# Laporan Proyek Mini Machine Learning End-to-End: SIPMA

**Judul:** Prediksi Risiko Putus Kuliah dan Keberhasilan Akademik Mahasiswa Menggunakan Machine Learning  
**Nama Sistem:** SIPMA — *Sistem Peringatan Dini Risiko Putus Kuliah*  
**Lingkungan Teruji:** Python 3.14.4, scikit-learn 1.9.1, Streamlit 1.67.0, FastAPI 0.165.0 (CPU-only)

---

## 1. Masalah Bisnis
Tingkat putus kuliah (*dropout*) berdampak langsung bagi masa depan mahasiswa serta efektivitas program studi di perguruan tinggi. Kampus membutuhkan mekanisme **peringatan dini** agar dosen pembimbing akademik dan layanan kemahasiswaan dapat mendeteksi mahasiswa berisiko sedini mungkin — idealnya pada akhir semester pertama — dan memberikan pendampingan akademik maupun finansial sebelum mahasiswa berhenti kuliah.

Secara teknis, masalah ini dirumuskan sebagai **klasifikasi multikelas 3 kategori** (`Dropout`, `Enrolled`, `Graduate`) dengan prioritas utama menjaga **Recall kelas Dropout** agar mahasiswa berisiko tidak lolos sebagai "aman" (*false negative*).

---

## 2. Sumber, Verifikasi, & Audit Kualitas Data
Data diambil dan diverifikasi langsung dari repositori resmi **UCI Machine Learning Repository (ID 697)**: *"Predict Students' Dropout and Academic Success"* (DOI: `10.24432/C5MC89`), yang disusun oleh Valentim Realinho, Mónica Vieira Martins, Jorge Machado, dan Luís Baptista dari **Instituto Politécnico de Portalegre, Portugal** (2021) di bawah lisensi **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

### Hasil Verifikasi Langsung File Mentah (`data/raw_uci/data.csv`)
- **Ukuran file mentah:** `533.230` byte (pemisah kolom titik koma `;`).
- **Dimensi:** `4.424` baris mahasiswa × `37` kolom (`36` fitur + `1` kolom target `Target`).
- **Missing value & duplikat:** `0` missing value dan `0` baris duplikat.
- **Distribusi kelas (tidak seimbang):**
  - `Graduate`: **2.209** mahasiswa (**49,93%**)
  - `Dropout`: **1.421** mahasiswa (**32,12%**)
  - `Enrolled`: **794** mahasiswa (**17,95%**)
- **Temuan kualitas data:**
  1. Nama kolom mentah `'Daytime/evening attendance\t'` memiliki karakter *tab* tersembunyi di akhir nama, sehingga dibersihkan otomatis saat pemuatan (`col.strip()`).
  2. Sembilan kolom numerik bertipe `int64` (seperti `Course`, `Application mode`, `Marital status`, `Mother's occupation`, `Father's occupation`) adalah kode kategori nominal dan wajib melalui *One-Hot Encoding*.
  3. Nilai rata-rata `0.0` muncul pada **718** mahasiswa di semester 1 dan **870** mahasiswa di semester 2. Berdasarkan aturan nilai Portugal (skala `0–20`), nilai `0` menandakan mahasiswa belum meluluskan satu pun mata kuliah. Karena merupakan sinyal risiko nyata (bukan kesalahan sensor), *outlier* statistik metode IQR **tidak dihapus**.

---

## 3. Exploratory Data Analysis (EDA) & Kebocoran Data (*Data Leakage*)
### Pola Korelasi Terkuat terhadap Kejadian `Dropout`
- **Korelasi negatif terkuat (makin tinggi, risiko Dropout makin turun):**
  - `Curricular units 2nd sem (grade)`: `-0,5718`
  - `Curricular units 2nd sem (approved)`: `-0,5695`
  - `Curricular units 1st sem (grade)`: `-0,4807`
  - `Curricular units 1st sem (approved)`: `-0,4791`
  - `Tuition fees up to date`: `-0,4291`
  - `Scholarship holder`: `-0,2454`
- **Korelasi positif terkuat (makin tinggi, risiko Dropout makin naik):**
  - `Age at enrollment`: `+0,2542`
  - `Debtor`: `+0,2294`
  - `Gender` (`1 = laki-laki`): `+0,2040`

### Eksperimen Kebocoran Data: Dengan vs Tanpa Fitur Semester 2
Fitur semester 2 (`Curricular units 2nd sem (grade)`, `approved`, `evaluations`, `enrolled`, `credited`, `without evaluations`) baru diketahui pada akhir tahun pertama. Jika dipakai dalam sistem peringatan dini, prediksi tampak lebih mudah, padahal saat itu sebagian mahasiswa berisiko sudah terlanjur berhenti kuliah.

| Model (`class_weight='balanced'`) | Accuracy Tanpa Sem 2 | Accuracy Dengan Sem 2 | Macro-F1 Tanpa Sem 2 | Macro-F1 Dengan Sem 2 | ROC-AUC OvR Tanpa Sem 2 | ROC-AUC OvR Dengan Sem 2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0,7096 | 0,7322 | 0,6704 | 0,6947 | 0,8623 | 0,8851 |
| Random Forest | 0,7175 | 0,7593 | 0,6663 | 0,7107 | 0,8615 | 0,8819 |
| HistGradientBoosting | 0,7107 | 0,7254 | 0,6713 | 0,6822 | 0,8621 | 0,8812 |

**Konsekuensi praktis:** Menyertakan fitur semester 2 menaikkan *Macro-F1* hingga **+0,0444** pada Random Forest dan *ROC-AUC OvR* hingga **+0,0228**. Namun karena misi SIPMA adalah **peringatan dini akhir semester 1**, maka model produksi yang di-deploy sengaja **mengeluarkan seluruh 6 fitur semester 2** dan hanya menggunakan **30 fitur awal** agar bebas dari kebocoran informasi masa depan.

---

## 4. Preprocessing, Pembagian Data, 3 Model, & Tuning
### Pembagian Data & Pipeline
Data dibagi dari awal menjadi **80% Train (3.539 baris)** dan **20% Test (885 baris)** dengan `stratify=y` dan `random_state=42`. Data Test **dikunci** dan tidak pernah digunakan saat *tuning* maupun perhitungan nilai *default* median/modus.

Seluruh transformasi dimasukkan ke dalam `sklearn.pipeline.Pipeline` dengan `ColumnTransformer`:
1. **9 fitur kategorikal nominal:** `SimpleImputer(strategy='most_frequent')` + `OneHotEncoder(handle_unknown='ignore', min_frequency=15, sparse_output=False)`.
2. **8 fitur biner (0/1):** `SimpleImputer(strategy='most_frequent')` (passthrough).
3. **13 fitur numerik (skenario peringatan dini):** `SimpleImputer(strategy='median')` + `StandardScaler()`.

### Ruang Pencarian `RandomizedSearchCV` (`StratifiedKFold 5-Fold`, `scoring='f1_macro'`)
| Model | Ruang Pencarian Hyperparameter | `n_iter` |
| :--- | :--- | :---: |
| Logistic Regression | `C`: `[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]`, `solver`: `['lbfgs', 'saga']` | 14 |
| Random Forest | `n_estimators`: `[150, 250, 350, 450]`, `max_depth`: `[8, 12, 16, 22, None]`, `min_samples_split`: `[2, 5, 10, 15]`, `min_samples_leaf`: `[1, 2, 4, 8]`, `max_features`: `['sqrt', 'log2', 0.4]` | 16 |
| HistGradientBoosting | `learning_rate`: `[0.03, 0.05, 0.08, 0.12, 0.18]`, `max_iter`: `[120, 200, 300, 400]`, `max_leaf_nodes`: `[15, 31, 45, 63]`, `min_samples_leaf`: `[10, 20, 35, 50]`, `l2_regularization`: `[0.0, 0.1, 1.0, 5.0]`, `max_depth`: `[4, 6, 8, None]` | 16 |

### Hasil CV, Parameter Terbaik, Waktu Proses, & Efek `class_weight` (Skenario Peringatan Dini 30 Fitur)
| Model | `class_weight` | CV Macro-F1 (Mean ± Std) | Test Accuracy | Test Macro-F1 | Test Weighted-F1 | Recall Dropout | Recall Enrolled | ROC-AUC OvR | Waktu Tuning |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** | **none** | **0,6680 ± 0,0108** | **0,7435** | **0,6631** | **0,7314** | **0,7359** | 0,3396 | 0,8553 | 174,46 dtk |
| Random Forest | none | 0,6454 ± 0,0066 | 0,7277 | 0,6286 | 0,7073 | 0,7113 | 0,2579 | 0,8644 | 185,40 dtk |
| HistGradientBoosting | none | 0,6843 ± 0,0286 | 0,7209 | 0,6523 | 0,7163 | 0,6937 | 0,3962 | 0,8500 | 315,49 dtk |
| Logistic Regression | balanced | 0,6829 ± 0,0189 | 0,7096 | 0,6704 | 0,7223 | 0,6655 | 0,5912 | 0,8623 | 146,52 dtk |
| Random Forest | balanced | 0,6949 ± 0,0237 | 0,7175 | 0,6663 | 0,7219 | 0,6796 | 0,5094 | 0,8615 | 153,83 dtk |
| HistGradientBoosting | balanced | 0,7023 ± 0,0226 | 0,7107 | 0,6713 | 0,7239 | 0,6549 | 0,6038 | 0,8621 | 321,70 dtk |

**Parameter terbaik model terpilih (`Logistic Regression`, `class_weight=none`):** `{'solver': 'lbfgs', 'C': 10.0}`.

**Analisis Efek `class_weight='balanced'`:**  
Karena kelas `Enrolled` paling kecil (`17,95%`), pemberian `class_weight='balanced'` menaikkan *Recall Enrolled* secara drastis (mis. Logistic Regression dari `33,96%` menjadi `59,12%`), sehingga *Macro-F1* naik tipis (`0,6631` -> `0,6704`). Namun efek sampingnya, kasus `Dropout` perbatasan ikut tertarik ke kelas `Enrolled` sehingga **Recall Dropout justru turun** pada seluruh model (`73,59%` -> `66,55%` pada Logistic Regression). Pendekatan pembobotan kelas dipilih alih-alih `SMOTE` agar seluruh 3 kelas tetap dilatih pada distribusi observasi asli tanpa sampel sintetis; sedangkan pada tugas multikelas ini evaluasi memakai *Macro-F1*, *Recall* per kelas, dan *ROC-AUC OvR* sebagai padanan *PR-AUC* pada klasifikasi biner berisiko.

---

## 5. Evaluasi Mendalam, Error Analysis, & Pemilihan Model Terbaik
### Metrik Per Kelas Model Terpilih (`Logistic Regression`, Data Test `n = 885`)
- **Accuracy:** `74,35%` | **Macro-F1:** `0,6631` | **Weighted-F1:** `0,7314` | **ROC-AUC OvR Macro:** `0,8553`
- **Per Kelas:**
  - `Dropout` (`n=284`): Precision `77,99%`, **Recall `73,59%`**, F1 `75,72%`, ROC-AUC OvR **`0,9004`**
  - `Enrolled` (`n=159`): Precision `47,79%`, Recall `33,96%`, F1 `39,71%`, ROC-AUC OvR `0,7707`
  - `Graduate` (`n=442`): Precision `78,37%`, Recall `89,37%`, F1 `83,51%`, ROC-AUC OvR `0,8947`
- **Confusion Matrix 3×3 (baris = aktual, kolom = prediksi `[Dropout, Enrolled, Graduate]`):**
  - Aktual `Dropout`: `[209, 33, 42]`
  - Aktual `Enrolled`: `[38, 54, 67]`
  - Aktual `Graduate`: `[21, 26, 395]`

### Error Analysis
1. **Kelas paling sulit:** `Enrolled` (recall `33,96%`). Sebanyak **67 dari 159** mahasiswa `Enrolled` ditebak `Graduate` dan **38** ditebak `Dropout` karena status "masih kuliah" merupakan zona transisi yang cirinya tumpang tindih dengan dua kelas lain.
2. **Subkelompok dengan error tertinggi:** Mahasiswa dengan rata-rata nilai semester 1 di rentang batas `0,1–11,9` (`n=230`, error rate `33,04%`) dan kelompok usia `21–25 tahun` (`n=180`, error rate `31,11%`). Sebaliknya, mahasiswa dengan nilai Sem 1 = `0` (`n=136`) terdeteksi dengan *Dropout Recall* `96,36%`, dan penunggak biaya kuliah (`n=109`) terdeteksi dengan *Dropout Recall* `97,85%`.
3. **False Negative Paling Berbahaya (`Dropout` ditebak `Graduate`, `42` orang):** Profil median kelompok ini memiliki nilai Sem 1 `12,95`, lulus `5` mata kuliah, dan `97,62%` lancar membayar biaya kuliah pada awal studi. Ini menunjukkan adanya kejadian tak terduga di semester lanjutan yang tidak tertangkap di akhir semester 1.

### Interpretasi Fitur (*Permutation Importance* pada `Macro-F1`)
Lima fitur teratas yang paling menurunkan *Macro-F1* saat diacak nilainya:
1. Jumlah mata kuliah lulus Sem 1 (`0,2309 ± 0,0145`)
2. Pembayaran UKT/biaya kuliah lancar (`0,0463 ± 0,0076`)
3. Jumlah mata kuliah diambil Sem 1 (`0,0455 ± 0,0087`)
4. Program studi / `Course` (`0,0382 ± 0,0084`)
5. Rata-rata nilai Sem 1 skala 0–20 (`0,0268 ± 0,0058`)

*(Catatan: nilai ini menggambarkan asosiasi prediktif statistik, **bukan hubungan sebab-akibat**).*

### Alasan Pemilihan Model Terbaik
**Logistic Regression (`class_weight=none`, `C=10.0`, `solver='lbfgs'`)** dipilih sebagai model produksi terbaik karena:
1. **Recall Dropout tertinggi (`73,59%`)** dan **Accuracy tertinggi (`74,35%`)** di antara seluruh 6 kandidat peringatan dini.
2. **Stabilitas CV sangat baik** (`0,6680 ± 0,0108`), jauh lebih stabil dibanding HistGradientBoosting (`±0,0286`).
3. **Kemampuan pemeringkatan risiko unggul** (*Dropout* OvR ROC-AUC `0,9004`).
4. **Sederhana dan sangat ringan (`0,007 MB`)**, cepat dijalankan di server CPU biasa, dan mudah dijelaskan kepada pihak non-teknis.

---

## 6. Deployment Aplikasi Web "SIPMA"
Proyek SIPMA menyediakan dua implementasi antarmuka yang memuat *pipeline* tersimpan yang sama (`model.joblib`, `7,1 KB`) dan fungsi validasi terpusat yang identik (`utils.py`):
1. **Prototipe Streamlit (`app.py`):** Desain minimalis terang (latar putih, font Inter, satu aksen biru `#0071E3`, responsif di layar `390px` dan `1440px`, tanpa login).
2. **Aplikasi Web Produksi Live (`https://sipma.lippsrv.my.id`):** Backend **FastAPI (`server.py`)** + **SQLite (`sipma.db`)** dan frontend **React + Vite + Tailwind CSS (`frontend/`)**, dilengkapi mode Demo (`tamu-demo`) & akun tim ter-hash `pbkdf2_hmac`, *Scatter Plot* sebaran mahasiswa (sampel 240 data), **unggah massal Excel/CSV/PDF** dengan perapian kolom otomatis, serta **ekspor laporan Excel & PDF siap cetak**.

Formulir `Cek Risiko` menampilkan **10 fitur terpenting** dalam skala asli dataset (nilai `0–20`), sementara 20 fitur lain terisi otomatis dari median/modus data latih di bagian *Pengaturan lanjutan*. Aturan ambang simulasi berdasarkan peluang `Dropout` (`< 25%` **Aman**, `25%–49,9%` **Waspada**, `>= 50%` **Berisiko**) telah dicek pada probabilitas *out-of-fold* CV data latih: tingkat dropout aktual di zona Aman hanya **8,36%**, zona Waspada **33,80%**, dan zona Berisiko **82,07%** (cakupan deteksi gabungan Waspada + Berisiko mencapai **84,43%** dari seluruh kasus Dropout).

### Pengendalian Risiko Deployment
- **Input Salah:** Seluruh input manual maupun unggahan file divalidasi tipe dan rentang nilainya melalui `validate_and_prepare_input()` di `utils.py` (termasuk normalisasi koma desimal & penyesuaian batas aman).
- **Data Drift:** Distribusi fitur baru di produksi perlu dipantau secara statistik apabila nanti diterapkan pada data kampus berbeda dari dataset Portugal.
- **Performance Drift:** Evaluasi berkala menggunakan label aktual semester berikutnya diperlukan agar kualitas deteksi tetap terjaga seiring perubahan kohort mahasiswa.
- **Bias & Keadilan:** Karena kesalahan model berbeda antar subkelompok (mis. nilai batas `0,1–11,9` dan usia `21–25`), audit performa per kelompok dan penegasan etis wajib dilakukan; prediksi tidak boleh dipakai untuk mengambil keputusan sepihak terhadap mahasiswa.

---

## 7. Keterbatasan & Kesimpulan
- **Keterbatasan:** Data berasal dari Portugal (bukan kampus Indonesia), sehingga skala nilai (`0–20`) dan konteks sosioekonomi berbeda; tidak mencatat faktor psikologis, kesehatan, atau perubahan ekonomi mendadak setelah semester 1; prediksi mengandung ketidakpastian dan **bukan sebab-akibat**.
- **Kesimpulan:** SIPMA berhasil membangun alur ML end-to-end yang jujur secara ilmiah — menghindari kebocoran data semester 2, mengutamakan deteksi dini kelas `Dropout` (`73,59%` recall, `0,9004` AUC), serta menyajikan hasil simulasi dalam antarmuka web yang mudah dipahami orang awam.

---

## 8. Outline 10 Slide Presentasi
1. **Slide 1 — Judul & Latar Belakang:** SIPMA: Sistem Peringatan Dini Risiko Putus Kuliah; urgensi intervensi sejak akhir semester 1.
2. **Slide 2 — Rumusan Masalah & Tujuan Bisnis:** Klasifikasi 3 kelas (`Dropout`, `Enrolled`, `Graduate`); mengapa kesalahan meloloskan `Dropout` paling berbahaya.
3. **Slide 3 — Sumber & Verifikasi Dataset UCI #697:** 4.424 baris, 36 fitur, asal Portalegre Portugal, lisensi CC BY 4.0, 0 missing/duplikat, distribusi kelas timpang (50% / 32% / 18%).
4. **Slide 4 — Temuan EDA & Kualitas Data:** Nilai 0 semester 1 (718 kasus) sebagai sinyal valid, korelasi mata kuliah lulus & kelancaran pembayaran UKT.
5. **Slide 5 — Uji Kebocoran Data (*Data Leakage*):** Perbandingan performa Dengan vs Tanpa Semester 2; mengapa SIPMA memilih 30 fitur Semester 1.
6. **Slide 6 — Metodologi & 3 Model Pipeline:** Split 80:20 terkunci, `Pipeline` (`OneHotEncoder` + `StandardScaler`), `StratifiedKFold(5)`, dan `RandomizedSearchCV`.
7. **Slide 7 — Hasil Tuning & Dampak `class_weight`:** Tabel perbandingan 3 model, trade-off `class_weight='balanced'` terhadap `Enrolled` vs `Dropout`.
8. **Slide 8 — Evaluasi Mendalam & Error Analysis:** Confusion Matrix 3×3, ROC-AUC OvR (`0,9004` Dropout), mengapa `Enrolled` sulit, dan 42 kasus false negative.
9. **Slide 9 — Interpretasi Fitur & Demo Aplikasi SIPMA:** Top 5 *Permutation Importance* (non-kausal) + cuplikan alur form 10 fitur hingga status Aman/Waspada/Berisiko.
10. **Slide 10 — Etika, Batasan, & Kesimpulan:** Penegasan bukan alat menghakimi mahasiswa, bukan data kampus lokal, dan rencana pengembangan lanjutan.

---

## 9. Naskah Video Demo Kreatif (Durasi 6 Menit — 4 Anggota Kelompok)
**Konsep Kreatif:** *"Rapat Evaluasi Awal Semester Tim Akademik Kampus"* — dibawakan santai namun terstruktur seperti simulasi nyata tim data & dosen wali yang sedang menguji purwarupa aplikasi SIPMA.

| Waktu | Pembicara | Layar yang Ditampilkan | Naskah Bicara (Ringkas & Alami) |
| :--- | :--- | :--- | :--- |
| **0:00 – 1:15** (75 dtk) | **Anggota 1 (Pembawa Masalah & Data)** | Slide 1–4 & Tab **Eksplorasi Data (EDA)** di menu **Perbandingan Model** | *"Halo semuanya! Bayangkan di akhir semester pertama ada ribuan mahasiswa baru—bagaimana dosen wali tahu siapa yang diam-diam terancam putus kuliah sebelum terlambat? Untuk tugas ML ini, kami membangun SIPMA memakai dataset resmi UCI berisi 4.424 mahasiswa dan 36 fitur. Di tab Eksplorasi Data ini terlihat datanya bersih tanpa missing value, tapi jumlah kelasnya tidak seimbang dan nilai 0 di semester 1 ternyata sinyal penting mahasiswa gagal lulus mata kuliah."* |
| **1:15 – 2:45** (90 dtk) | **Anggota 2 (Arsitek ML & Data Leakage)** | Notebook `sipma_pipeline.ipynb` & Tab **Uji Kebocoran Sem 2** di **Perbandingan Model** | *"Sebelum melatih model, kami mengunci 20% data uji (885 mahasiswa) agar tidak bocor. Kami juga menguji jebakan data leakage: kalau nilai semester 2 ikut dimasukkan, Macro-F1 Random Forest naik jadi 0,711. Tapi untuk peringatan dini, menunggu semester 2 sudah telat! Karena itu SIPMA hanya memakai 30 fitur awal. Kami membandingkan Logistic Regression, Random Forest, dan HistGradientBoosting dalam scikit-learn Pipeline pakai 5-fold Stratified CV dan RandomizedSearchCV."* |
| **2:45 – 4:15** (90 dtk) | **Anggota 3 (Evaluator & Interpretasi)** | Tab **Evaluasi & Faktor** (Confusion Matrix & Permutation Importance) di **Perbandingan Model** | *"Hasilnya menarik! Memakai `class_weight='balanced'` memang menaikkan tebakan kelas Enrolled, tapi justru menurunkan Recall Dropout dari 73,6% jadi 66,6%. Padahal melewatkan mahasiswa Dropout paling berisiko. Jadi kami memilih Logistic Regression tanpa pembobotan karena Accuracy-nya tertinggi (74,35%), Recall Dropout tertinggi (73,59%), CV-nya stabil, dan ukurannya cuma 7 KB. Dari error analysis, kelas Enrolled paling sulit ditebak, dan faktor teratas seperti jumlah matkul lulus Sem 1 serta pembayaran lancar sifatnya korelasi statistik, bukan sebab-akibat."* |
| **4:15 – 6:00** (105 dtk) | **Anggota 4 (Demo Live App & Etika)** | Halaman **Mulai Di Sini** (form cepat 2 kolom), **Cek Risiko** (klik contoh Profil Risiko Tinggi & buka *Pengaturan lanjutan*), lalu **Tentang dan Batasan** | *"Sekarang saya demokan langsung aplikasinya! Halaman utama Mulai Di Sini dibuat sangat sederhana bagi pengguna awam: cukup isi Data Mahasiswa di kiri dan tekan Lihat Hasil Prediksi untuk melihat peluang 3 kelas serta 3 faktor utama di kanan. Di menu Cek Risiko, tersedia simulasi lengkap 10 faktor utama skala asli 0–20 dan 20 fitur pelengkap di Pengaturan lanjutan yang otomatis terisi median/modus data latih, beserta status Aman/Waspada/Berisiko. Terakhir di Tentang dan Batasan, kami tegaskan bahwa SIPMA hanyalah alat belajar simulasi—bukan data kampus kita dan tidak boleh dipakai menentukan nasib mahasiswa sungguhan. Terima kasih!"* |
