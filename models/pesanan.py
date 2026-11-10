from datetime import datetime

class Pesanan():
    def __init__(self, id_barang, id_user):
        self.id_barang = id_barang
        self.id_user = id_user
        self.items = []

    def tambah_item(self, item_pesanan):
        self.items.append(item_pesanan)

    def total_harga(self):
        return sum(item.subtotal() for item in self.items)

    def __repr__(self):
        return f"Pesanan(id={self.id_pesanan}, customer={self.customer.nama}, total={self.total_harga():,.0f})"

    