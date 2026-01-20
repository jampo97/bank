import os

import requests
from twelvedata import TDClient

from dotenv import load_dotenv
from twelvedata.exceptions import InvalidApiKeyError, TwelveDataError

from src.excel_reader import excel_reader


def stock_hehe(stocks: list) -> list[dict]:
    """Текущая цена на некоторые акции"""

    current_dir = os.path.dirname(__file__)  # Получаем путь к текущей директории проекта
    file_path = os.path.join(current_dir, "..", ".env")  # Строим полный путь к файлу
    load_dotenv(file_path)  # запускаем файл .env
    API_KEY = os.getenv("API_KEY")  # В файле .env забираем апи_ключ

    td = TDClient(apikey=API_KEY)  # Initialize client with your API key

    all_stock: list[dict] = []
    for ticket in stocks:
        if ticket:
            # условия проверки апи запроса уже есть, но изменю на свои названия
            try:
                ticket_info: dict = td.price(symbol=ticket).as_json()
            except InvalidApiKeyError:
                raise InvalidApiKeyError("Неверный апи ключ")

            ticket_info["stock"] = ticket
            all_stock.append(ticket_info)

    return all_stock


def exchange_rate(all_currency: list | None, all_trans: list[dict] | None) -> list[dict] | None:
    """ Курс валют"""

    # это при условии если введены
    if not all_currency:
        if not all_trans:
            return None
        else:
            all_currency = []
            # формируем список из всех используемых валют + USD - RUB
            for transaction in all_trans:
                if (transaction["payment"]["payment_currency"] not in all_currency and
                        transaction["payment"]["payment_currency"] != "RUB"):
                    all_currency.append(transaction["payment"]["payment_currency"])
            all_currency.extend(["USD", "EUR"])  # добавляем валюты через запятую

    all_cur_info: list[dict] = []

    for item in all_currency:
        # делаем запрос с сайта и преобразуем в json
        url = "https://www.cbr-xml-daily.ru/daily_json.js"
        response = requests.get(url)
        if response.status_code != 200:
            print("Не получилось взять инфу с сайта")
            return None
        data_cur = response.json()

        # проверяем наличие данной валюты на сайте
        for cur in data_cur["Valute"]:
            if item in cur:
                name = data_cur["Valute"][cur]["Name"]  # присваиваем название валюты
                value = data_cur["Valute"][cur]['Value']  # присваиваем значение валюты в рублях

                cur_info = {"name": name,
                            "rate": value,
                            "currency": item,
                            }
                all_cur_info.append(cur_info)
    return all_cur_info


if __name__ == "__main__":
    user_stocks = ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]  # введите тикеры акций для проверки
    # введите код нужных валют или используйте валюты из своих операций + USD
    all_cur = []
    excel_file_name = "operations.xlsx"
    all_transactions = excel_reader(excel_file_name)

    # запускаем функции
    stock_hehe(user_stocks)
    exchange_rate(all_transactions, all_cur)
