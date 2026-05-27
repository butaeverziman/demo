from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton
from service.db import DBService
from view.products_window_ui import Ui_ProductsWindow
from PyQt6.QtGui import QPixmap


class ProductsWindowService(QWidget, Ui_ProductsWindow):
    def __init__(self, user=None):
        super().__init__()
        self.setupUi(self)

        self.user = user
        self.products_list = DBService().get_products()

        if self.products_list:
            self.display_product(self.products_list)

        producers = {p.producer_name for p in self.products_list}
        self.comboBox.addItem("Все производители", 0)
        for producer in sorted(producers):
            self.comboBox.addItem(producer, producer)

        self.comboBox_2.addItem("Без сортировки", 0)
        self.comboBox_2.addItem("Цена по возрастанию", 1)
        self.comboBox_2.addItem("Цена по убыванию", 2)

        self.comboBox.currentIndexChanged.connect(lambda: self.filter())
        self.comboBox_2.currentIndexChanged.connect(lambda: self.filter())
        self.lineEdit.textChanged.connect(lambda: self.filter())
        self.pushButton.clicked.connect(lambda: self.open_auth_window())
        self.pushButton_3.clicked.connect(lambda: self.open_order_window())

        if not self.user or self.user.id_role not in (1, 2):
            self.comboBox.hide()
            self.comboBox_2.hide()
            self.lineEdit.hide()

        if not self.user or self.user.id_role !=1:
            self.pushButton_2.hide()
            self.pushButton_3.hide()


    def display_product(self, products_list):
        self.scrollAreaWidgetContents.deleteLater()
        self.scrollAreaWidgetContents = QWidget()
        self.scrollArea.setWidget(self.scrollAreaWidgetContents)
        self.product_layout = QVBoxLayout()
        self.scrollAreaWidgetContents.setLayout(self.product_layout)

        for product in products_list:
            product_widget = QWidget()
            product_layout = QHBoxLayout()
            product_widget.setLayout(product_layout)
            self.product_layout.addWidget(product_widget)


            product_photo_l = QLabel()
            product_photo_l.setFixedSize(200, 200)
            product_photo_l.setStyleSheet("border: 1px solid black")
            photo = product.photo if product.photo else QPixmap("image.png")
            product_photo_l.setPixmap(photo.scaled(product_photo_l.size()))
            product_layout.addWidget(product_photo_l)

            if product.discount > 0:
                disc_price = round(product.price * (1 - product.discount / 100), 2)
                price_text = f"<s style='color: red'>{product.price}</s> {disc_price}"
            else:
                price_text = str(product.price)

                # Product info
            product_info_l = QLabel(
                f"<b>{product.article}</b> | {product.category_name} <br>"
                f"{product.producer_name} <br>"
                f"{price_text} <br>")
            product_info_l.setStyleSheet("border: 1px solid black")
            product_info_l.setFixedHeight(200)
            product_info_l.setWordWrap(True)
            product_layout.addWidget(product_info_l)

            if product.discount >= 15:
                product_widget.setStyleSheet("background-color: #2E8B57")

            discounted_price = QLabel(f"{product.discount} % <br>")
            discounted_price.setStyleSheet("border: 1px solid black")
            discounted_price.setFixedHeight(200)
            discounted_price.setFont(self.font())
            discounted_price.setWordWrap(True)
            product_layout.addWidget(discounted_price)

            if self.user and self.user.id_role == 1:
                delete_btn = QPushButton("удалить")
                delete_btn.setStyleSheet("background-color: #ff4d4d")
                delete_btn.clicked.connect(lambda checked, p=product: self.delete_product(p))
                product_layout.addWidget(delete_btn)

    def filter(self):
        filter_option = self.comboBox.currentData()
        sorted_option = self.comboBox_2.currentData()
        search_words = self.lineEdit.text().strip().lower().split()


        filtered_product = self.products_list

        if filter_option !=0:
            filtered_product = [p for p in filtered_product if p.producer_name == filter_option]
        if sorted_option !=0:
            filtered_product = sorted(filtered_product, key=lambda p: p.price, reverse=(sorted_option == 2))
        if search_words:
            filtered_product = [p for p in filtered_product if all(word in f"{p.article} {p.category_name} "
            f"{p.producer_name}".lower() for word in search_words)]

        self.display_product(filtered_product)

    def delete_product(self, product):
        ok = DBService().delete_product(product.id)
        if ok:
            self.products_list.remove(product)
            self.display_product(self.products_list)

    def open_auth_window(self):
        from service.auth_window_service import  AuthWindowService
        self.auth_window = AuthWindowService()
        self.auth_window.show()
        self.close()

    def open_order_window(self):
        from service.order_window import OrdersWindowService
        self.order_window = OrdersWindowService()
        self.order_window.show()