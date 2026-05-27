import pymysql
from data.user import User
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QMessageBox
from data.product import Product
from data.order import Order


class DBService:
    def __init__(self):
        self.conn = None
        try:
            self.conn = pymysql.connect(host='localhost', user='root', database='kv02')
        except Exception as e:
            QMessageBox.warning(None, "Ошибка", f"Ошибка подключения к бд: {e}")


    def get_user_info(self,login, password):
        if not self.conn:
            return None
        with self.conn.cursor() as cur:
            cur.execute("""SELECT u.id_user, u.last_name, u.first_name, u.patronymic, u.id_role, r.name
                FROM users u
                JOIN user_role r ON r.id_role = u.id_role
                WHERE u.login = %s AND u.password = %s""", (login, password))
            result = cur.fetchone()
            if result:
                return User(*result)
            QMessageBox.warning(None, "Ошибка", "Ошибка неправельный логин или пароль")
            return None

    def get_products(self):
        if not self.conn:
            return []
        with self.conn.cursor() as cur:
            cur.execute("""select p.id_product, p.article, p.id_category, c.name,
                       p.id_producer, pr.name, p.price, p.discount, p.photo
                FROM products p
                JOIN category c ON c.id_category = p.id_category
                JOIN producer pr ON pr.id_producer = p.id_producer""")
            result = cur.fetchall()
            products_list = []
            for product in result:
                photo_pixmap = QPixmap(f"data/{product[8]}") if product[8] else None
                products_list.append(Product(*product[:8], photo_pixmap))
            return products_list

    def get_orders(self):
        if not self.conn:
            return []
        with self.conn.cursor() as cur:
            cur.execute(
                """select o.id, o.article, o.client, o.product, o.status, o.address, o.data_order, o.data_delivery from orders o""")
            result = cur.fetchall()
            orders_list = []
            for order in result:
                orders_list.append(Order(*order))
            return orders_list



    def delete_product(self, product_id):
        if not self.conn:
            return False
        with self.conn.cursor() as cur:
            cur.execute("""delete from products where id_product =%s""", product_id)
            self.conn.commit()
            return True


    def delete_order(self, order_id):
        if not self.conn:
            return False
        with self.conn.cursor() as cur:
            cur.execute("""delete from orders where id =%s""", order_id)
            self.conn.commit()
            return True


    def add_product(self, article, id_category, id_producer, name, description, price, type_, area, address, status, discount, photo):
        if not self.conn:
            return False
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO products
                    (article, id_category, id_producer, name, description, price, type, area, address, status, discount, photo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (article, id_category, id_producer, name, description, price, type_, area, address, status, discount, photo))
            self.conn.commit()
            return True

    def add_order(self, article, client_id, product_id, status, address, date_order, date_delivery):
        """Добавляет новый заказ в базу данных"""
        if not self.conn:
            return False
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO orders (article, client, product, status, address, data_order, data_delivery)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (article, client_id, product_id, status, address, date_order, date_delivery))
                self.conn.commit()
                return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка БД", f"Не удалось добавить заказ: {e}")
            return False

    def update_order(self, order_id, client_id, product_id, date_order, date_delivery):
        """Обновляет существующий заказ по его ID"""
        if not self.conn:
            return False
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    UPDATE orders 
                    SET client=%s, product=%s, data_order=%s, data_delivery=%s
                    WHERE id=%s
                """, (client_id, product_id, date_order, date_delivery, order_id))
                self.conn.commit()
                return True
        except Exception as e:
            QMessageBox.warning(None, "Ошибка БД", f"Не удалось обновить заказ: {e}")
            return False

