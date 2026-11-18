from storage.base_storage import BaseStorage
from storage.execptions import FileTidakDitemukanError, FormatFileError, StorageError

class TXTStorage(BaseStorage):
    def simpan_file(self, nama_file, daftar_baris):
        try:
            with open(self._path(nama_file), "w", encoding="utf-8") as file:
                for baris in daftar_baris:
                    file.write(f"{baris}\n")
        except OSError as e:
            raise StorageError(f"gagal menyimpan {nama_file} : {e} ") from e

    def baca_file(self, nama_file):
        try:
            with open(self._path(nama_file), "r", encoding="utf=") as file:
                isi_file = file.read(nama_file)
            print(f"Isi {nama_file } : {isi_file}")

        except FileNotFoundError as e:
            print(f"[ERROR] file {nama_file}, tidak ditemukan!")
        except UnicodeDecodeError as e :
            print(f"[ERROR] file {nama_file}, Tidak memiliki UTF-8 Valid")
        except OSError as e:
            print(f"[ERROR] file {nama_file}, Gagal Dibaca!")