class Order:
    def __init__(self, id, article, client, product, status, address,data_order, data_delivery):
        self.id = id
        self.article = article
        self.client = client
        self.product = product
        self.status = status
        self.address = address
        self.data_order = data_order
        self.data_delivery = data_delivery
