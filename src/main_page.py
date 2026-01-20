
from datetime import datetime


from src.excel_reader import excel_reader


def good_morning(date_string) -> str:
    """Приветствие в зависимости от времени суток"""
    try:
        date_obj = datetime.strptime(date_string, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise ValueError("Введите время в правильном формате: ГГГГ-ММ-ДД ЧЧ:ММ:СС")

    hour = date_obj.hour  # сколько часов сейчас
    if 4 < hour <= 11:
        good_m = f"Доброе утро"
    elif 11 < hour <= 17:
        good_m = f"Добрый день"
    elif 17 < hour <= 23:
        good_m = f"Добрый вечер"
    elif 23 < hour or hour <= 4:
        good_m = f"Доброй ночи"
    else:
        good_m = "Доброго времени суток"
    return good_m


def card_info(all_transactions: list[dict]) -> list[dict]:
    """ Информация по каждой карте"""

    all_card_numbers: list = []
    [all_card_numbers.append(transaction.get("card_number")) for transaction in all_transactions if
     transaction.get("card_number") not in all_card_numbers]

    cards: list[dict] = []

    for card_num in all_card_numbers:  # цикл для каждого номера карты
        card_inf = {"card_number": card_num,
                    "all_sum": {},
                    "cashback": {}
                    }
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

        cards.append(card_inf)

        continue
    return cards


def top_transactions(all_transactions, my_currency: str = "RUB") -> list[dict]:
    """Топ рублевых транзакций"""

    top: list[dict] = []

    # фильтр по валюте транзакций
    a = filter(lambda trans: trans["payment"]["payment_currency"] == my_currency, all_transactions)
    # сортировка по сумме платежа (по модулю) по убыванию
    b = sorted(a, key=lambda trans: abs(float(trans["payment"]["payment_sum"])), reverse=True)
    for index, transaction in enumerate(b):
        transaction_info = {
            "date": transaction["payment"]["payment_date"],
            "amount": float(transaction["payment"]["payment_sum"]),
            "category": transaction["category_name"],
            "description": transaction["description"]
        }
        if index < 5:
            top.append(transaction_info)

    return top


if __name__ == "__main__":
    date_input = "2026-01-10 21:45:00"
    excel_file_name = "operations.xlsx"

    a = good_morning(date_input)
    b = all_transactions = excel_reader(excel_file_name)  # читаем экселевский файл и делаем список словарей
    c = card_info(all_transactions)  # собираем инфо по каждой карте
    d = top_transactions(all_transactions, "RUB")

