import os

class BaseStorage():
    def __init__(self, folder_data="data"):
        self.folder_data = folder_data
        os.makedirs(self.folder_data, exist_ok=True)

    def _path(self, nama_file):
        return os.path.join(self.folder_data, nama_file)