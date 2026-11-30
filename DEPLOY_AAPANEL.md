# Panduan Deploy EduGuard di aaPanel (Linux, CPU-Only)

Panduan ini ditulis langkah demi langkah untuk pengguna awam agar aplikasi **EduGuard** berjalan di server VPS Linux menggunakan **aaPanel**, lengkap dengan reverse proxy **Nginx + WebSocket** (wajib untuk Streamlit) dan **SSL HTTPS**.

> **Catatan Versi Teruji:** Proyek ini dikembangkan dan diuji pada **Python 3.14.4** (`scikit-learn==1.9.1`, `streamlit==1.67.0`). Paket yang di-pin di `requirements.txt` memerlukan Python **3.11 atau lebih baru** (disarankan **Python 3.12–3.14** pada aaPanel). Semua path di kode bersifat **relatif** (tidak ada `C:\...`) dan hanya membutuhkan **CPU** (tanpa GPU).

---

## Langkah 1 — Siapkan File Proyek yang Akan Di-upload
Siapkan folder `eduguard` di komputer Anda berisi file berikut (folder `.venv` lokal **TIDAK perlu** di-upload karena kita akan membuat venv baru di Linux):
- `app.py`
- `train_model.py`
- `utils.py`
- `model.joblib` (`~7 KB`)
- `requirements.txt`
- `.streamlit/config.toml`
- `data/raw_uci/data.csv`
- `artifacts/metrics_summary.json`

## Langkah 2 — Upload ke Server lewat aaPanel
1. Login ke dashboard **aaPanel** Anda.
2. Buka menu **Files** di sidebar kiri, masuk ke direktori tujuan, misalnya `/www/wwwroot/eduguard`.
3. Upload file proyek (atau upload `.zip` lalu klik kanan **Unzip** di aaPanel).
4. Pastikan struktur di dalam `/www/wwwroot/eduguard` rapi (terlihat `app.py`, `model.joblib`, `requirements.txt`, folder `.streamlit/`, `data/`, dan `artifacts/`).

## Langkah 3 — Pasang Python & Buat Virtual Environment (venv)
1. Di aaPanel **App Store**, cari dan pastikan **Python Manager** terpasang (atau cek lewat **Terminal** di aaPanel).
2. Buka **Terminal** di aaPanel, lalu jalankan perintah satu per satu:
   ```bash
   cd /www/wwwroot/eduguard
   python3 --version   # pastikan minimal 3.11+ (ideal 3.12 / 3.14)
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
   *(Jika `python3` bawaan VPS versi lama, misal 3.8/3.10, instal versi Python 3.12 atau 3.14 melalui **Python Manager** di aaPanel, lalu ganti `python3` menjadi `/www/server/python_manager/versions/3.14.x/bin/python3`.)*

3. Uji coba cepat bahwa model dan aplikasi bisa jalan:
   ```bash
   .venv/bin/python -c "import joblib; m = joblib.load('model.joblib'); print('Model OK:', m['model_name'])"
   ```

## Langkah 4 — Jalankan EduGuard sebagai Service (Tetap Hidup Otomatis)
Agar Streamlit tetap berjalan meski terminal ditutup, gunakan **Supervisor Manager** (tersedia di aaPanel App Store) atau buat service `systemd`.

### Opsi A (Mudah via aaPanel Supervisor Manager):
1. Instal **Supervisor** dari **App Store** aaPanel.
2. Buka **Supervisor** -> klik **Add Daemon**:
   - **Name:** `eduguard`
   - **Run User:** `www` (atau `root`)
   - **Run Dir:** `/www/wwwroot/eduguard`
   - **Start Command:** `/www/wwwroot/eduguard/.venv/bin/streamlit run app.py --server.port 8501 --server.address 127.0.0.1 --server.headless true`
3. Simpan dan pastikan statusnya **Running**.

### Opsi B (Via Terminal `systemd`):
Buat file `/etc/systemd/system/eduguard.service`:
```ini
[Unit]
Description=EduGuard Streamlit App
After=network.target

[Service]
Type=simple
User=www
WorkingDirectory=/www/wwwroot/eduguard
ExecStart=/www/wwwroot/eduguard/.venv/bin/streamlit run app.py --server.port 8501 --server.address 127.0.0.1 --server.headless true
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```
Lalu aktifkan:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now eduguard
sudo systemctl status eduguard
```

## Langkah 5 — Reverse Proxy Nginx DENGAN Dukungan WebSocket (Wajib untuk Streamlit)
Streamlit memakai WebSocket (`/ _stcore/stream`) agar tombol dan grafik interaktif berjalan. Tanpa header WebSocket di Nginx, halaman hanya akan macet di tulisan *"Please wait..."*.

1. Di aaPanel, buka menu **Website** -> **Add site** -> masukkan domain/subdomain Anda (misalnya `eduguard.domainanda.com`, pilih PHP version: **Pure Static**).
2. Klik nama domain tersebut -> pilih tab **Reverse proxy** -> **Add Reverse Proxy**:
   - **Proxy Name:** `eduguard_app`
   - **Target URL:** `http://127.0.0.1:8501`
3. Setelah dibuat, klik **Config** pada aturan Reverse Proxy tersebut dan pastikan blok `location /` memuat header WebSocket berikut:
   ```nginx
   location / {
       proxy_pass http://127.0.0.1:8501;
       proxy_http_version 1.1;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       proxy_set_header X-Forwarded-Proto $scheme;

       # Wajib untuk WebSocket Streamlit
       proxy_set_header Upgrade $http_upgrade;
       proxy_set_header Connection "upgrade";
       proxy_read_timeout 86400;
       proxy_buffering off;
   }

   location /_stcore/stream {
       proxy_pass http://127.0.0.1:8501/_stcore/stream;
       proxy_http_version 1.1;
       proxy_set_header Host $host;
       proxy_set_header Upgrade $http_upgrade;
       proxy_set_header Connection "upgrade";
       proxy_read_timeout 86400;
   }
   ```
4. Simpan konfigurasi Nginx dan klik **Reload** pada layanan Nginx di aaPanel.

## Langkah 6 — Aktifkan SSL (HTTPS)
1. Buka pengaturan domain di menu **Website** aaPanel -> tab **SSL** -> pilih **Let's Encrypt**.
2. Centang domain Anda -> klik **Apply**.
3. Aktifkan toggle **Force HTTPS** di kanan atas agar semua akses otomatis aman.
4. Buka `https://eduguard.domainanda.com` di browser laptop dan HP untuk memastikan tombol **Hitung Simulasi Risiko** serta grafik Plotly muncul normal.
