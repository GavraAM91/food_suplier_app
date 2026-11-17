# class handling error

class StorageError(Exception):
    """Error umum saat membaca & Menulis"""

    
class FileTidakDitemukanError(StorageError):
    """Error File Tidak Ditemukan """


class FormatFileError(StorageError):
    """Format file salah"""