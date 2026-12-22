# validasi barang 
def validasi_kode(kode):
    if not kode or not isinstance(kode, str):
        raise ValueError("Kode barang tidak boleh kosong")
    if len(kode) < 3:
        raise ValueError("kode barang minimal 3 character")
    return True

# validasi nama barang
def validasi_nama(nama_barang):
    if not nama_barang or not str(nama_barang).strip():
        raise ValueError("nama barang anda tidak valid!")
    return True

# validasi harga
def validasi_harga(harga_barang):
    if not isinstance(harga_barang, (int, float)) or isinstance(harga_barang, bool):
        raise ValueError("harga harus berupa angka")
    if harga_barang <= 0:
        raise ValueError("Harga harus lebih dari 0")
    return True

# validasi stok
def validasi_stok(stok_barang):
    if isinstance(stok_barang, bool):
        raise ValueError("Harus berupa bilangan bulat")
    if isinstance(stok_barang, float) and stok_barang.is_integer():
        stok_barang = int(stok_barang)
    if not isinstance(stok_barang, int):
        raise ValueError("Harus berupa bilangan bulat")
    if stok_barang < 0:
        raise ValueError("Stok barang kurang dari 0")

# validasi satuan
def validasi_satuan(satuan_barang):
    satuan_valid = ["kg", "gram", "liter", "pcs", "pack"]
    
    if satuan_barang not in satuan_valid:
        raise ValueError(f"Satuan tidak valid. Pilih salah satu: {satuan_valid}")
    return True

# validasi input
def validasi_input(kode, nama, harga, stok):
    validasi_harga(harga)
    validasi_kode(kode)
    validasi_nama(nama)
    validasi_stok(stok)
    return True