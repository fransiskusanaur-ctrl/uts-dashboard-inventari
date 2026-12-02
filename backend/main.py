import json
from pathlib import Path
from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StrictInt

app = FastAPI(
    title="API Dashboard Inventaris Barang (UTS Soal B)",
    description=(
        "REST API untuk mengelola data inventaris gudang menggunakan FastAPI "
        "dan penyimpanan list in-memory yang di-seed dari file JSON."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BarangBase(BaseModel):
    nama: str = Field(
        ...,
        min_length=1,
        description="Nama barang inventaris (wajib diisi)",
        examples=["Laptop Asus Vivobook 14"],
    )
    kategori: str = Field(
        ...,
        min_length=1,
        description="Kategori barang (misal: Elektronik, ATK, Jaringan)",
        examples=["Elektronik"],
    )
    jumlah_stok: StrictInt = Field(
        ...,
        ge=0,
        description="Jumlah stok barang saat ini (wajib angka bulat >= 0)",
        examples=[15],
    )
    lokasi_gudang: str = Field(
        ...,
        min_length=1,
        description="Lokasi penyimpanan barang di gudang",
        examples=["Gudang A - Rak 01"],
    )


class BarangCreate(BarangBase):
    pass


class BarangUpdate(BarangBase):
    pass


class BarangOut(BarangBase):
    id: int = Field(..., description="ID unik barang")


SEED_FILE = Path(__file__).resolve().parent / "data" / "barang_seed.json"


def load_seed_data() -> List[dict]:
    if not SEED_FILE.exists():
        return []
    with open(SEED_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


inventaris_db: List[dict] = load_seed_data()


@app.get("/", tags=["Umum"], summary="Cek status server API")
def read_root():
    return {
        "pesan": "Server Backend Dashboard Inventaris aktif",
        "total_data_awal": len(inventaris_db),
        "dokumentasi": "/docs",
    }


@app.get(
    "/barang",
    response_model=List[BarangOut],
    tags=["Inventaris Barang"],
    summary="Ambil semua daftar barang",
    description="Mengambil seluruh data barang inventaris yang tersimpan di memori server.",
)
def get_semua_barang():
    return inventaris_db


@app.post(
    "/barang",
    response_model=BarangOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Inventaris Barang"],
    summary="Tambah barang baru",
    description="Menambahkan item barang baru ke daftar inventaris dengan ID otomatis.",
)
def tambah_barang(barang: BarangCreate):
    next_id = max((item["id"] for item in inventaris_db), default=0) + 1
    barang_baru = {
        "id": next_id,
        "nama": barang.nama.strip(),
        "kategori": barang.kategori.strip(),
        "jumlah_stok": barang.jumlah_stok,
        "lokasi_gudang": barang.lokasi_gudang.strip(),
    }
    inventaris_db.append(barang_baru)
    return barang_baru


@app.put(
    "/barang/{barang_id}",
    response_model=BarangOut,
    tags=["Inventaris Barang"],
    summary="Ubah data atau stok barang (Fitur Bonus)",
    description="Memperbarui informasi atau jumlah stok barang berdasarkan ID.",
)
def update_barang(barang_id: int, barang_update: BarangUpdate):
    for index, item in enumerate(inventaris_db):
        if item["id"] == barang_id:
            data_terbaru = {
                "id": barang_id,
                "nama": barang_update.nama.strip(),
                "kategori": barang_update.kategori.strip(),
                "jumlah_stok": barang_update.jumlah_stok,
                "lokasi_gudang": barang_update.lokasi_gudang.strip(),
            }
            inventaris_db[index] = data_terbaru
            return data_terbaru
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Barang dengan ID {barang_id} tidak ditemukan",
    )


@app.delete(
    "/barang/{barang_id}",
    tags=["Inventaris Barang"],
    summary="Hapus barang berdasarkan ID",
    description="Menghapus satu item barang dari daftar inventaris berdasarkan ID.",
)
def hapus_barang(barang_id: int):
    for index, item in enumerate(inventaris_db):
        if item["id"] == barang_id:
            barang_terhapus = inventaris_db.pop(index)
            return {
                "pesan": f"Barang '{barang_terhapus['nama']}' berhasil dihapus",
                "id": barang_id,
            }
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Barang dengan ID {barang_id} tidak ditemukan",
    )