# Dashboard Inventaris Barang (UTS Web Application Development)

Aplikasi web full-stack untuk memantau dan mengelola data stok inventaris gudang (**Soal B — Genap**), dibangun menggunakan **FastAPI** pada sisi backend dan **Vue 3 (Vite)** pada sisi frontend.

## Identitas Mahasiswa
* **Nama:** Fransiskus Anaur
* **NIM:** 25120400030
* **Paket Soal:** Soal B (Genap — Dashboard Inventaris)

## Teknologi yang Digunakan
* **Backend:** Python, FastAPI, Uvicorn, Pydantic (penyimpanan *in-memory list* dengan 22 data awal dari `backend/data/barang_seed.json`)
* **Frontend:** Vue 3 (Composition API), Vite, Vanilla CSS (Responsive Desktop, Tablet, dan Mobile)
* **Version Control:** Git & GitHub

## Struktur Proyek
```text
uts-dashboard-inventaris/
├── backend/
│   ├── data/
│   │   └── barang_seed.json    # 22 data awal inventaris gudang
│   └── main.py                 # REST API FastAPI & validasi Pydantic
├── frontend/
│   ├── src/
│   │   ├── App.vue             # Komponen utama dashboard inventaris
│   │   └── style.css           # Gaya dasar tata letak responsif
│   └── package.json
├── .gitignore
└── README.md
```

## Fitur Utama
1. **4 Tile Ringkasan Statistik:** Total jenis barang, jumlah barang dengan stok menipis & habis ($\le 10$), jumlah kategori unik, dan total unit stok fisik.
2. **Manajemen Data Barang (CRUD):** Tambah barang baru (`POST /barang`), ubah data/stok barang (`PUT /barang/{id}`), dan hapus barang (`DELETE /barang/{id}`).
3. **Pencarian & Pengurutan:** Pencarian *real-time* berdasarkan nama atau kategori barang, serta pengurutan berdasarkan Nama (A–Z / Z–A), Jumlah Stok (Terendah / Tertinggi), dan ID (Terlama / Terbaru).
4. **Indikator Status Stok:** Label otomatis berdasarkan ambang batas stok (**Aman**: $> 10$, **Menipis**: $1\text{--}10$, **Habis**: $0$).
5. **Visualisasi & Responsivitas:** Grafik batang distribusi stok per kategori menggunakan CSS murni serta tampilan adaptif untuk layar Desktop, Tablet, dan Mobile.

## Cara Menjalankan Aplikasi

### 1. Menjalankan Server Backend (FastAPI)
Buka terminal pertama dan arahkan ke folder `backend`:
```bash
cd backend
.\venv\Scripts\Activate.ps1
python -m pip install fastapi uvicorn
python -m uvicorn main:app --reload
```
Server API akan aktif di `http://127.0.0.1:8000` dan dokumentasi interaktif dapat diakses melalui `http://127.0.0.1:8000/docs`.

### 2. Menjalankan Server Frontend (Vue 3)
Buka terminal kedua dan arahkan ke folder `frontend`:
```bash
cd frontend
npm install
npm run dev
```
Aplikasi web dapat dibuka melalui browser pada alamat `http://localhost:5173`.