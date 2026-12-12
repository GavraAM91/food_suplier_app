# validasi email
def validasi_email(email):
    if not email or not isinstance(email, str):
        raise ValueError("Email tidak boleh kosong")
    if len(email) < 5:
        raise ValueError("Format email tidak valid")
    if "@" not in email:
        raise ValueError("Format email tidak valid, harus mengandung '@'")
    bagian = email.split("@")
    if len(bagian) != 2 or not bagian[0] or "." not in bagian[1]:
        raise ValueError("Format email tidak valid")
    return True


# validasi password
def validasi_password(password):
    if not password or not isinstance(password, str):
        raise ValueError("Password tidak boleh kosong")
    if len(password) < 6:
        raise ValueError("Password minimal 6 karakter")
    return True


# validasi nama pengguna
def validasi_nama_pengguna(nama):
    if not nama or not str(nama).strip():
        raise ValueError("Nama pengguna tidak valid")
    if len(str(nama).strip()) < 3:
        raise ValueError("Nama pengguna minimal 3 karakter")
    return True
