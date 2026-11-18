import json
import os

from storage.base_storage import BaseStorage
from storage.exceptions import StorageError, FormatFileError


class JsonStorage(BaseStorage):
    def simpan(self, nama_file, data):
        try:
            with open(self._path(nama_file), "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except (TypeError, ValueError) as e:
            raise StorageError(f"Data tidak bisa diubah ke JSON: {e}") from e
        except OSError as e:
            raise StorageError(f"Gagal menyimpan '{nama_file}': {e}") from e

    def baca(self, nama_file, default=None):
        """Jika file belum ada, buat file berisi `default` lalu kembalikan `default`."""
        if default is None:
            default = {}

        path_file = self._path(nama_file)
        if not os.path.exists(path_file):
            self.simpan(nama_file, default)
            return default

        try:
            with open(path_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise FormatFileError(f"JSON '{nama_file}' rusak di baris {e.lineno}: {e.msg}") from e
        except OSError as e:
            raise StorageError(f"Gagal membaca '{nama_file}': {e}") from e