
# from models.pesanan import Pesanan
# from repositories.inventaris_repository import InventarisRepository
# from repositories.order_repository import OrderRepository
# from utils.validasi_pesanan import validasi_jumlah_pesanan
# from datetime import datetime
from storage.database import Database
# from gui.seller.bridge import => ambil dari bridge ternyata

class panggilbang():
    def harga_up_100():
        with Database.transaction() as (_, cursor):
            cursor.execute(
                """
                SELECT order_id, order_code, customer_id,
                        status, total_amount, shipping_address, ordered_at
                FROM orders
                WHERE total_amount > 100000
                """,
            )
            existing = cursor.fetchone()

        return existing

# jalankan
pb = panggilbang()
print(pb)