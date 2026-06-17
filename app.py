import streamlit as st

class QueuePengiriman:
    def __init__(self):
        # Menggunakan session state agar data antrian bertahan saat aplikasi di-refresh
        if "antrian" not in st.session_state:
            st.session_state.antrian = []
        if "counter" not in st.session_state:
            st.session_state.counter = 0

    def hitung_ongkir(self, berat):
        ongkir_dasar = 15000
        batas_berat = 5

        if berat > batas_berat:
            kelebihan = berat - batas_berat
            tambahan = kelebihan * 2000
            return ongkir_dasar + tambahan
        else:
            return ongkir_dasar

    def enqueue(self, resi, nama_barang, kategori, berat, penerima, alamat, jenis_layanan):
        ongkir = self.hitung_ongkir(berat)
        st.session_state.counter += 1  # Menaikkan counter urutan kedatangan

        prioritas = {
            "Instan": 1,
            "Sameday": 2,
            "Reguler": 3
        }

        level = prioritas.get(jenis_layanan, 3)

        barang = {
            "resi": resi,
            "nama_barang": nama_barang,
            "kategori": kategori,
            "berat": berat,
            "penerima": penerima,
            "alamat": alamat,
            "ongkir": ongkir,
            "jenis_layanan": jenis_layanan,
            "level": level,
            "urutan": st.session_state.counter
        }

        st.session_state.antrian.append(barang)
        # Diurutkan berdasarkan level prioritas dulu, baru berdasarkan urutan kedatangan
        st.session_state.antrian.sort(key=lambda x: (x["level"], x["urutan"]))

    def dequeue(self):
        if len(st.session_state.antrian) == 0:
            return None
        else:
            return st.session_state.antrian.pop(0)


# Inisialisasi Objek Antrian
queue = QueuePengiriman()

# Konfigurasi Halaman Utama Streamlit
st.set_page_config(page_title="Sistem Pengiriman Barang", page_icon="📦", layout="wide")
st.title("📦 Sistem Pengiriman Barang (Priority Queue)")
st.markdown("---")

# Menu Navigasi di Sidebar
menu = st.sidebar.selectbox(
    "Pilih Menu Navigasi",
    ["Tambah Barang", "Proses Pengiriman", "Lihat Antrian"]
)

if menu == "Tambah Barang":
    st.subheader("➕ Input Data Barang Baru")
    
    # Form untuk merapikan input data barang
    with st.form("form_tambah_barang", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            resi = st.text_input("No Resi")
            nama_barang = st.text_input("Nama Barang")
            kategori = st.text_input("Kategori Barang")
        
        with col2:
            berat = st.number_input("Berat Barang (kg)", min_value=1, step=1, value=1)
            penerima = st.text_input("Nama Penerima")
            alamat = st.text_area("Alamat Tujuan", height=68)
            
        jenis_layanan = st.selectbox(
            "Jenis Layanan Pengiriman",
            ["Instan", "Sameday", "Reguler"]
        )
        
        tombol_tambah = st.form_submit_button("Tambah ke Antrian")
        
        if tombol_tambah:
            if resi.strip() == "" or nama_barang.strip() == "" or penerima.strip() == "":
                st.error("Gagal! No Resi, Nama Barang, dan Penerima wajib diisi.")
            else:
                queue.enqueue(resi, nama_barang, kategori, berat, penerima, alamat, jenis_layanan)
                st.success(f"Berhasil! Barang '{nama_barang}' [{jenis_layanan}] masuk ke antrian.")

elif menu == "Proses Pengiriman":
    st.subheader("🚚 Proses Pengiriman Barang Terdepan")
    st.info("Tombol di bawah ini akan memproses barang dengan prioritas layanan tertinggi saat ini.")
    
    if st.button("Kirim Barang", type="primary"):
        barang_dikirim = queue.dequeue()
        
        if barang_dikirim:
            st.balloons()
            st.success(f"### 🎉 BARANG DIKIRIM (Prioritas Tertinggi: {barang_dikirim['jenis_layanan']})")
            
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**No Resi** : {barang_dikirim['resi']}")
                st.write(f"**Nama Barang** : {barang_dikirim['nama_barang']}")
                st.write(f"**Kategori** : {barang_dikirim['kategori']}")
                st.write(f"**Layanan** : `{barang_dikirim['jenis_layanan']}`")
            with col2:
                st.write(f"**Berat** : {barang_dikirim['berat']} kg")
                st.write(f"**Penerima** : {barang_dikirim['penerima']}")
                st.write(f"**Alamat** : {barang_dikirim['alamat']}")
                st.write(f"**Total Ongkir** : **Rp {barang_dikirim['ongkir']:,}**")
        else:
            st.warning("Antrian kosong! Tidak ada barang yang bisa dikirim saat ini.")

elif menu == "Lihat Antrian":
    st.subheader("📋 Daftar Seluruh Antrian Pengiriman")
    
    if len(st.session_state.antrian) == 0:
        st.info("Belum ada barang di dalam daftar antrian.")
    else:
        st.caption("Urutan di bawah sudah otomatis disesuaikan menurut Prioritas Layanan & Waktu Masuk.")
        
        # Menampilkan antrian dalam bentuk kartu (cards) ekspandor
        for idx, barang in enumerate(st.session_state.antrian, start=1):
            with st.expander(f"#{idx} - {barang['nama_barang']} [{barang['jenis_layanan']}]"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**No Resi:** {barang['resi']}")
                    st.write(f"**Kategori:** {barang['kategori']}")
                    st.write(f"**Berat:** {barang['berat']} kg")
                with col2:
                    st.write(f"**Penerima:** {barang['penerima']}")
                    st.write(f"**Alamat:** {barang['alamat']}")
                    st.write(f"**Total Ongkir:** Rp {barang['ongkir']:,}") coba yang akhir