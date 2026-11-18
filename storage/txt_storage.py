import os

from storage.base_storage import BaseStorage
from storage.exceptions import StorageError, FormatFileError


class TxtStorage(BaseStorage):
    def simpan(self, nama_file, daftar_baris):
        try:
            with open(self._path(nama_file), "w", encoding="utf-8") as f:
                for baris in daftar_baris:
                    f.write(f"{baris}\n")
        except OSError as e:
            raise StorageError(f"Gagal menyimpan '{nama_file}': {e}") from e

    def baca(self, nama_file):
        path_file = self._path(nama_file)

        # jika file belum ada, buat file kosong lalu kembalikan list kosong
        if not os.path.exists(path_file):
            self.simpan(nama_file, [])
            return []

        try:
            with open(path_file, "r", encoding="utf-8") as f:
                return [line.rstrip("\n") for line in f]
        except UnicodeDecodeError as e:
            raise FormatFileError(f"'{nama_file}' bukan file teks UTF-8 yang valid") from e
        except OSError as e:
            raise StorageError(f"Gagal membaca '{nama_file}': {e}") from e