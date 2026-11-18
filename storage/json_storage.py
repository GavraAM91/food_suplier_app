import json

from storage.base_storage import BaseStorage
from storage.execptions import StorageError, FormatFileError, FileTidakDitemukanError

class JSONStorage(BaseStorage):
    def simpan(self, nama_file, data):
        try:
            with open(self._path(nama_file), "w", encoding="utf-") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            
        except (TypeError, ValueError) as e:
            raise StorageError(f"Data tidak bisa diubah ke format JSON : {e}") from e
        except OSError as e:
            raise StorageError(f"Gagal simpan file : {e}") from e

    def baca(self, nama_file):
        try:
            with open(self._path(nama_file), "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError as e:
            raise FileTidakDitemukanError(f"File '{nama_file}' tidak ditemukan") from e
        except json.JSONDecodeError as e:
            raise FormatFileError(f"JSON '{nama_file}' rusak di baris {e.lineno}: {e.msg}") from e
        except OSError as e:
            raise StorageError(f"Gagal membaca '{nama_file}': {e}") from e