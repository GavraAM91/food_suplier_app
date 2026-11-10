class Pesanan:
    def __init__(self, id_pesanan, customer):
        self.id_pesanan = id_pesanan
        self.customer = customer  
        self.items = []  

    def tambah_item(self, item_pesanan):
        self.items.append(item_pesanan)

    def total_harga(self):
        return sum(item.subtotal() for item in self.items)

    def __repr__(self):
        return f"Pesanan(id={self.id_pesanan}, customer={self.customer.nama}, total={self.total_harga():,.0f})"