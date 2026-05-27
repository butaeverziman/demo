from view.auth_window_ui import Ui_AuthWindow
from PyQt6.QtWidgets import QWidget, QMessageBox
from service.db import DBService

class AuthWindowService(QWidget, Ui_AuthWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.pushButton.clicked.connect(lambda: self.auth())
        self.pushButton_2.clicked.connect(lambda: self.open_products_window())

    def auth(self):
        login = self.lineEdit.text().strip()
        password = self.lineEdit_2.text().strip()

        if not login or not password:
            return QMessageBox.warning(self, "Ошибка", "Не все поля заполнены")

        user = DBService().get_user_info(login, password)
        if user:
            return self.open_products_window(user)
        return None

    def open_products_window(self, user=None):
        from service.products_window_service import ProductsWindowService
        self.window = ProductsWindowService(user)
        self.window.show()
        self.close()