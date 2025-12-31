from models import UserManager, Inventory, PurchaseHistory

# Инициализация объектов
inventory = Inventory()
user_manager = UserManager()
purchase_history = PurchaseHistory(inventory=inventory)

def login():
    while True:
        username = input("Логин: ").strip()
        password = input("Пароль: ").strip()

        user = user_manager.check_credentials(username, password)
        if user:
            return username, user.get_role()
        else:
            print("Неверный логин или пароль.")

def add_product():
    name = input("Название: ").strip()
    while True:
        try:
            price = float(input("Цена: "))
            if price <= 0:
                print("Цена должна быть больше нуля.")
                continue
            break
        except ValueError:
            print("Неверный ввод. Введите число.")

    while True:
        try:
            stock = int(input("Количество: "))
            if stock < 0:
                print("Количество не может быть отрицательным.")
                continue
            break
        except ValueError:
            print("Неверный ввод. Введите целое число.")

    description = input("Описание: ").strip()

    new_product = inventory.add_product(name, price, stock, description)
    print(f"Товар '{new_product.name}' добавлен.")

def delete_product():
    inventory.show_products()
    while True:
        try:
            product_id = int(input("Введите номер товара для удаления: "))
            break
        except ValueError:
            print("Неверный ввод. Введите целое число.")
    if inventory.delete_product(product_id):
        print(f"Товар с номером '{product_id}' удален.")
    else:
        print("Товар не найден.")

def update_product():
    inventory.show_products()
    while True:
        try:
            product_id = int(input("Введите номер товара для обновления: "))
            break
        except ValueError:
            print("Неверный ввод. Введите целое число.")

    product = inventory.get_product_by_id(product_id)
    if not product:
        print("Товар не найден.")
        return

    print("Что хотите обновить? (Оставьте пустым, чтобы пропустить)")
    name = input(f"Название ({product.name}): ").strip()
    price_str = input(f"Цена ({product.price}): ").strip()
    stock_str = input(f"Количество ({product.stock}): ").strip()
    description = input(f"Описание ({product.description}): ").strip()

    try:
        price = float(price_str) if price_str else None
        stock = int(stock_str) if stock_str else None
    except ValueError:
        print("Неверный ввод для цены или количества. Обновление пропущено.")
        return

    updated_product = inventory.update_product(product_id, name, price, stock, description)

    if updated_product:
        print(f"Товар '{updated_product.name}' обновлен.")
    else:
        print("Не удалось обновить товар.")

def filter_products():
    criteria = input("Введите критерий для поиска: ").lower()
    filtered_products = inventory.filter_products(criteria)
    if filtered_products:
        print("-" * 68)
        print("{:<6} {:<15} {:<10} {:<12} {:<20}".format("Номер", "Название", "Цена", "Количество", "Описание"))
        print("-" * 68)
        for product in filtered_products:
            print("{:<6} {:<15} {:<10} {:<12} {:<20}".format(product.product_id, product.name, product.price, product.stock, product.description[:20]))
        print("-" * 68)
    else:
        print("Товары не найдены.")

def add_to_cart(username):
    inventory.show_products()
    shopping_cart = user_manager.get_cart(username)

    while True:
        try:
            product_id = int(input("Введите номер продукта для добавления в корзину: "))
            product = inventory.get_product_by_id(product_id)

            if product is None:
                print("Продукт не найден.")
                continue
            if product.stock <= 0:
                print("Этот товар закончился.")
                continue

            while True:
                try:
                    quantity = int(input(f"Введите количество (доступно: {product.stock}): "))
                    if quantity <= 0:
                        print("Количество должно быть больше нуля!")
                        continue
                    if quantity > product.stock:
                        print("Недостаточно товара на складе.")
                        continue
                    break
                except ValueError:
                    print("Неверный ввод! Пожалуйста, введите целое число.")

            shopping_cart.add_item(product, quantity)
            print(f"Продукт '{product.name}' добавлен в корзину.")
            break

        except ValueError:
            print("Неверный ввод номера продукта! Пожалуйста, введите целое число.")
        except Exception as e:
            print(f"Произошла ошибка: {e}")

def view_cart(username):
    shopping_cart = user_manager.get_cart(username)
    items = shopping_cart.get_items()
    if not items:
        print("-" * 30)
        print("Ваша корзина пуста.")
        print("-" * 30)
        return

    print("-" * 30)
    print("Ваша корзина:")
    print("-" * 30)
    total_cost = 0

    for product_id, quantity in items.items():
        product = inventory.get_product_by_id(product_id)
        if product is None:
            print(f"Продукт с ID {product_id} не найден.")
            continue

        cost = product.price * quantity
        print(f"- {product.name} x{quantity} = {cost} р.")
        total_cost += cost

    print("-" * 30)
    print(f"Итоговая сумма: {total_cost} рублей")
    print("-" * 30)

def checkout(username):
    shopping_cart = user_manager.get_cart(username)
    items = shopping_cart.get_items()
    if not items:
        print("-" * 25)
        print("Ваша корзина пуста.")
        print("-" * 25)
        return

    view_cart(username)
    while True:
        confirmation = input("Подтвердить покупку (д/н)? ").lower().strip()
        if confirmation in ["д", "н"]:
            break
        print("Неверный ввод. Введите 'д' или 'н'.")

    if confirmation == "д":
        purchase_history.add_purchase(username, shopping_cart)
        print("Заказ успешно оформлен!")
    else:
        print("Оформление заказа отменено.")

def view_purchase_history(username):
    purchase_history.view_history(username)

def manage_users():
    print("\n1. Посмотреть всех пользователей")
    print("2. Добавить пользователя")
    print("3. Удалить пользователя")
    print("4. Обновить пароль пользователя")
    print("5. Назад")

    while True:
        try:
            choice = int(input("Выбери цифру (1-5): "))
            if choice not in [1, 2, 3, 4, 5]:
                print("Неверный выбор. Введите число от 1 до 5.")
                continue
            break
        except ValueError:
            print(f"Введите целое число!")

    if choice == 1:
        user_manager.show_users()

    elif choice == 2:
        while True:
            username = input("Логин: ").strip()
            if user_manager.get_user(username):
                print("Пользователь с таким логином уже существует!")
                continue
            if not username:
                print("Логин не может быть пустым!")
                continue
            break

        while True:
            password = input("Пароль: ").strip()
            if not password:
                print("Пароль не может быть пустым!")
                continue
            break

        user_manager.add_user(username, password)
        print(f"Пользователь '{username}' добавлен.")

    elif choice == 3:
        user_manager.show_users()

        while True:
            username = input("Введите логин для удаления или нажмите Enter для выхода: ").strip()
            if not username:
                break
            if not user_manager.get_user(username):
                print("Пользователь не найден.")
                continue
            if username == "admin":
                print("Нельзя удалить этого пользователя!")
                continue
            break

        if user_manager.delete_user(username):
            print(f"Пользователь '{username}' удален.")
        else:
            print("Не удалось удалить пользователя.")

    elif choice == 4:
        user_manager.show_users()

        while True:
            username = input("Введите логин для обновления пароля: ").strip()
            if not user_manager.get_user(username):
                print("Пользователь не найден.")
                continue
            if not username:
                print("Логин не может быть пустым!")
                continue
            break

        while True:
            password = input("Новый пароль: ").strip()
            if not password:
                print("Пароль не может быть пустым!")
                continue
            break

        if user_manager.update_password(username, password):
            print(f"Пароль для пользователя '{username}' обновлен.")
        else:
            print("Не удалось обновить пароль.")

    elif choice == 5:
        pass
    else:
        print("Что-то пошло не так")