import streamlit as st
import json
import os
from datetime import datetime

# ==========================================================
#  DATA AWAL (JIKA FILE JSON BELUM ADA)
# ==========================================================
data_awal = {
    "kamar": [
        {"id": 1, "tipe": "standard", "nomor": "101", "harga": 300000, "status": "Tersedia"},
        {"id": 2, "tipe": "standard", "nomor": "102", "harga": 300000, "status": "Tersedia"},
        {"id": 3, "tipe": "standard", "nomor": "103", "harga": 300000, "status": "Tersedia"},
        {"id": 4, "tipe": "standard", "nomor": "104", "harga": 300000, "status": "Tersedia"},
        {"id": 5, "tipe": "deluxe", "nomor": "201", "harga": 500000, "status": "Tersedia"},
        {"id": 6, "tipe": "deluxe", "nomor": "202", "harga": 500000, "status": "Tersedia"},
        {"id": 7, "tipe": "deluxe", "nomor": "203", "harga": 500000, "status": "Tersedia"},
        {"id": 8, "tipe": "deluxe", "nomor": "204", "harga": 500000, "status": "Tersedia"},
        {"id": 9, "tipe": "suite", "nomor": "301", "harga": 800000, "status": "Tersedia"},
        {"id": 10, "tipe": "suite", "nomor": "302", "harga": 800000, "status": "Tersedia"},
        {"id": 11, "tipe": "suite", "nomor": "303", "harga": 800000, "status": "Tersedia"},
        {"id": 12, "tipe": "suite", "nomor": "304", "harga": 800000, "status": "Tersedia"},
    ],
    "fasilitas_kamar": {
        "standard": ["AC", "WiFi", "TV", "Kamar Mandi Dalam"],
        "deluxe": ["AC", "WiFi", "TV", "Mini Bar"],
        "suite": ["AC", "WiFi", "TV", "Bathtub", "Living Room"]
    },
    "users": [
        {"username": "admin", "password": "admin", "nik": "", "wa": "", "alamat": "", "role": "admin"}
    ],
    "kupon": {
        "promo10": 10,
        "diskon20": 20,
        "promo5": 5,
        "bigsale": 40,
        "weekend": 15
    },
    "reservasi_list": []
}

# ==========================================================
#  FUNGSI BANTUAN DATABASE
# ==========================================================
def simpan_database(data, filename="database.json"):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)

def muat_database(filename="database.json"):
    if os.path.exists(filename):
        with open(filename, "r") as file:
            return json.load(file)
    else:
        st.info("File JSON tidak ditemukan. Menggunakan data awal...")
        simpan_database(data_awal, filename)
        return data_awal

# Muat database
database = muat_database()
kamar = database["kamar"]
fasilitas_kamar = database["fasilitas_kamar"]
users = database["users"]
kupon = database["kupon"]
reservasi_list = database["reservasi_list"]

# ==========================================================
#  FUNGSI UPDATE STATUS KAMAR OTOMATIS
# ==========================================================
def update_status_kamar_otomatis():
    """Update status kamar berdasarkan tanggal check-out"""
    sekarang = datetime.now()
    perubahan_dibuat = False
    
    for reservasi in reservasi_list:
        try:
            if reservasi.get("status_reservasi") == "Selesai":
                continue
                
            # Parse tanggal check-out dari reservasi
            checkout_date = datetime.strptime(reservasi["checkout"], "%d-%m-%Y")
            
            # Jika sudah melewati tanggal check-out
            if sekarang.date() > checkout_date.date():
                for k in kamar:
                    if k["nomor"] == reservasi["kamar_nomor"]:
                        if k["status"] == "Tidak Tersedia":
                            k["status"] = "Tersedia"
                            reservasi["status_reservasi"] = "Selesai"
                            perubahan_dibuat = True
                            break
        except Exception as e:
            continue
    
    if perubahan_dibuat:
        simpan_database(database)

# ==========================================================
#  FUNGSI VALIDASI
# ==========================================================
def valid_wa(wa):
    return wa.isdigit() and len(wa) in (11, 12) and wa.startswith("08")

def validasi_alamat(alamat):
    # 1. Validasi alamat tidak kosong
    if not alamat:
        return False, "Alamat tidak boleh kosong!"
    
    # 2. Validasi alamat mengandung huruf
    jumlah_huruf = 0
    for karakter in alamat:
        if karakter.isalpha():
            jumlah_huruf += 1
    
    if jumlah_huruf < 3:
        return False, "Alamat harus mengandung huruf (bukan hanya angka atau simbol)!"
    return True, "Alamat valid!"

# ==========================================================
#  FUNGSI-FUNGSI UTAMA
# ==========================================================
def detail_kamar():
    st.subheader("📋 Detail Kamar") 
    tipe_pilihan = st.selectbox(
        "Pilih Tipe Kamar:",
        ["standard", "deluxe", "suite"],
        format_func=lambda x: x.capitalize()
    )
    
    tersedia = []
    for k in kamar:
        if k["tipe"] == tipe_pilihan and k["status"] == "Tersedia":
            tersedia.append(k)
    
    if tersedia:
        daftar_nomor = []
        for k in tersedia:
            daftar_nomor.append(k["nomor"])
        daftar_nomor_str = ", ".join(daftar_nomor)
        
        harga = tersedia[0]["harga"]
        
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Tipe Kamar:** {tipe_pilihan.capitalize()}")
            st.info(f"**Nomor Kamar Tersedia:** {daftar_nomor_str}")
            st.info(f"**Harga:** Rp{harga:,}/malam")
        
        with col2:
            st.write("**Fasilitas:**")
            for fasilitas in fasilitas_kamar[tipe_pilihan]:
                st.write(f"✓ {fasilitas}")
    else:
        st.warning(f"Tidak ada kamar {tipe_pilihan} yang tersedia saat ini.")

def reservasi_kamar(username):
    st.subheader("📅 Reservasi Kamar")

    tipe_tersedia_set = set()
    for k in kamar:
        if k["status"] == "Tersedia":
            tipe_tersedia_set.add(k["tipe"])
    
    if not tipe_tersedia_set:
        st.error("Maaf, semua kamar penuh!")
        return
    
    tipe_tersedia_list = list(tipe_tersedia_set)
    tipe_cari = st.selectbox(
        "Pilih Tipe Kamar:",
        tipe_tersedia_list,
        format_func=lambda x: x.capitalize()
    )

    kamar_tersedia = []
    for k in kamar:
        if k["tipe"] == tipe_cari and k["status"] == "Tersedia":
            kamar_tersedia.append(k)
    
    if not kamar_tersedia:
        st.error(f"Tidak ada kamar {tipe_cari} tersedia.")
        return
    
    st.write("**Kamar Tersedia:**")
    for k in kamar_tersedia:
        st.write(f"- Kamar {k['nomor']} | Harga: Rp{k['harga']:,}/malam")
    
    nomor_kamar_list = []
    for k in kamar_tersedia:
        nomor_kamar_list.append(k["nomor"])
    
    nomor_pilihan = st.selectbox(
        "Pilih Nomor Kamar:",
        nomor_kamar_list
    )
    
    # Temukan kamar yang dipilih
    kamar_pilih = None
    for k in kamar_tersedia:
        if k["nomor"] == nomor_pilihan:
            kamar_pilih = k
            break
    
    col1, col2 = st.columns(2)
    with col1:
        checkin = st.date_input("Check-in Date", datetime.now())
    with col2:
        checkout = st.date_input("Check-out Date", datetime.now())
    
    if checkout <= checkin:
        st.error("Check-out harus setelah tanggal check-in!")
        return
    
    lama = (checkout - checkin).days
    total = lama * kamar_pilih["harga"]
    
    st.info(f"**Lama menginap:** {lama} malam")
    st.info(f"**Total sementara:** Rp{total:,}")
    
    metode = st.selectbox(
        "Metode Pembayaran:",
        ["Tunai", "Transfer", "QRIS", "Lainnya"]
    )
    
    st.write("**Kupon Diskon (Opsional)**")
    kode = st.text_input("Masukkan kode kupon (kosong jika tidak pakai):", 
                        key="kupon_input").lower()
    
    diskon = 0
    potongan = 0
    total_akhir = total
    kupon_valid = False
    
    # Proses kupon jika diisi
    if kode:
        if kode == "":
            st.info("Tidak menggunakan kupon.")
        elif kode in kupon:
            diskon = kupon[kode]
            potongan = total * (diskon / 100)
            total_akhir = total - potongan
            kupon_valid = True
            
            # Tampilkan info kupon berhasil
            st.success(f"✅ Kupon '{kode}' berhasil digunakan!")
            
            # Tampilkan rincian diskon
            col_diskon1, col_diskon2, col_diskon3 = st.columns(3)
            with col_diskon1:
                st.metric("Diskon", f"{diskon}%")
            with col_diskon2:
                st.metric("Potongan", f"Rp{potongan:,}")
            with col_diskon3:
                st.metric("Total Akhir", f"Rp{total_akhir:,}")
        else:
            st.error("❌ Kupon tidak valid!")
    
    # Tampilkan rincian akhir jika ada diskon
    if kupon_valid:
        st.divider()
        st.write("**Rincian Harga:**")
        col_rinci1, col_rinci2 = st.columns(2)
        with col_rinci1:
            st.write(f"Subtotal: Rp{total:,}")
            st.write(f"Diskon {diskon}%: -Rp{potongan:,}")
        with col_rinci2:
            st.write(f"**Total Bayar: Rp{total_akhir:,}**")
    
    if st.button("💳 Konfirmasi Reservasi", type="primary"):
        if not metode:
            st.error("Silakan pilih metode pembayaran!")
            return
        
        if kode and kode != "" and not kupon_valid:
            st.error("Kupon tidak valid! Silakan periksa kembali kode kupon.")
            return
        
        if kupon_valid:
            del kupon[kode]
        
        # Generate kode reservasi
        kode_res = f"RV{len(reservasi_list) + 1:03d}"
        
        # Tambahkan reservasi
        reservasi_list.append({
            "kode": kode_res,
            "username": username,
            "kamar_nomor": kamar_pilih["nomor"],
            "tipe": kamar_pilih["tipe"],
            "checkin": checkin.strftime("%d-%m-%Y"),
            "checkout": checkout.strftime("%d-%m-%Y"),
            "lama": lama,
            "total": total_akhir,
            "metode": metode,
            "diskon": diskon,
            "potongan": potongan,
            "tanggal": datetime.now().strftime("%d-%m-%Y %H:%M"),
            "status_reservasi": "Aktif"
        })
        
        # Update status kamar
        kamar_pilih["status"] = "Tidak Tersedia"
        simpan_database(database)
        
        st.success("✅ RESERVASI BERHASIL!")
        st.divider()
        
        # Header struk
        st.markdown("<h3 style='text-align: center;'>STRUK RESERVASI HOTEL</h3>", 
                   unsafe_allow_html=True)
        st.markdown(f"<p style='text-align: center;'>Kode Reservasi: <strong>{kode_res}</strong></p>", 
                   unsafe_allow_html=True)
        st.divider()
        
        # Tampilkan dalam 2 kolom seperti struk
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**INFORMASI RESERVASI**")
            st.write(f"**Nama Tamu:** {username}")
            st.write(f"**Kamar:** {kamar_pilih['nomor']} ({kamar_pilih['tipe'].capitalize()})")
            st.write(f"**Check-in:** {checkin.strftime('%d-%m-%Y')}")
            st.write(f"**Check-out:** {checkout.strftime('%d-%m-%Y')}")
            st.write(f"**Lama Menginap:** {lama} malam")
            st.write(f"**Metode Bayar:** {metode}")
        
        with col2:
            st.write("**RINCIAN PEMBAYARAN**")
            st.write(f"Harga per malam: Rp{kamar_pilih['harga']:,}")
            st.write(f"Subtotal ({lama} malam): Rp{total:,}")
            
            if diskon > 0:
                st.write(f"Diskon {diskon}%: -Rp{potongan:,}")
                st.divider()
                st.markdown(f"<h4>TOTAL BAYAR: Rp{total_akhir:,}</h4>", 
                           unsafe_allow_html=True)
            else:
                st.divider()
                st.markdown(f"<h4>TOTAL BAYAR: Rp{total_akhir:,}</h4>", 
                           unsafe_allow_html=True)
        
        st.divider()
        st.markdown("<p style='text-align: center; color: gray;'>Terima kasih atas reservasi Anda!</p>", 
                   unsafe_allow_html=True)
      
        if st.button("🔄 Buat Reservasi Baru", use_container_width=True):
            st.rerun()

def lihat_reservasi_saya(username):
    st.subheader("📋 Reservasi Saya")
    
    # Mengganti list comprehension dengan loop
    reservasi_saya = []
    for r in reservasi_list:
        if r["username"] == username:
            reservasi_saya.append(r)
    
    if not reservasi_saya:
        st.info("Belum ada reservasi.")
        return
    
    for r in reservasi_saya:
        # Tentukan status untuk ditampilkan
        status_tampil = r.get("status_reservasi", "Aktif")
        
        with st.expander(f"Reservasi {r['kode']} - Kamar {r['kamar_nomor']} ({status_tampil})"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Kode Reservasi:** {r['kode']}")
                st.write(f"**Kamar:** {r['kamar_nomor']} ({r['tipe'].capitalize()})")
                st.write(f"**Check-in:** {r['checkin']}")
                st.write(f"**Check-out:** {r['checkout']}")
            
            with col2:
                st.write(f"**Lama Menginap:** {r['lama']} malam")
                st.write(f"**Total Bayar:** Rp{r['total']:,}")
                st.write(f"**Metode Bayar:** {r['metode']}")
                st.write(f"**Tanggal Pesan:** {r['tanggal']}")
            
            st.info(f"**Status:** {status_tampil}")

def lihat_semua_reservasi():
    st.subheader("📊 Semua Reservasi")
    
    if not reservasi_list:
        st.info("Belum ada reservasi.")
        return
    
    # Filter berdasarkan status
    status_filter = st.selectbox(
        "Filter berdasarkan status:",
        ["Semua", "Aktif", "Selesai"]
    )
    
    # Filter reservasi
    filtered_reservasi = reservasi_list
    if status_filter != "Semua":
        filtered_reservasi = []
        for r in reservasi_list:
            status_aktual = r.get("status_reservasi", "Aktif")
            if status_aktual == status_filter:
                filtered_reservasi.append(r)
    
    for r in filtered_reservasi:
        status_tampil = r.get("status_reservasi", "Aktif")
        status_color = "🟢" if status_tampil == "Aktif" else "⚫"
        
        with st.expander(f"{status_color} {r['username']} - {r['kode']} - Kamar {r['kamar_nomor']} ({status_tampil})"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Nama:** {r['username']}")
                st.write(f"**Kode Reservasi:** {r['kode']}")
                st.write(f"**Kamar:** {r['kamar_nomor']} ({r['tipe'].capitalize()})")
                st.write(f"**Check-in:** {r['checkin']}")
            
            with col2:
                st.write(f"**Check-out:** {r['checkout']}")
                st.write(f"**Lama Menginap:** {r['lama']} malam")
                st.write(f"**Total Bayar:** Rp{r['total']:,}")
                st.write(f"**Metode Bayar:** {r['metode']}")
                st.write(f"**Tanggal Pesan:** {r['tanggal']}")
            
            # Tampilkan status dengan warna yang sesuai
            if status_tampil == "Aktif":
                st.success(f"**Status:** {status_tampil}")
            else:
                st.info(f"**Status:** {status_tampil}")

def lihat_kamar_admin():
    st.subheader("🏨 Daftar Semua Kamar")
    
    tipe_set = set()
    for k in kamar:
        tipe_set.add(k["tipe"])
    tipe_list = ["Semua"] + sorted(list(tipe_set))
    
    # Filter berdasarkan tipe
    tipe_filter = st.selectbox(
        "Filter berdasarkan tipe:",
        tipe_list
    )
    
    # Filter kamar
    if tipe_filter == "Semua":
        filtered_kamar = kamar
    else:
        filtered_kamar = []
        for k in kamar:
            if k["tipe"] == tipe_filter:
                filtered_kamar.append(k)
    
    for k in filtered_kamar:
        col1, col2, col3, col4 = st.columns([2, 2, 3, 2])
        with col1:
            st.write(f"**Kamar {k['nomor']}**")
        with col2:
            st.write(k["tipe"].capitalize())
        with col3:
            st.write(f"Rp{k['harga']:,}")
        with col4:
            status_color = "🟢" if k["status"] == "Tersedia" else "🔴"
            st.write(f"{status_color} {k['status']}")

def edit_kamar():
    st.subheader("✏️ Edit Kamar")
    
    tab1, tab2 = st.tabs(["Edit Berdasarkan Tipe", "Edit Status per Nomor"])
    
    with tab1:
        st.write("**Edit Harga dan Fasilitas Berdasarkan Tipe**")
        
        tipe_cari = st.selectbox(
            "Pilih Tipe Kamar:",
            ["standard", "deluxe", "suite"],
            key="edit_tipe",
            format_func=lambda x: x.capitalize()
        )
        
        # Temukan kamar pertama dengan tipe ini
        kamar_tipe = None
        for k in kamar:
            if k["tipe"] == tipe_cari:
                kamar_tipe = k
                break
        
        if kamar_tipe:
            col1, col2 = st.columns(2)
            
            with col1:
                harga_baru = st.number_input(
                    f"Harga Baru (saat ini: Rp{kamar_tipe['harga']:,})",
                    min_value=0,
                    value=kamar_tipe["harga"],
                    step=50000,
                    key="harga_baru"
                )
            
            with col2:
                st.write("**Fasilitas Saat Ini:**")
                for f in fasilitas_kamar[tipe_cari]:
                    st.write(f"- {f}")
            
            # Edit fasilitas
            st.write("**Edit Fasilitas:**")
            col3, col4 = st.columns(2)
            
            with col3:
                tambah_fasilitas = st.text_input("Tambah Fasilitas Baru")
                if st.button("➕ Tambah Fasilitas") and tambah_fasilitas:
                    if tambah_fasilitas not in fasilitas_kamar[tipe_cari]:
                        fasilitas_kamar[tipe_cari].append(tambah_fasilitas)
                        st.success(f"Fasilitas '{tambah_fasilitas}' ditambahkan!")
            
            with col4:
                if fasilitas_kamar[tipe_cari]:
                    hapus_fasilitas = st.selectbox(
                        "Pilih Fasilitas untuk Dihapus",
                        [""] + fasilitas_kamar[tipe_cari]
                    )
                    if st.button("🗑️ Hapus Fasilitas") and hapus_fasilitas:
                        fasilitas_kamar[tipe_cari].remove(hapus_fasilitas)
                        st.success(f"Fasilitas '{hapus_fasilitas}' dihapus!")
            
            # Tombol update
            if st.button("💾 Update Tipe Kamar", type="primary"):
                # Update harga semua kamar dengan tipe ini
                for k in kamar:
                    if k["tipe"] == tipe_cari:
                        k["harga"] = harga_baru
                
                simpan_database(database)
                st.success("Tipe kamar berhasil diperbarui!")
    
    with tab2:
        st.write("**Edit Status Kamar Berdasarkan Nomor**")
        
        # Pilih tipe dulu
        tipe_cari2 = st.selectbox(
            "Pilih Tipe Kamar:",
            ["standard", "deluxe", "suite"],
            key="edit_tipe2",
            format_func=lambda x: x.capitalize()
        )
        
        # Filter kamar berdasarkan tipe
        kamar_tipe_list = []
        for k in kamar:
            if k["tipe"] == tipe_cari2:
                kamar_tipe_list.append(k)
        
        if kamar_tipe_list:
            # Buat list nomor kamar
            nomor_list = []
            for k in kamar_tipe_list:
                nomor_list.append(k["nomor"])
            
            nomor_kamar = st.selectbox(
                "Pilih Nomor Kamar:",
                nomor_list
            )
            
            # Temukan kamar yang dipilih
            kamar_edit = None
            for k in kamar_tipe_list:
                if k["nomor"] == nomor_kamar:
                    kamar_edit = k
                    break
            
            # Edit status
            status_baru = st.radio(
                "Status Kamar:",
                ["Tersedia", "Tidak Tersedia"],
                index=0 if kamar_edit["status"] == "Tersedia" else 1
            )
            
            if st.button("🔄 Update Status Kamar", type="primary"):
                kamar_edit["status"] = status_baru
                simpan_database(database)
                st.success(f"Status kamar {nomor_kamar} diperbarui menjadi '{status_baru}'!")
        else:
            st.warning("Tidak ada kamar untuk tipe ini.")

# ==========================================================
#  FUNGSI MANAJEMEN TAMU (ADMIN)
# ==========================================================
def tambah_tamu():
    st.subheader("👤 Tambah Tamu Baru")

    with st.form("form_tambah_tamu"):
        username = st.text_input("Username *")
        password = st.text_input("Password *", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            nik = st.text_input("NIK (16 digit) *", max_chars=16)
        with col2:
            wa = st.text_input("No. WA (contoh: 081234567890) *")
        
        alamat = st.text_area("Alamat Lengkap *", 
                            placeholder="Contoh: Jl. Ahmad Yani No.5, Kec. Beji, Kota Depok",
                            height=100)
        
        submitted = st.form_submit_button("➕ Tambah Tamu", type="primary")
        
        if submitted:
            # Validasi
            errors = []
            
            if not username:
                errors.append("Username wajib diisi")
            
            if not password:
                errors.append("Password wajib diisi")
            
            if not nik or not nik.isdigit() or len(nik) != 16:
                errors.append("NIK harus 16 digit angka")
            else:
                # Cek NIK sudah terdaftar
                nik_terdaftar = False
                for u in users:
                    if u["nik"] == nik:
                        nik_terdaftar = True
                        break
                if nik_terdaftar:
                    errors.append("NIK sudah terdaftar! NIK harus unik")
            
            if not wa or not valid_wa(wa):
                errors.append("No. WA tidak valid (harus 11-12 digit dan diawali 08)")
            else:
                # Cek WA sudah terdaftar
                wa_terdaftar = False
                for u in users:
                    if u["wa"] == wa:
                        wa_terdaftar = True
                        break
                if wa_terdaftar:
                    errors.append("No. WA sudah terdaftar! No. WA harus unik")
            
            if not alamat:
                errors.append("Alamat wajib diisi")
            else:
                valid, msg = validasi_alamat(alamat)
                if not valid:
                    errors.append(msg)
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                users.append({
                    "username": username,
                    "password": password,
                    "nik": nik,
                    "wa": wa,
                    "alamat": alamat,
                    "role": "tamu"
                })
                simpan_database(database)
                st.success(f"Tamu '{username}' berhasil ditambahkan!")

def edit_tamu():
    st.subheader("✏️ Edit Data Tamu")
    
    # Pilih tamu
    tamu_list = []
    for u in users:
        if u["role"] == "tamu":
            tamu_list.append(u)
    
    if not tamu_list:
        st.info("Belum ada tamu terdaftar.")
        return
    
    # Buat list username untuk dropdown
    username_list = []
    for u in tamu_list:
        username_list.append(u["username"])
    
    username_pilih = st.selectbox(
        "Pilih Tamu:",
        username_list
    )
    
    # Temukan data tamu
    tamu = None
    for u in tamu_list:
        if u["username"] == username_pilih:
            tamu = u
            break
    
    with st.form("form_edit_tamu"):
        st.write(f"**Mengedit data: {username_pilih}**")
        
        username_baru = st.text_input(
            "Username Baru:",
            value=tamu["username"]
        )
        
        password_baru = st.text_input(
            "Password Baru:",
            value=tamu["password"],
            type="password"
        )
        
        nik_baru = st.text_input(
            "NIK Baru (16 digit):",
            value=tamu["nik"],
            max_chars=16
        )
        
        wa_baru = st.text_input(
            "No. WA Baru:",
            value=tamu["wa"]
        )
        
        alamat_baru = st.text_area(
            "Alamat Baru:",
            value=tamu["alamat"],
            height=100
        )
        
        submitted = st.form_submit_button("💾 Simpan Perubahan", type="primary")
        
        if submitted:
            # Validasi
            errors = []
            
            if not username_baru:
                errors.append("Username wajib diisi")
            
            if not password_baru:
                errors.append("Password wajib diisi")
            
            if not nik_baru or not nik_baru.isdigit() or len(nik_baru) != 16:
                errors.append("NIK harus 16 digit angka")
            else:
                # Cek NIK sudah digunakan oleh tamu lain
                nik_digunakan = False
                for u in users:
                    if u["nik"] == nik_baru and u["nik"] != tamu["nik"]:
                        nik_digunakan = True
                        break
                if nik_digunakan:
                    errors.append("NIK sudah digunakan oleh tamu lain! NIK harus unik")
            
            if not wa_baru or not valid_wa(wa_baru):
                errors.append("No. WA tidak valid (harus 11-12 digit dan diawali 08)")
            else:
                # Cek WA sudah digunakan oleh tamu lain
                wa_digunakan = False
                for u in users:
                    if u["wa"] == wa_baru and u["wa"] != tamu["wa"]:
                        wa_digunakan = True
                        break
                if wa_digunakan:
                    errors.append("No. WA sudah digunakan oleh tamu lain! No. WA harus unik")
            
            if not alamat_baru:
                errors.append("Alamat wajib diisi")
            else:
                # VALIDASI ALAMAT TETAP ADA DI SINI
                valid, msg = validasi_alamat(alamat_baru)
                if not valid:
                    errors.append(msg)
            
            if errors:
                for error in errors:
                    st.error(error)
                return
            
            tamu["username"] = username_baru
            tamu["password"] = password_baru
            tamu["nik"] = nik_baru
            tamu["wa"] = wa_baru
            tamu["alamat"] = alamat_baru
            
            simpan_database(database)
            st.success("Data tamu berhasil diperbarui!")

def hapus_tamu():
    st.subheader("🗑️ Hapus Tamu")
    
    tamu_list = []
    for u in users:
        if u["role"] == "tamu":
            tamu_list.append(u)
    
    if not tamu_list:
        st.info("Belum ada tamu terdaftar.")
        return
    
    # Buat pilihan untuk dropdown
    pilihan_tamu = []
    for u in tamu_list:
        # Cek apakah ada username yang sama
        username_sama = False
        count_username = 0
        for t in tamu_list:
            if t["username"] == u["username"]:
                count_username += 1
        if count_username > 1:
            username_sama = True
        
        if username_sama:
            pilihan_tamu.append(f"{u['username']} (NIK: {u['nik']})")
        else:
            pilihan_tamu.append(f"{u['username']}")
    
    pilihan = st.selectbox(
        "Pilih Tamu yang akan dihapus:",
        pilihan_tamu
    )
    
    # Temukan tamu berdasarkan pilihan
    tamu_dihapus = None
    if "(" in pilihan and ")" in pilihan:
        username_pilihan = pilihan.split(" (NIK: ")[0]
        nik_pilihan = pilihan.split(" (NIK: ")[1].replace(")", "")
        
        for u in users:
            if u["role"] == "tamu" and u["username"] == username_pilihan and u["nik"] == nik_pilihan:
                tamu_dihapus = u
                break
    else:
        username_pilihan = pilihan
        
        for u in users:
            if u["role"] == "tamu" and u["username"] == username_pilihan:
                tamu_dihapus = u
                break
    
    if tamu_dihapus:
        st.warning("### Konfirmasi Penghapusan")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Username:** {tamu_dihapus['username']}")
            st.write(f"**NIK:** {tamu_dihapus['nik']}")
        with col2:
            st.write(f"**No. WA:** {tamu_dihapus['wa']}")
            alamat_display = tamu_dihapus['alamat']
            if len(alamat_display) > 50:
                alamat_display = alamat_display[:50] + "..."
            st.write(f"**Alamat:** {alamat_display}")
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("✅ Ya, Hapus Tamu Ini", type="primary"):
                try:
                    users.remove(tamu_dihapus)
                    database["users"] = users
                    simpan_database(database)
                    
                    st.success(f"✅ Tamu '{tamu_dihapus['username']}' berhasil dihapus!")
                    
                    # Tunggu refresh
                    import time
                    time.sleep(1.5)
                    st.rerun()
                    
                except ValueError as e:
                    st.error(f"Gagal menghapus tamu: {e}")
        
        with col_btn2:
            if st.button("❌ Batal", type="secondary"):
                st.info("Penghapusan dibatalkan.")
    else:
        st.error("Tamu tidak ditemukan!")

def lihat_semua_tamu():
    st.subheader("📋 Daftar Semua Tamu")
    
    tamu_list = []
    for u in users:
        if u["role"] == "tamu":
            tamu_list.append(u)
    
    if not tamu_list:
        st.info("Belum ada tamu terdaftar.")
        return
    
    for tamu in tamu_list:
        with st.expander(f"👤 {tamu['username']}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Username:** {tamu['username']}")
                st.write(f"**NIK:** {tamu['nik']}")
            with col2:
                st.write(f"**No. WA:** {tamu['wa']}")
                st.write(f"**Alamat:** {tamu['alamat']}")

# ==========================================================
#  FUNGSI LOGIN & REGISTER
# ==========================================================
def login_form():
    st.subheader("🔐 Login")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        
        submitted = st.form_submit_button("Login", type="primary")
        
        if submitted:
            login_sukses = False
            for u in users:
                if u["username"] == username and u["password"] == password:
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = username
                    st.session_state["role"] = u["role"]
                    st.success(f"Login berhasil! Selamat datang {username}")
                    login_sukses = True
                    st.rerun()
            
            if not login_sukses:
                st.error("Username atau password salah!")

def register_form():
    st.subheader("📝 Register Tamu Baru")
    
    with st.form("register_form"):
        username = st.text_input("Username *")
        password = st.text_input("Password *", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            nik = st.text_input("NIK (16 digit) *", max_chars=16)
        with col2:
            wa = st.text_input("No. WA (contoh: 081234567890) *")
        
        alamat = st.text_area("Alamat Lengkap *", 
                            placeholder="Contoh: Jl. Ahmad Yani No.5, Kec. Beji, Kota Depok, Jawa Barat",
                            height=100)
        
        submitted = st.form_submit_button("Register", type="primary")
        
        if submitted:
            # Validasi
            errors = []

            if not username:
                errors.append("Username wajib diisi")
            
            if not password:
                errors.append("Password wajib diisi")
            
            if not nik or not nik.isdigit() or len(nik) != 16:
                errors.append("NIK harus 16 digit angka")
            else:
                # Cek NIK sudah terdaftar
                nik_terdaftar = False
                for u in users:
                    if u["nik"] == nik:
                        nik_terdaftar = True
                        break
                if nik_terdaftar:
                    errors.append("NIK sudah terdaftar! NIK harus unik")
  
            if not wa or not valid_wa(wa):
                errors.append("No. WA tidak valid (harus 11-12 digit dan diawali 08)")
            else:
                # Cek WA sudah terdaftar
                wa_terdaftar = False
                for u in users:
                    if u["wa"] == wa:
                        wa_terdaftar = True
                        break
                if wa_terdaftar:
                    errors.append("No. WA sudah terdaftar! No. WA harus unik")
            
            if not alamat:
                errors.append("Alamat wajib diisi")
            else:
                valid, msg = validasi_alamat(alamat)
                if not valid:
                    errors.append(msg)
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                users.append({
                    "username": username,
                    "password": password,
                    "nik": nik,
                    "wa": wa,
                    "alamat": alamat,
                    "role": "tamu"
                })
                simpan_database(database)
                st.success("✅ Registrasi berhasil! Silakan login.")

# ==========================================================
#  APLIKASI STREAMLIT UTAMA
# ==========================================================
def main():
    st.set_page_config(
        page_title="Sistem Reservasi Hotel",
        page_icon="🏨",
        layout="wide"
    )
    
    # Inisialisasi session state
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = None
    if "role" not in st.session_state:
        st.session_state.role = None
    
    # UPDATE STATUS KAMAR OTOMATIS SETIAP KALI APLIKASI DIBUKA
    update_status_kamar_otomatis()
    
    st.title("🏨 Sistem Reservasi Hotel")
    
    # Jika belum login
    if not st.session_state.logged_in:
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            login_form()
        
        with tab2:
            register_form()
    
    # Jika sudah login
    else:
        st.sidebar.title(f"👋 Halo, {st.session_state.username}")
        
        # Tombol logout
        if st.sidebar.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.role = None
            st.rerun()
        
        st.sidebar.divider()
        
        # Menu berdasarkan role
        if st.session_state.role == "admin":
            menu_options = [
                "Dashboard",
                "Lihat Semua Kamar",
                "Detail Kamar",
                "Edit Kamar",
                "Tambah Tamu",
                "Lihat Semua Tamu",
                "Edit Tamu",
                "Hapus Tamu",
                "Lihat Semua Reservasi"
            ]
        else:
            menu_options = [
                "Detail Kamar",
                "Reservasi Kamar",
                "Lihat Reservasi Saya"
            ]
        
        menu_choice = st.sidebar.selectbox("Menu", menu_options)
        
        # Tampilkan konten berdasarkan pilihan menu
        if menu_choice == "Dashboard":
            st.subheader("📊 Dashboard")
            
            # Statistik
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Kamar", len(kamar))
            
            with col2:
                tersedia = 0
                for k in kamar:
                    if k["status"] == "Tersedia":
                        tersedia += 1
                st.metric("Kamar Tersedia", tersedia)
            
            with col3:
                # Hitung reservasi aktif
                reservasi_aktif = 0
                for r in reservasi_list:
                    status_aktual = r.get("status_reservasi", "Aktif")
                    if status_aktual == "Aktif":
                        reservasi_aktif += 1
                st.metric("Reservasi Aktif", reservasi_aktif)
            
            with col4:
                tamu_count = 0
                for u in users:
                    if u["role"] == "tamu":
                        tamu_count += 1
                st.metric("Jumlah Tamu", tamu_count)
            
            st.divider()
            
            # Grafik sederhana ketersediaan kamar
            st.write("**Ketersediaan Kamar per Tipe:**")
            
            tipe_counts = {}
            for tipe in ["standard", "deluxe", "suite"]:
                total = 0
                tersedia = 0
                for k in kamar:
                    if k["tipe"] == tipe:
                        total += 1
                        if k["status"] == "Tersedia":
                            tersedia += 1
                tipe_counts[tipe] = {"total": total, "tersedia": tersedia}
            
            for tipe, counts in tipe_counts.items():
                col1, col2 = st.columns([3, 7])
                with col1:
                    st.write(f"{tipe.capitalize()}:")
                with col2:
                    tersedia_pct = 0
                    if counts["total"] > 0:
                        tersedia_pct = (counts["tersedia"] / counts["total"]) * 100
                    st.progress(tersedia_pct / 100, text=f"{counts['tersedia']}/{counts['total']} tersedia")
            
            # Statistik reservasi
            st.divider()
            st.write("**Statistik Reservasi:**")
            col_res1, col_res2 = st.columns(2)
            with col_res1:
                reservasi_selesai = 0
                for r in reservasi_list:
                    if r.get("status_reservasi") == "Selesai":
                        reservasi_selesai += 1
                st.metric("Reservasi Selesai", reservasi_selesai)
            with col_res2:
                st.metric("Total Reservasi", len(reservasi_list))
        
        elif menu_choice == "Lihat Semua Kamar":
            lihat_kamar_admin()
        elif menu_choice == "Detail Kamar":
            detail_kamar()
        elif menu_choice == "Edit Kamar":
            edit_kamar()
        elif menu_choice == "Tambah Tamu":
            tambah_tamu()
        elif menu_choice == "Lihat Semua Tamu":
            lihat_semua_tamu()
        elif menu_choice == "Edit Tamu":
            edit_tamu()  
        elif menu_choice == "Hapus Tamu":
            hapus_tamu()       
        elif menu_choice == "Lihat Semua Reservasi":
            lihat_semua_reservasi()       
        elif menu_choice == "Reservasi Kamar":
            reservasi_kamar(st.session_state.username) 
        elif menu_choice == "Lihat Reservasi Saya":
            lihat_reservasi_saya(st.session_state.username)

if __name__ == "__main__":
    main()