from models import Gudang, BarangMentah, BarangJadi
from repositories import InventarisRepository
from services import InventarisService, LaporanService

# -- ON DEVELOPT
def run():
    repo = InventarisRepository()
    gudang = Gudang("G0001", "Gudang Jaya Makmur")
    repo.tambah_gudang(gudang)

    service = InventarisService(repo)
    