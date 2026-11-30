# Panduan Belajar Cepat EduGuard (Untuk Anggota Kelompok Awam)

Dokumen ini ditulis khusus supaya seluruh anggota kelompok paham alur proyek **EduGuard** tanpa perlu latar belakang coding atau matematika berat.

---

## 1. Alur Proyek 8 Tahap (Versi Analogi Sehari-hari)
1. **Kumpulkan & Cek Bahan (Riset + Verifikasi UCI):** Ibarat mau memasak, kita cek dulu jumlah beras dan bumbunya—terverifikasi **4.424 data mahasiswa**, **36 fitur**, `0` data kosong, `0` duplikat.
2. **Kenali Pola & Waspadai Bocoran (EDA + Data Leakage):** Kita lihat mana bahan yang terlalu "curang" dipakai—nilai semester 2 dilarang ikut karena sama saja seperti meramal cuaca kemarin.
3. **Bagi Buku Soal & Kunci Jawaban (Train/Test Split):** 80% data (**3.539** mahasiswa) dipakai belajar, 20% (**885** mahasiswa) dikunci di brankas untuk ujian akhir.
4. **Siapkan Dapur Otomatis (Pipeline):** Pengubah kategori (*One-Hot Encoder*) dan penyama skala angka (*StandardScaler*) dimasukkan ke satu pipa agar dapur latihan dan dapur aplikasi persis sama.
5. **Latih 3 Koki Berbeda & Cari Resep Terbaik (3 Model + CV + Tuning):** Kita adu 3 model (Logistic Regression, Random Forest, HistGradientBoosting) memakai 5 kali ujian latihan bergantian (*StratifiedKFold 5-fold*) dan pencarian setelan terbaik (*RandomizedSearchCV*).
6. **Ujian Akhir & Cek Kesalahan (Evaluasi + Error Analysis):** Kita buka brankas 885 data uji, cek di kelompok mahasiswa mana model paling sering keliru.
7. **Bungkus Jadi Aplikasi Web (Deployment):** Model terbaik disimpan ke `model.joblib` (`0,007 MB`) dan dipasang ke aplikasi web **EduGuard**.
8. **Uji Coba Tampilan HP & Laptop (QA Visual):** Memastikan tombol, grafik, dan tabel nyaman dibuka di layar kecil (`390px`) maupun layar besar (`1440px`).

---

## 2. Empat Konsep Wajib Tahu (Pakai Angka Asli Proyek Ini)
- **Kenapa Stratified Cross-Validation?** Di data kita, proporsi kelas timpang: `Graduate` **49,93%**, `Dropout` **32,12%**, `Enrolled` **17,95%**. *Stratified* memastikan setiap dari 5 lipatan CV tetap menjaga rasio `50% : 32% : 18%` itu, mirip membagi kelas menjadi 5 kelompok piket yang komposisinya selalu adil.
- **Kenapa Macro-F1 bukan Accuracy saja?** Kalau suatu model menebak semua mahasiswa "Lulus", *accuracy*-nya langsung ~50% meski gagal total menebak mahasiswa putus kuliah. **Macro-F1** memberi nilai sama rata untuk ketiga kelas (`Dropout`, `Enrolled`, `Graduate`), sehingga model yang mengabaikan kelas kecil langsung ketahuan jeleknya.
- **Kenapa Data Test Dipisah dan Dikunci?** Sama seperti guru melarang murid menghafal soal ujian asli saat belajar. Jika data Test ikut dipakai mencari hyperparameter terbaik, nilai evaluasi akan bagus semu (*overfitting*).
- **Kenapa Logistic Regression Menang?** Di skenario peringatan dini (tanpa semester 2), Logistic Regression (`class_weight=none`, `C=10.0`) mencetak **Accuracy tertinggi (`74,35%`)**, **Recall Dropout tertinggi (`73,59%` — menangkap 209 dari 284 kasus Dropout)**, **ROC-AUC Dropout `0,9004`**, paling stabil saat CV (`0,6680 ± 0,0108`), dan ukuran file hanya **`0,007 MB`**. Sebaliknya, `class_weight='balanced'` memang menaikkan tebakan `Enrolled` (dari `33,96%` ke `59,12%`), tetapi justru menurunkan Recall Dropout jadi `66,55%`.

---

## 3. Arti Tiap Metrik dalam Bahasa Sederhana
- **Accuracy (`74,35%`):** Dari 100 tebakan di data uji, ~74 tebakan benar.
- **Precision Dropout (`77,99%`):** Dari 100 mahasiswa yang dituduh berisiko Dropout oleh model, ~78 memang benar Dropout.
- **Recall Dropout (`73,59%`):** Dari 100 mahasiswa yang *benar-benar* Dropout, ~74 berhasil tertangkap alarm model. (Ini paling krusial!)
- **Macro-F1 (`0,6631`) & Weighted-F1 (`0,7314`):** Skor gabungan ketepatan & kepekaan; *Macro* memperlakukan 3 kelas setara, *Weighted* menimbang porsi jumlah tiap kelas.
- **Confusion Matrix 3×3:** Tabel kotak 3×3 yang menunjukkan tebakan benar di diagonal utama dan tebakan meleset di luar diagonal.
- **ROC-AUC OvR (`0,8553` rata-rata; `0,9004` khusus Dropout):** Seberapa pintar model memberi skor peluang lebih tinggi ke mahasiswa yang benar-benar Dropout dibanding yang tidak (`1,0` sempurna, `0,5` tebak acak).

---

## 4. 15 Pertanyaan Dosen & Jawaban Singkat Siap Pakai
1. **Kenapa tidak pakai nilai semester 2?** Karena peringatan dini harus jalan sebelum semester 2 selesai. Memakai semester 2 menaikkan Macro-F1 RF jadi `0,7107`, tapi itu *data leakage* untuk deteksi dini.
2. **Kenapa tidak pakai Deep Learning?** Data tabular kita hanya 4.424 baris; model klasik jauh lebih ringan, stabil, dan mudah dijelaskan ke pihak kampus.
3. **Kenapa skala nilai di form 0–20, bukan IPK 4,0?** Karena dataset UCI berasal dari Portugal yang memakai skala nilai 0–20; mengubahnya sembarangan merusak kecocokan dengan data latih.
4. **Kenapa nilai 0 di semester 1 tidak dibuang sebagai outlier?** Karena 718 mahasiswa bernilai 0 akibat belum lulus mata kuliah—itu sinyal risiko Dropout terkuat (`96,36%` recall pada kelompok ini).
5. **Kenapa pilih Logistic Regression daripada Random Forest atau HistGradientBoosting?** Accuracy (`74,35%`) dan Recall Dropout (`73,59%`) paling tinggi di data uji peringatan dini, CV paling stabil (`±0,0108`), dan file cuma `0,007 MB`.
6. **Mengapa `class_weight='balanced'` tidak dipakai di model final?** Karena kelas terkecil adalah `Enrolled` (`17,95%`). Membobotinya menggeser kasus `Dropout` ke `Enrolled` dan menurunkan Recall Dropout dari `73,59%` ke `66,55%`.
7. **Kelas mana yang paling sering salah ditebak?** `Enrolled` (recall `33,96%`), karena mereka masih aktif kuliah sehingga profilnya ada di antara `Dropout` dan `Graduate`.
8. **Kesalahan apa yang paling berbahaya?** *False Negative Dropout* yang ditebak `Graduate` (`42` mahasiswa). Mereka punya nilai Sem 1 bagus (median `12,95`) dan bayar lancar (`97,6%`), jadi drop out kemungkinan dipicu masalah eksternal setelah Sem 1.
9. **Apa fitur paling berpengaruh menurut Permutation Importance?** Jumlah mata kuliah lulus Sem 1 (`0,2309`), kelancaran bayar UKT (`0,0463`), jumlah matkul diambil Sem 1 (`0,0455`), prodi (`0,0382`), dan nilai Sem 1 (`0,0268`).
10. **Apakah artinya nilai Sem 1 rendah *menyebabkan* Dropout?** Bukan! *Permutation importance* hanya mengukur hubungan statistik untuk prediksi, bukan sebab-akibat.
11. **Bagaimana mengisi 20 fitur lain yang tidak ada di form utama?** Otomatis diisi median (angka) atau modus (kategori) dari data **training** saja, dan bisa diubah di *Pengaturan lanjutan*.
12. **Bagaimana mencegah perbedaan cara olah data antara training dan aplikasi?** Seluruh encoder dan scaler dibungkus dalam satu `Pipeline` di `model.joblib` dan memakai fungsi `utils.py` yang sama.
13. **Dari mana ambang Aman (`<25%`), Waspada (`25–50%`), Berisiko (`>=50%`)?** Itu aturan simulasi yang dicek pada probabilitas *out-of-fold* data latih: zona Aman hanya `8,36%` dropout aktual, sedangkan Waspada+Berisiko mencakup `84,43%` seluruh kasus Dropout.
14. **Bolehkah model ini dipakai kampus kita untuk memutuskan DO mahasiswa?** Tidak boleh. Data ini dari Portugal (bukan kampus Indonesia) dan model hanya alat simulasi belajar.
15. **Apa arti error handling jika user memasukkan lulus > diambil?** Fungsi validasi di `utils.py` otomatis menyesuaikan ke batas wajar dan memberi peringatan ramah tanpa membuat aplikasi crash.

---

## 5. Kuis Latihan Kelompok (5 Soal)
1. Berapa jumlah baris total dataset UCI #697 dan kelas mana yang paling sedikit jumlahnya?
2. Mengapa fitur semester 2 dianggap *data leakage* jika dipakai untuk peringatan dini semester 1?
3. Pada model terbaik kita, mana yang lebih besar: `Recall Dropout` atau `Recall Enrolled`? Mengapa?
4. Jika seorang mahasiswa mendapat status **Berisiko** karena menunggak biaya kuliah, bolehkah kampus langsung memberinya surat peringatan DO? Jelaskan alasannya.
5. Mengapa skala `StandardScaler` harus diletakkan di dalam `Pipeline` saat *Cross-Validation*, bukan dijalankan di seluruh data sebelum split?

*Kunci singkat: (1) 4.424 baris; paling sedikit `Enrolled` (794 / 17,95%). (2) Karena baru tersedia setelah tahun pertama selesai, sehingga terlambat untuk pencegahan dini. (3) `Recall Dropout` (73,59%) jauh lebih besar daripada `Recall Enrolled` (33,96%) karena `Enrolled` adalah kelas transisi di tengah. (4) Tidak boleh—prediksi bersifat probabilistik, bukan data kampus lokal, dan bukan sebab-akibat. (5) Agar nilai rata-rata dan standar deviasi data Test/Validasi tidak bocor ke proses latihan.*
