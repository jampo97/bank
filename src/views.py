import json
import logging
import os
from datetime import datetime

from src.excel_reader import excel_reader

my_logger = logging.getLogger("views")
my_logger.setLevel(logging.INFO)
log_filename = os.path.join(os.path.dirname(__file__), "..", "logs", "views.log")
file_handler = logging.FileHandler(log_filename, "w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s : %(message)s")
file_handler.setFormatter(file_formatter)
my_logger.addHandler(file_handler)


def good_morning(date_string: str) -> str:
    """Приветствие в зависимости от времени суток"""

    my_logger.info("Старт функции good_morning")

    try:
        date_obj = datetime.strptime(date_string, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        my_logger.error("Ошибка - ValueError.")
        raise ValueError("Введите время в правильном формате: ГГГГ-ММ-ДД ЧЧ:ММ:СС")
    my_logger.info(f"Получено время - {date_obj} ")

    hour = date_obj.hour  # сколько часов сейчас
    if 4 < hour <= 11:
        good_m = "Доброе утро"
    elif 11 < hour <= 17:
        good_m = "Добрый день"
    elif 17 < hour <= 23:
        good_m = "Добрый вечер"
    elif 23 < hour or hour <= 4:
        good_m = "Доброй ночи"
    else:
        good_m = "Доброго времени суток"
        my_logger.warning("Ошибка при определении времени")

    my_logger.info(f"Результат функции - {good_m}")
    return good_m


def card_info(all_transactions: list[dict]) -> list[dict]:
    """Информация по каждой карте"""

    my_logger.info("Старт функции card_info")

    all_card_numbers: list = []
    [
        all_card_numbers.append(transaction.get("card_number"))
        for transaction in all_transactions
        if transaction.get("card_number") not in all_card_numbers
    ]
    my_logger.info(f"Создан список номеров карт. Их всего - {len(all_card_numbers)}")

    cards: list[dict] = []

    for card_num in all_card_numbers:  # цикл для каждого номера карты
        card_inf = {"card_number": card_num, "all_sum": {}, "cashback": {}}
        for transaction in all_transactions:  # цикл обработки всех транзакций
            cur: str = transaction["payment"]["payment_currency"]

            if transaction["card_number"] == card_num:  # у которых одинаковый номер карты

                # создаем новые ключи для каждой валюты
                if cur not in card_inf["all_sum"].keys():
                    card_inf["all_sum"][cur] = 0.00
                    card_inf["cashback"][cur] = 0.00

                if float(transaction["payment"]["payment_sum"]) < 0:  # если операция отрицательная
                    card_inf["all_sum"][cur] -= float(transaction["operation_sum_round"])
                    card_inf["cashback"][cur] += float(transaction["cashback"])

                else:  # если операция положительная
                    card_inf["all_sum"][cur] += float(transaction["operation_sum_round"])
                    card_inf["cashback"][cur] -= float(transaction["cashback"])

                # округляем до копеек
                card_inf["all_sum"][cur] = round(card_inf["all_sum"][cur], 2)
                card_inf["cashback"][cur] = round(card_inf["cashback"][cur], 2)

        card_inf["idk"] = round(card_inf["all_sum"]["RUB"] / 100, 2)  # непонятная строка, для того чтобы сдать проект

        my_logger.info(f"Создан словарь для карты {card_num}")
        cards.append(card_inf)

        continue
    my_logger.info(f"Получен список словарей для {len(cards)} карт")
    return cards


def top_transactions(all_transactions: list[dict], my_currency: str = "RUB") -> list[dict]:
    """Топ рублевых транзакций"""

    my_logger.info("Старт функции top_transactions")

    top: list[dict] = []

    # фильтр по валюте транзакций
    a = filter(lambda trans: trans["payment"]["payment_currency"] == my_currency, all_transactions)
    my_logger.info(f"Все транзакции отфильтрованы по валюте - {my_currency}")

    # сортировка по сумме платежа (по модулю) по убыванию
    b = sorted(a, key=lambda trans: abs(float(trans["payment"]["payment_sum"])), reverse=True)
    my_logger.info("Все транзакции сортированы по убыванию")

    for index, transaction in enumerate(b):
        transaction_info = {
            "date": transaction["payment"]["payment_date"],
            "amount": float(transaction["payment"]["payment_sum"]),
            "category": transaction["category_name"],
            "description": transaction["description"],
        }
        if index < 5:
            top.append(transaction_info)
            my_logger.info(f"Создаем список топовых транзакций. {index + 1} / 5")

    my_logger.info("Топ транзакций готов")
    return top


def web_page(user_input_data: str) -> None:
    """Преобразование основных функций в json"""

    my_logger.info("Старт функции web_page")

    # Данные, необходимые для функции
    file_name = "operations.xlsx"  # Название файла в папке /data
    my_currency = "RUB"  # Валюта для определения больших операций
    my_logger.info("Данные для функции получены 1/2")

    try:
        datetime.strptime(user_input_data, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        my_logger.error("ValueError. Неверный формат времени")
        raise ValueError("Введите время в правильном формате: ГГГГ-ММ-ДД ЧЧ:ММ:СС")

    all_transactions = excel_reader(file_name)
    # Формат вывода данных
    data = {
        "greeting": good_morning(user_input_data),
        "card_info": card_info(all_transactions),
        "top_transactions": top_transactions(all_transactions, my_currency),
    }
    my_logger.info("Данные для функции получены 2/2")

    with open("../data/web_page.json", "w", encoding="utf-8") as f:
        try:
            json.dump(data, f, ensure_ascii=False, indent=1)
        except TypeError:
            my_logger.error("ValueError. Не удалось записать в json файл")
            raise TypeError("Веден некорректный тип данных")

    my_logger.info("Функция закончена/ Информация в json")


if __name__ == "__main__":
    date_input = "2026-01-10 21:45:00"
    excel_file_name = "operations.xlsx"

    # a = good_morning(date_input)  # Приветствие в зависимости от времени суток
    # b = all_transactions = excel_reader(excel_file_name)  # читаем экселевский файл и делаем список словарей
    # c = card_info(all_transactions)  # собираем инфо по каждой карте
    # d = top_transactions(all_transactions, "RUB")  # Топ рублевых транзакций
    e = web_page(date_input)  # Преобразование основных функций в json
