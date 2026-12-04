<script setup>
import { ref, computed, onMounted } from 'vue'

const API_URL = 'http://127.0.0.1:8000/barang'

// State utama data & status UI
const barangList = ref([])
const isLoading = ref(false)
const errorMessage = ref('')

// State pencarian & pengurutan
const searchQuery = ref('')
const sortOrder = ref('asc') // 'asc' (A-Z) atau 'desc' (Z-A)

// State form tambah / edit barang
const formSectionRef = ref(null)
const editingId = ref(null)
const isSubmitting = ref(false)
const formError = ref('')
const notifMessage = ref('')

const form = ref({
  nama: '',
  kategori: '',
  jumlah_stok: 0,
  lokasi_gudang: ''
})

// Tampilkan pesan notifikasi singkat
function showNotif(pesan) {
  notifMessage.value = pesan
  setTimeout(() => {
    notifMessage.value = ''
  }, 3500)
}

// Ambil seluruh data barang dari FastAPI (GET /barang)
async function fetchBarang() {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const response = await fetch(API_URL)
    if (!response.ok) {
      throw new Error(`Gagal memuat data (HTTP ${response.status})`)
    }
    const data = await response.json()
    barangList.value = data
  } catch (err) {
    errorMessage.value =
      'Tidak dapat terhubung ke server backend (http://127.0.0.1:8000). Pastikan server FastAPI sedang berjalan.'
  } finally {
    isLoading.value = false
  }
}

onMounted(() => {
  fetchBarang()
})

// --- COMPUTED: 4 TILE RINGKASAN (filter, map, reduce) ---
const totalJenisBarang = computed(() => barangList.value.length)

const jumlahStokHabis = computed(
  () => barangList.value.filter((item) => item.jumlah_stok === 0).length
)

const jumlahStokMenipis = computed(
  () =>
    barangList.value.filter(
      (item) => item.jumlah_stok >= 1 && item.jumlah_stok <= 10
    ).length
)

const totalPerluPerhatian = computed(
  () => barangList.value.filter((item) => item.jumlah_stok <= 10).length
)

const daftarLokasiUnik = computed(() => {
  const lokasiDariData = barangList.value
    .map((item) => item.lokasi_gudang.trim())
    .filter(Boolean)
  const lokasiDefault = [
    'Gudang A - Rak 01',
    'Gudang A - Rak 02',
    'Gudang A - Rak 03',
    'Gudang A - Rak 04',
    'Gudang B - Rak 01',
    'Gudang B - Rak 02',
    'Gudang C - Rak 01',
    'Gudang C - Rak 02',
    'Gudang C - Rak 04',
    'Gudang Utama - Lantai 1',
    'Gudang Utama - Lantai 2'
  ]
  return [...new Set([...lokasiDariData, ...lokasiDefault])].sort((a, b) =>
    a.localeCompare(b, 'id')
  )
})

const totalKategoriUnik = computed(() => {
  const kategoriSet = new Set(
    barangList.value.map((item) => item.kategori.trim()).filter(Boolean)
  )
  return kategoriSet.size
})

// --- COMPUTED: GRAFIK BATANG STOK PER KATEGORI (CSS MURNI - BONUS) ---
const statistikKategori = computed(() => {
  const kelompok = barangList.value.reduce((acc, item) => {
    const kat = item.kategori.trim() || 'Lainnya'
    if (!acc[kat]) {
      acc[kat] = 0
    }
    acc[kat] += Number(item.jumlah_stok || 0)
    return acc
  }, {})

  const entries = Object.entries(kelompok).map(([kategori, totalStok]) => ({
    kategori,
    totalStok
  }))

  entries.sort((a, b) => b.totalStok - a.totalStok)
  const maxStok = Math.max(...entries.map((e) => e.totalStok), 1)

  return entries.map((e) => ({
    ...e,
    persen: Math.round((e.totalStok / maxStok) * 100)
  }))
})

// --- COMPUTED: FILTER PENCARIAN & SORTING ---
const filteredAndSortedBarang = computed(() => {
  const keyword = searchQuery.value.trim().toLowerCase()

  const hasilFilter = barangList.value.filter((item) => {
    if (!keyword) return true
    return (
      item.nama.toLowerCase().includes(keyword) ||
      item.kategori.toLowerCase().includes(keyword)
    )
  })

  return [...hasilFilter].sort((a, b) => {
    if (sortOrder.value === 'asc') {
      return a.nama.localeCompare(b.nama, 'id', { sensitivity: 'base' })
    }
    if (sortOrder.value === 'desc') {
      return b.nama.localeCompare(a.nama, 'id', { sensitivity: 'base' })
    }
    if (sortOrder.value === 'stok-asc') {
      return a.jumlah_stok - b.jumlah_stok
    }
    if (sortOrder.value === 'stok-desc') {
      return b.jumlah_stok - a.jumlah_stok
    }
    if (sortOrder.value === 'id-asc') {
      return a.id - b.id
    }
    if (sortOrder.value === 'id-desc') {
      return b.id - a.id
    }
    return 0
  })
})

// Penentuan badge status stok berdasarkan ambang batas (threshold)
function getStatusStok(stok) {
  if (stok === 0) {
    return { label: 'Habis', kelas: 'badge-habis' }
  }
  if (stok >= 1 && stok <= 10) {
    return { label: 'Menipis', kelas: 'badge-menipis' }
  }
  return { label: 'Aman', kelas: 'badge-aman' }
}

// Reset form
function resetForm() {
  editingId.value = null
  formError.value = ''
  form.value = {
    nama: '',
    kategori: '',
    jumlah_stok: 0,
    lokasi_gudang: ''
  }
}

// Mulai mode edit barang (PUT - Bonus)
function mulaiEdit(item) {
  editingId.value = item.id
  formError.value = ''
  form.value = {
    nama: item.nama,
    kategori: item.kategori,
    jumlah_stok: item.jumlah_stok,
    lokasi_gudang: item.lokasi_gudang
  }
  if (formSectionRef.value) {
    formSectionRef.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

// Simpan barang baru (POST) atau simpan perubahan (PUT)
async function handleSubmit() {
  formError.value = ''

  if (
    !form.value.nama.trim() ||
    !form.value.kategori.trim() ||
    !form.value.lokasi_gudang.trim()
  ) {
    formError.value = 'Nama barang, kategori, dan lokasi gudang wajib diisi.'
    return
  }

  const stokAngka = Number(form.value.jumlah_stok)
  if (!Number.isInteger(stokAngka) || stokAngka < 0) {
    formError.value = 'Jumlah stok harus berupa angka bulat 0 atau lebih.'
    return
  }

  const payload = {
    nama: form.value.nama.trim(),
    kategori: form.value.kategori.trim(),
    jumlah_stok: stokAngka,
    lokasi_gudang: form.value.lokasi_gudang.trim()
  }

  isSubmitting.value = true
  try {
    const isEdit = editingId.value !== null
    const url = isEdit ? `${API_URL}/${editingId.value}` : API_URL
    const method = isEdit ? 'PUT' : 'POST'

    const response = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}))
      throw new Error(errData.detail || 'Gagal menyimpan data barang.')
    }

    const savedItem = await response.json()

    if (isEdit) {
      const idx = barangList.value.findIndex((b) => b.id === editingId.value)
      if (idx !== -1) {
        barangList.value[idx] = savedItem
      }
      showNotif(`Data "${savedItem.nama}" berhasil diperbarui.`)
    } else {
      barangList.value.push(savedItem)
      showNotif(`Barang "${savedItem.nama}" berhasil ditambahkan.`)
    }

    resetForm()
  } catch (err) {
    formError.value = err.message || 'Terjadi kesalahan saat mengirim data ke server.'
  } finally {
    isSubmitting.value = false
  }
}

// Hapus barang berdasarkan ID (DELETE)
async function hapusBarang(item) {
  const konfirmasi = window.confirm(
    `Yakin ingin menghapus "${item.nama}" dari daftar inventaris?`
  )
  if (!konfirmasi) return

  try {
    const response = await fetch(`${API_URL}/${item.id}`, {
      method: 'DELETE'
    })

    if (!response.ok) {
      throw new Error('Gagal menghapus barang dari server.')
    }

    barangList.value = barangList.value.filter((b) => b.id !== item.id)
    if (editingId.value === item.id) {
      resetForm()
    }
    showNotif(`Barang "${item.nama}" telah dihapus.`)
  } catch (err) {
    alert(err.message || 'Tidak dapat menghapus barang.')
  }
}
</script>

<template>
  <div class="dashboard-wrapper">
    <!-- HEADER -->
    <header class="top-header">
      <div class="header-content">
        <div>
          <span class="subtitle-tag">UTS Web Application Development • Soal B</span>
          <h1>Dashboard Inventaris Gudang</h1>
        </div>
        <button class="btn-refresh" @click="fetchBarang" :disabled="isLoading">
          {{ isLoading ? 'Memuat...' : '↻ Muat Ulang Data' }}
        </button>
      </div>
    </header>

    <main class="main-container">
      <!-- NOTIFIKASI SUKSES -->
      <div v-if="notifMessage" class="toast-notif" role="status">
        {{ notifMessage }}
      </div>

      <!-- 4 TILE RINGKASAN STATISTIK -->
      <section class="summary-grid" aria-label="Ringkasan Inventaris">
        <article class="stat-card">
          <span class="stat-label">Total Jenis Barang</span>
          <strong class="stat-value">{{ totalJenisBarang }}</strong>
          <span class="stat-hint">Item terdaftar di gudang</span>
        </article>

        <article class="stat-card stat-warning">
          <span class="stat-label">Stok Menipis & Habis</span>
          <strong class="stat-value">{{ totalPerluPerhatian }}</strong>
          <span class="stat-hint">
            {{ jumlahStokHabis }} habis • {{ jumlahStokMenipis }} menipis (≤ 10)
          </span>
        </article>

      <div class="stat-card">
        <span class="stat-label">Jumlah Kategori</span>
        <strong class="stat-value">{{ totalKategoriUnik }}</strong>
        <span class="stat-sub">Kelompok klasifikasi barang</span>
      </div>

        <article class="stat-card stat-primary">
          <span class="stat-label">Total Unit Stok</span>
          <strong class="stat-value">{{ totalUnitStok }}</strong>
          <span class="stat-hint">Akumulasi seluruh unit fisik</span>
        </article>
      </section>

      <!-- KONTEN UTAMA: FORM & GRAFIK (KIRI) + DAFTAR INVENTARIS (KANAN) -->
      <div class="content-layout">
        <aside class="side-column">
          <!-- FORM TAMBAH / EDIT BARANG -->
          <section ref="formSectionRef" class="panel-card">
            <div class="panel-header">
              <h2>{{ editingId !== null ? 'Edit Data Barang' : 'Tambah Barang Baru' }}</h2>
              <span v-if="editingId !== null" class="edit-pill">ID #{{ editingId }}</span>
            </div>

            <form @submit.prevent="handleSubmit" class="inventory-form">
              <div class="form-group">
                <label for="nama">Nama Barang *</label>
                <input
                  id="nama"
                  v-model="form.nama"
                  type="text"
                  placeholder="Contoh: Monitor LG 24 Inch"
                  required
                />
              </div>

              <div class="form-group">
                <label for="kategori">Kategori *</label>
                <input
                  id="kategori"
                  v-model="form.kategori"
                  type="text"
                  list="kategori-saran"
                  placeholder="Contoh: Elektronik, ATK, Jaringan"
                  required
                />
                <datalist id="kategori-saran">
                  <option value="Elektronik" />
                  <option value="Aksesoris Komputer" />
                  <option value="Jaringan" />
                  <option value="Peralatan Kantor" />
                  <option value="ATK" />
                  <option value="Furnitur" />
                </datalist>
              </div>

              <div class="form-row-2">
                <div class="form-group">
                  <label for="stok">Jumlah Stok *</label>
                  <input
                    id="stok"
                    v-model.number="form.jumlah_stok"
                    type="number"
                    min="0"
                    step="1"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="lokasi">Lokasi Gudang *</label>
                  <input
                    id="lokasi"
                    v-model="form.lokasi_gudang"
                    type="text"
                    list="lokasi-saran"
                    placeholder="Pilih atau ketik lokasi"
                    required
                  />
                  <datalist id="lokasi-saran">
                    <option v-for="lok in daftarLokasiUnik" :key="lok" :value="lok" />
                  </datalist>
                </div>
              </div>

              <p v-if="formError" class="form-error">{{ formError }}</p>

              <div class="form-actions">
                <button type="submit" class="btn-primary" :disabled="isSubmitting">
                  {{
                    isSubmitting
                      ? 'Menyimpan...'
                      : editingId !== null
                      ? 'Simpan Perubahan'
                      : '+ Tambah Barang'
                  }}
                </button>
                <button
                  v-if="editingId !== null"
                  type="button"
                  class="btn-secondary"
                  @click="resetForm"
                >
                  Batal
                </button>
              </div>
            </form>
          </section>

          <!-- GRAFIK BATANG CSS MURNI (FITUR BONUS) -->
          <section class="panel-card" v-if="statistikKategori.length > 0">
            <div class="panel-header">
              <h2>Distribusi Stok per Kategori</h2>
            </div>
            <div class="chart-list">
              <div
                v-for="bar in statistikKategori"
                :key="bar.kategori"
                class="chart-item"
              >
                <div class="chart-meta">
                  <span class="chart-cat">{{ bar.kategori }}</span>
                  <span class="chart-num">{{ bar.totalStok }} unit</span>
                </div>
                <div class="chart-track">
                  <div
                    class="chart-fill"
                    :style="{ width: bar.persen + '%' }"
                  ></div>
                </div>
              </div>
            </div>
          </section>
        </aside>

        <!-- PANEL DAFTAR BARANG -->
        <section class="panel-card list-column">
          <div class="list-toolbar">
            <div>
              <h2>Daftar Barang Inventaris</h2>
              <p class="toolbar-sub">
                Menampilkan {{ filteredAndSortedBarang.length }} dari
                {{ barangList.length }} barang
              </p>
            </div>

            <div class="controls-group">
              <input
                v-model="searchQuery"
                type="search"
                class="search-input"
                placeholder="Cari nama atau kategori..."
                aria-label="Cari nama atau kategori barang"
              />
              <select
                v-model="sortOrder"
                class="sort-select"
                aria-label="Urutkan daftar barang"
              >
                <option value="asc">Urutkan: Nama A – Z</option>
                <option value="desc">Urutkan: Nama Z – A</option>
                <option value="stok-asc">Urutkan: Stok Terendah</option>
                <option value="stok-desc">Urutkan: Stok Tertinggi</option>
                <option value="id-asc">Urutkan: ID Terlama</option>
                <option value="id-desc">Urutkan: ID Terbaru</option>
              </select>
            </div>
          </div>

          <!-- KETERANGAN AMBANG BATAS STATUS -->
          <div class="legend-bar">
            <span>Status Stok:</span>
            <span class="badge badge-aman">Aman (> 10)</span>
            <span class="badge badge-menipis">Menipis (1–10)</span>
            <span class="badge badge-habis">Habis (0)</span>
          </div>

          <!-- STATUS 1: LOADING -->
          <div v-if="isLoading" class="state-box">
            <div class="spinner"></div>
            <p>Sedang mengambil data inventaris dari server...</p>
          </div>

          <!-- STATUS 2: ERROR -->
          <div v-else-if="errorMessage" class="state-box state-error">
            <p>{{ errorMessage }}</p>
            <button class="btn-primary" @click="fetchBarang">Coba Hubungkan Ulang</button>
          </div>

          <!-- STATUS 3: KOSONG / TIDAK DITEMUKAN -->
          <div v-else-if="filteredAndSortedBarang.length === 0" class="state-box">
            <p v-if="searchQuery">
              Tidak ada barang yang cocok dengan kata kunci "<strong>{{ searchQuery }}</strong>".
            </p>
            <p v-else>Belum ada data barang di inventaris.</p>
            <button v-if="searchQuery" class="btn-secondary" @click="searchQuery = ''">
              Reset Pencarian
            </button>
          </div>

          <!-- STATUS 4: BERHASIL (TABEL DESKTOP/TABLET + KARTU MOBILE) -->
          <div v-else class="table-responsive">
            <table class="inventory-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Nama Barang</th>
                  <th>Kategori</th>
                  <th>Stok</th>
                  <th>Status</th>
                  <th>Lokasi Gudang</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in filteredAndSortedBarang" :key="item.id">
                  <td data-label="ID" class="col-id">{{ item.id }}</td>
                  <td data-label="Nama Barang" class="col-nama">{{ item.nama }}</td>
                  <td data-label="Kategori">
                    <span class="cat-chip">{{ item.kategori }}</span>
                  </td>
                  <td data-label="Jumlah Stok" class="col-stok">
                    <strong>{{ item.jumlah_stok }}</strong> unit
                  </td>
                  <td data-label="Status">
                    <span :class="['badge', getStatusStok(item.jumlah_stok).kelas]">
                      {{ getStatusStok(item.jumlah_stok).label }}
                    </span>
                  </td>
                  <td data-label="Lokasi Gudang">{{ item.lokasi_gudang }}</td>
                  <td data-label="Aksi" class="col-aksi">
                    <button
                      type="button"
                      class="btn-edit"
                      @click="mulaiEdit(item)"
                      title="Edit barang atau stok"
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      class="btn-delete"
                      @click="hapusBarang(item)"
                      title="Hapus barang"
                    >
                      Hapus
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </main>
  </div>
</template>

<style scoped>
.dashboard-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.top-header {
  background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
  color: #ffffff;
  padding: 1.25rem 1.5rem;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.15);
}

.header-content {
  max-width: 1280px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.subtitle-tag {
  display: inline-block;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #93c5fd;
  margin-bottom: 0.2rem;
}

.top-header h1 {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 700;
}

.btn-refresh {
  background: rgba(255, 255, 255, 0.14);
  color: #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.3);
  padding: 0.55rem 1rem;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-refresh:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.25);
}

.main-container {
  max-width: 1280px;
  width: 100%;
  margin: 0 auto;
  padding: 1.5rem;
  flex: 1;
}

.toast-notif {
  background-color: #ecfdf5;
  border: 1px solid #10b981;
  color: #065f46;
  padding: 0.75rem 1rem;
  border-radius: 8px;
  margin-bottom: 1.25rem;
  font-weight: 600;
}

/* 4 TILE RINGKASAN: DESKTOP >= 1024px */
.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.stat-card {
  background: #ffffff;
  border-radius: 12px;
  padding: 1.15rem 1.25rem;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.stat-card.stat-warning {
  border-left: 4px solid #f59e0b;
}

.stat-card.stat-primary {
  border-left: 4px solid #2563eb;
}

.stat-label {
  font-size: 0.85rem;
  color: #64748b;
  font-weight: 600;
}

.stat-value {
  font-size: 1.85rem;
  color: #0f172a;
  line-height: 1.2;
}

.stat-hint {
  font-size: 0.78rem;
  color: #64748b;
}

/* LAYOUT DUA KOLOM: DESKTOP >= 1024px */
.content-layout {
  display: grid;
  grid-template-columns: 350px 1fr;
  gap: 1.5rem;
  align-items: start;
}

.side-column {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.panel-card {
  background: #ffffff;
  border-radius: 12px;
  padding: 1.25rem;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.panel-header h2,
.list-toolbar h2 {
  margin: 0;
  font-size: 1.1rem;
  color: #0f172a;
}

.edit-pill {
  background: #fef3c7;
  color: #92400e;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 0.2rem 0.55rem;
  border-radius: 999px;
}

/* FORM */
.inventory-form {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.form-group label {
  font-size: 0.84rem;
  font-weight: 600;
  color: #334155;
}

.form-group input,
.search-input,
.sort-select {
  width: 220px;
  padding: 0.55rem 0.75rem;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  font-size: 0.92rem;
  color: #0f172a;
  background: #ffffff;
}

.form-group input:focus,
.search-input:focus,
.sort-select:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
}

.form-row-2 {
  display: grid;
  grid-template-columns: 1fr 1.3fr;
  gap: 0.75rem;
}

.form-error {
  margin: 0;
  color: #dc2626;
  font-size: 0.84rem;
  font-weight: 600;
}

.form-actions {
  display: flex;
  gap: 0.6rem;
  margin-top: 0.25rem;
}

.btn-primary {
  flex: 1;
  background: #2563eb;
  color: #ffffff;
  border: none;
  padding: 0.65rem 1rem;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}

.btn-primary:hover:not(:disabled) {
  background: #1d4ed8;
}

.btn-secondary {
  background: #e2e8f0;
  color: #334155;
  border: none;
  padding: 0.65rem 1rem;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}

.btn-secondary:hover {
  background: #cbd5e1;
}

/* GRAFIK CSS MURNI */
.chart-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.chart-meta {
  display: flex;
  justify-content: space-between;
  font-size: 0.84rem;
  margin-bottom: 0.25rem;
}

.chart-cat {
  font-weight: 600;
  color: #334155;
}

.chart-num {
  color: #64748b;
  font-weight: 600;
}

.chart-track {
  width: 100%;
  height: 10px;
  background: #e2e8f0;
  border-radius: 999px;
  overflow: hidden;
}

.chart-fill {
  height: 100%;
  background: linear-gradient(90deg, #2563eb, #3b82f6);
  border-radius: 999px;
  transition: width 0.35s ease;
}

/* TOOLBAR & TABEL DAFTAR BARANG */
.list-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 0.85rem;
}

.toolbar-sub {
  margin: 0.15rem 0 0;
  font-size: 0.83rem;
  color: #64748b;
}

.controls-group {
  display: flex;
  gap: 0.65rem;
  flex-wrap: wrap;
}

.search-input {
  width: 230px;
}

.sort-select {
  width: 195px;
}

.legend-bar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
  font-size: 0.8rem;
  color: #64748b;
  padding-bottom: 0.85rem;
  margin-bottom: 0.85rem;
  border-bottom: 1px solid #e2e8f0;
}

/* BADGE STATUS STOK */
.badge {
  display: inline-block;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-size: 0.76rem;
  font-weight: 700;
  white-space: nowrap;
}

.badge-aman {
  background: #dcfce7;
  color: #166534;
}

.badge-menipis {
  background: #fef3c7;
  color: #92400e;
}

.badge-habis {
  background: #fee2e2;
  color: #991b1b;
}

.cat-chip {
  display: inline-block;
  background: #f1f5f9;
  color: #334155;
  padding: 0.2rem 0.55rem;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 600;
}

/* STATE LOADING / ERROR / EMPTY */
.state-box {
  text-align: center;
  padding: 2.5rem 1rem;
  color: #475569;
}

.state-error {
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 10px;
  color: #991b1b;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #cbd5e1;
  border-top-color: #2563eb;
  border-radius: 50%;
  margin: 0 auto 0.75rem;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* TABEL DESKTOP & TABLET */
.inventory-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.inventory-table th {
  text-align: left;
  padding: 0.7rem 0.65rem;
  background: #f8fafc;
  color: #475569;
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  border-bottom: 2px solid #e2e8f0;
}

.inventory-table td {
  padding: 0.75rem 0.65rem;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: middle;
}

.inventory-table tbody tr:hover {
  background: #f8fafc;
}

.col-id {
  color: #64748b;
  font-weight: 600;
}

.col-nama {
  font-weight: 600;
  color: #0f172a;
}

.col-aksi {
  display: flex;
  gap: 0.4rem;
}

.btn-edit,
.btn-delete {
  border: none;
  padding: 0.35rem 0.65rem;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
}

.btn-edit {
  background: #eff6ff;
  color: #1d4ed8;
}

.btn-edit:hover {
  background: #dbeafe;
}

.btn-delete {
  background: #fef2f2;
  color: #dc2626;
}

.btn-delete:hover {
  background: #fee2e2;
}

/* =========================================================
   RESPONSIVE: TABLET (768px - 1023px)
   ========================================================= */
@media (max-width: 1023px) {
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .content-layout {
    grid-template-columns: 1fr;
  }

  .side-column {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
  }
}

/* =========================================================
   RESPONSIVE: MOBILE (< 768px, termasuk 375px tanpa scroll horizontal)
   ========================================================= */
@media (max-width: 767px) {
  .main-container {
    padding: 1rem;
  }

  .top-header h1 {
    font-size: 1.25rem;
  }

  .summary-grid {
    grid-template-columns: 1fr;
  }

  .side-column {
    grid-template-columns: 1fr;
  }

  .form-row-2 {
    grid-template-columns: 1fr;
  }

  .controls-group,
  .search-input,
  .sort-select {
    width: 100%;
  }

  /* Ubah baris tabel menjadi kartu rapi di layar HP */
  .inventory-table thead {
    display: none;
  }

  .inventory-table,
  .inventory-table tbody,
  .inventory-table tr,
  .inventory-table td {
    display: block;
    width: 100%;
  }

  .inventory-table tr {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 0.75rem;
    margin-bottom: 0.75rem;
    background: #ffffff;
  }

  .inventory-table td {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.35rem 0;
    border-bottom: 1px dashed #f1f5f9;
    text-align: right;
    gap: 0.75rem;
  }

  .inventory-table td:last-child {
    border-bottom: none;
    padding-top: 0.6rem;
    justify-content: flex-end;
  }

  .inventory-table td::before {
    content: attr(data-label);
    font-weight: 600;
    font-size: 0.8rem;
    color: #64748b;
    text-align: left;
  }
}
</style>