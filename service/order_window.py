from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton
from service.db import DBService
from view.order_window_ui import Ui_order_window


class OrdersWindowService(QWidget, Ui_order_window):
    def __init__(self, user=None):
        super().__init__()
        self.setupUi(self)
        self.user = user

        self.orders_list = DBService().get_orders()

        if self.orders_list:
            self.display_products(self.orders_list)


    def display_products(self, orders_list):
        if self.scrollArea.widget():
            self.scrollArea.widget().deleteLater()

        self.scrollAreaWidgetContents = QWidget()
        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.products_layout = QVBoxLayout()
        self.scrollAreaWidgetContents.setLayout(self.products_layout)

        for order in orders_list:
            product_widget = QWidget()
            product_layout = QHBoxLayout()
            product_widget.setLayout(product_layout)
            self.products_layout.addWidget(product_widget)

            product_info_l = QLabel(
                f"<b>{order.article}</b><br>"
                f"Статус: {order.status}<br>"
                f"Адрес: {order.address}<br>"
                f"Дата заказа: {order.data_order}<br>"
            )
            product_info_l.setStyleSheet("border: 1px solid black")
            product_info_l.setWordWrap(True)
            product_info_l.setFont(self.font())
            product_info_l.setFixedHeight(100)
            product_layout.addWidget(product_info_l)

            order_data = QLabel(f"Доставка:<br>{order.data_delivery}")
            order_data.setStyleSheet("border: 1px solid black")
            order_data.setWordWrap(True)
            order_data.setFont(self.font())
            order_data.setFixedHeight(100)
            product_layout.addWidget(order_data)
            delete_btn = QPushButton("delete")
            delete_btn.setStyleSheet("background-color: #ff4d4d")
            delete_btn.clicked.connect(lambda checked, o=order: self.delete_order(o))
            product_layout.addWidget(delete_btn)

    def delete_order(self, order):
        ok = DBService().delete_order(order.id)
        if ok:
            self.orders_list.remove(order)
            self.display_products(self.orders_list)

    # Полное обновление списка на экране после изменений
    def reload_orders(self):
        self.orders_list = DBService().get_orders()
        self.display_products(self.orders_list)





