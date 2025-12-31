import json
import os
import datetime

PRODUCTS_FILE = "products.json"
USERS_FILE = "users.json"
PURCHASE_HISTORY_FILE = "purchase_history.json"

class User:
    def __init__(self, username, password, role="user"):
        self._username = username
        self._password = password
        self._role = role

    def check_password(self, password):
        return self._password == password

    def get_username(self):
        return self._username

    def get_role(self):
        return self._role

    def set_password(self, new_password):
        self._password = new_password

    def __str__(self):
        return f"Имя пользователя: {self._username}, Роль: {self._role}"


class Admin(User):
    def __init__(self, username, password):
        super().__init__(username, password, role="admin")


class Product:
    def __init__(self, product_id, name, price, stock, description):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock
        self.description = description

    def __str__(self):
        return f"ID: {self.product_id}, Название: {self.name}, Цена: {self.price}, Кол-во: {self.stock}"


class Inventory:
    def __init__(self, products_file=PRODUCTS_FILE):
        self._products = self._load_products(products_file)
        self._products_file = products_file

    def _load_products(self, products_file):
        if os.path.exists(products_file):
            with open(products_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return [Product(p["id"], p["name"], p["price"], p["stock"], p["description"]) for p in data]
        return []

    def _save_products(self):
        data = [{"id": p.product_id, "name": p.name, "price": p.price, "stock": p.stock, "description": p.description} for p in self._products]
        with open(self._products_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add_product(self, name, price, stock, description):
        product_id = self._generate_product_id()
        new_product = Product(product_id, name, price, stock, description)
        self._products.append(new_product)
        self._save_products()
        return new_product

    def _generate_product_id(self):
        if not self._products:
            return 1
        return max(p.product_id for p in self._products) + 1

    def delete_product(self, product_id):
        self._products = [p for p in self._products if p.product_id != product_id]
        self._save_products()

    def update_product(self, product_id, name=None, price=None, stock=None, description=None):
        product = self.get_product_by_id(product_id)
        if product:
            if name:
                product.name = name
            if price:
                product.price = price
            if stock:
                product.stock = stock
            if description:
                product.description = description
            self._save_products()
        return product

    def get_product_by_id(self, product_id):
        for product in self._products:
            if product.product_id == product_id:
                return product
        return None

    def filter_products(self, criteria=None):
        if criteria is None:
            return self._products[:]

        filtered_products = []
        for product in self._products:
            if criteria in product.name.lower() or criteria in product.description.lower():
                filtered_products.append(product)
        return filtered_products

    def show_products(self):
        print("-" * 68)
        print("{:<6} {:<15} {:<10} {:<12} {:<20}".format("Номер", "Название", "Цена", "Количество", "Описание"))
        print("-" * 68)
        for product in self._products:
            print("{:<6} {:<15} {:<10} {:<12} {:<20}".format(product.product_id, product.name, product.price, product.stock, product.description[:20]))
        print("-" * 68)


class ShoppingCart:
    def __init__(self):
        self._items = {}

    def add_item(self, product, quantity):
        if product.product_id not in self._items:
            self._items[product.product_id] = 0
        self._items[product.product_id] += quantity
        product.stock -= quantity

    def get_items(self):
        return self._items.copy()

    def clear(self):
        self._items = {}


class PurchaseHistory:
    def __init__(self, purchase_history_file=PURCHASE_HISTORY_FILE, inventory=None):
        self._purchase_history_file = purchase_history_file
        self._purchases = self._load_purchases(purchase_history_file)
        self._inventory = inventory

    def _load_purchases(self, purchase_history_file):
        if os.path.exists(purchase_history_file):
            with open(purchase_history_file, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    return data
                except json.JSONDecodeError:
                    return {}
        return {}

    def _save_purchases(self):
        with open(self._purchase_history_file, "w", encoding="utf-8") as f:
            json.dump(self._purchases, f, indent=4, ensure_ascii=False)

    def add_purchase(self, username, cart):
        items = cart.get_items()
        if username not in self._purchases:
            self._purchases[username] = []
        purchase_items = []
        total_cost = 0

        for product_id, quantity in items.items():
            product = self._inventory.get_product_by_id(product_id)
            if product:
                cost = product.price * quantity
                purchase_items.append({"product_name": product.name, "quantity": quantity, "cost": cost})
                total_cost += cost
            else:
                print(f"Ошибка: товар с ID {product_id} не найден.")

        self._purchases[username].append({"date": datetime.date.today().isoformat(), "items": purchase_items, "total_cost": total_cost})
        self._save_purchases()
        cart.clear()

    def view_history(self, username):
        if username not in self._purchases or not self._purchases[username]:
            print("\nИстория покупок отсутствует.")
            return

        purchase_number = 1
        for purchase in self._purchases[username]:
            print(f"\nПокупка №{purchase_number} (Дата: {purchase['date']})")
            print("-" * 25)
            total_cost = 0
            for item in purchase["items"]:
                print(f"- {item['product_name']} x{item['quantity']} = {item['cost']} р.")
                total_cost += item['cost']
            print("-" * 25)
            print(f"Сумма: {total_cost} рублей")
            purchase_number += 1


class UserManager:
    def __init__(self, users_file=USERS_FILE):
        self._users = self._load_users(users_file)
        self._users_file = users_file
        self._carts = {}

    def _load_users(self, users_file):
        loaded_users = {}
        if os.path.exists(users_file):
            with open(users_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                for username, user_data in data.items():
                    if user_data["role"] == "admin":
                        loaded_users[username] = Admin(username, user_data["password"])
                    else:
                        loaded_users[username] = User(username, user_data["password"])
        return loaded_users

    def _save_users(self):
        data = {}
        for username, user in self._users.items():
            data[username] = {"password": user._password, "role": user.get_role()}
        with open(self._users_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add_user(self, username, password, role="user"):
        if username in self._users:
            return False
        if role == "admin":
            new_user = Admin(username, password)
        else:
            new_user = User(username, password)
        self._users[username] = new_user
        self._save_users()
        return True

    def delete_user(self, username):
        if username in self._users and username != "admin":
            del self._users[username]
            self._save_users()
            return True
        return False

    def update_password(self, username, new_password):
        user = self.get_user(username)
        if user:
            user.set_password(new_password)
            self._save_users()
            return True
        return False

    def get_user(self, username):
        return self._users.get(username)

    def check_credentials(self, username, password):
        user = self.get_user(username)
        if user and user.check_password(password):
            return user
        return None

    def show_users(self):
        for username, user in self._users.items():
            print(user)

    def get_cart(self, username):
        if username not in self._carts:
            self._carts[username] = ShoppingCart()
        return self._carts[username]