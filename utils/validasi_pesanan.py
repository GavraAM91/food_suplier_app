# VALIDASI PESANAN

# validasi jumlah
def validasi_jumlah_pesanan(jumlah_pesanan):
    if not isinstance(jumlah_pesanan, int) or isinstance(jumlah_pesanan, bool):
        raise ValueError("Jumlah dipesan harus bilangan bulat")
    if jumlah_pesanan <= 0:
        raise ValueError("Jumlah dipesan lebih dari 0")
    return True

# validasi saldo
def validasi_saldo(saldo_pengguna):
    pass
    
# validasi stok
def validasi_stok(stok):
    pass
    
# validasi item kosong
def validasi_item_kosong(item_kosong):
    pass