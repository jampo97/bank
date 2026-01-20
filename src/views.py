import json
from datetime import datetime

from src.excel_reader import excel_reader
from src.utils import stock_hehe, exchange_rate
from src.main_page import good_morning, card_info, top_transactions


def web_page(user_input_data):
    """Преобразование основных функций на главной странице(main_page) на акции в json"""

    # Данные, необходимые для функции
    file_name = "operations.xlsx"  # Название файла в папке /data
    my_currency = "RUB"  # Валюта для определения больших операций

    try:
        datetime.strptime(user_input_data, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise ValueError("Введите время в правильном формате: ГГГГ-ММ-ДД ЧЧ:ММ:СС")
    all_transactions = excel_reader(file_name)
    # Формат вывода данных
    data = {"greeting": good_morning(user_input_data),
            "card_info": card_info(all_transactions),
            "top_transactions": top_transactions(all_transactions, my_currency)
            }
    with open("../data/web_page.json", "w", encoding="utf-8") as f:
        try:
            json.dump(data, f, ensure_ascii=False, indent=1)
        except TypeError:
            raise TypeError("Веден некорректный тип данных")


def user_settings():
    """Преобразование курса валют и цен(utils) на акции в json"""

    # Данные, необходимые для функции
    user_stocks = ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]  # введите тикеры акций для проверки
    # Можно выбрать один из аргументов
    all_cur = ["USD", "RUB", "CNY", "EUR"]  # введите код нужных валют или используйте валюты из своих операций + USD
    all_transactions = excel_reader("operations.xlsx")

    # Формат вывода данных
    data = {"stocks_hehe": stock_hehe(user_stocks),
            "user_currencies": exchange_rate(all_cur, all_transactions),
            }

    with open("../data/user_settings.json", "w", encoding="utf-8") as f:
        try:
            json.dump(data, f, ensure_ascii=False, indent=1)
        except TypeError:
            raise TypeError("Веден некорректный тип данных")


if __name__ == "__main__":
    date_input = "2026-01-14 23:45:00"

    web_page(date_input)
    # user_settings()
