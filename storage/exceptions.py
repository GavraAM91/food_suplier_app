class StorageError(Exception):
    """Error umum saat membaca/menulis file."""


class FileNotFoundError(StorageError):
    """File yang dibaca tidak ada."""


class FormatFileError(StorageError):
    """Isi file tidak sesuai format (TXT/CSV/JSON rusak atau kolom kurang)."""