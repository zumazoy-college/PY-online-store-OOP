from utils import login, add_product, delete_product, update_product, filter_products, add_to_cart, view_cart, checkout, view_purchase_history, manage_users
from models import UserManager, Inventory, PurchaseHistory

# Инициализация объектов
inventory = Inventory()
user_manager = UserManager()
purchase_history = PurchaseHistory()

def main():
    username, role = login()

    while True:
        print(f"\nДобро пожаловать, {username} ({role})!")
        if role == "admin":
            print("1. Добавить товар")
            print("2. Удалить товар")
            print("3. Изменить товар")
            print("4. Посмотреть товары")
            print("5. Управление пользователями")
            print("6. Выход")

            while True:
                try:
                    choice = int(input("Введите цифру (1-6): "))
                    if 1 <= choice <= 6:
                        break
                    else:
                        print("Выберите цифру от 1 до 6.")
                except ValueError:
                    print("Неверный ввод. Введите целое число.")

            try:
                if choice == 1:
                    add_product()
                elif choice == 2:
                    delete_product()
                elif choice == 3:
                    update_product()
                elif choice == 4:
                    filter_products()
                elif choice == 5:
                    manage_users()
                elif choice == 6:
                    break

            except Exception as e:
                print(f"Произошла ошибка: {e}")

        elif role == "user":
            print("1. Посмотреть товары")
            print("2. Добавить в корзину")
            print("3. Посмотреть корзину")
            print("4. Оформить заказ")
            print("5. История покупок")
            print("6. Выход")
            while True:
                try:
                    choice = int(input("Введите цифру (1-6): "))
                    if 1 <= choice <= 6:
                        break
                    else:
                        print("Выберите цифру от 1 до 6.")
                except ValueError:
                    print("Неверный ввод. Введите целое число.")

            try:
                if choice == 1:
                    filter_products()
                elif choice == 2:
                    add_to_cart(username)
                elif choice == 3:
                    view_cart(username)
                elif choice == 4:
                    checkout(username)
                elif choice == 5:
                    view_purchase_history(username)
                elif choice == 6:
                    break

            except Exception as e:
                print(f"Произошла ошибка: {e}")
        else:
            print("Ошибка")
            break


if __name__ == "__main__":
    main()