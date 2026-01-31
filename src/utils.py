import json
import logging
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from twelvedata import TDClient
from twelvedata.exceptions import InvalidApiKeyError

from src.excel_reader import excel_reader

my_logger = logging.getLogger("utils")
my_logger.setLevel(logging.INFO)
log_filename = os.path.join(os.path.dirname(__file__), "..", "logs", "utils.log")
file_handler = logging.FileHandler(log_filename, "w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s : %(message)s")
file_handler.setFormatter(file_formatter)
my_logger.addHandler(file_handler)


def stock_hehe(stocks: list) -> list[dict]:
    """Текущая цена на некоторые акции"""

    my_logger.info("Старт функции stock_hehe")

    current_dir = os.path.dirname(__file__)  # Получаем путь к текущей директории проекта
    file_path = os.path.join(current_dir, "..", ".env")  # Строим полный путь к файлу
    load_dotenv(file_path)  # запускаем файл .env
    API_KEY = os.getenv("API_KEY")  # В файле .env забираем апи_ключ

    my_logger.info("Получен апи ключ")

    td = TDClient(apikey=API_KEY)  # Initialize client with your API key

    all_stock: list[dict] = []
    for index, ticket in enumerate(stocks):
        if ticket:
            # условия проверки апи запроса уже есть, но изменю на свои названия
            try:
                ticket_info: dict = td.price(symbol=ticket).as_json()
            except InvalidApiKeyError:
                my_logger.error("Апи ключ не прошел проверку")
                raise InvalidApiKeyError("Неверный апи ключ")

            ticket_info["stock"] = ticket
            my_logger.info(f"Получена информация по акции {index + 1} / {len(stocks)}")
            all_stock.append(ticket_info)

    my_logger.info("Список акций готов.")
    return all_stock


def exchange_rate(all_currency: list | None, all_trans: list[dict] | None) -> list[dict] | None:
    """Курс валют"""

    my_logger.info("Старт функции exchange_rate")

    # это при условии если введены
    if not all_currency:
        if not all_trans:
            my_logger.warning("Нет данных для работы")
            return None
        else:
            all_currency = []
            my_logger.info("формируем список из всех используемых валют и добавляя USD и EUR без RUB")

            # формируем список из всех используемых валют + (USD и EUR) - (RUB)
            for transaction in all_trans:
                if (
                        transaction["payment"]["payment_currency"] not in all_currency
                        and transaction["payment"]["payment_currency"] != "RUB"
                ):
                    all_currency.append(transaction["payment"]["payment_currency"])
            all_currency.extend(["USD", "EUR"])  # добавляем валюты через запятую

    my_logger.info(f"Подбираем курс валют для {all_currency}")
    all_cur_info: list[dict] = []

    for index, item in enumerate(all_currency):

        my_logger.info(f"Запрос по валюте {index + 1} / {len(all_currency)}")
        # делаем запрос с сайта и преобразуем в json
        url = "https://www.cbr-xml-daily.ru/daily_json.js"
        response = requests.get(url)
        if response.status_code != 200:
            my_logger.error("Не получилось взять инфу с сайта")
            print("Не получилось взять инфу с сайта")
            return None
        data_cur = response.json()

        # проверяем наличие данной валюты на сайте
        for cur in data_cur["Valute"]:
            if item in cur:
                name = data_cur["Valute"][cur]["Name"]  # присваиваем название валюты
                value = data_cur["Valute"][cur]["Value"]  # присваиваем значение валюты в рублях

                cur_info = {
                    "name": name,
                    "rate": value,
                    "currency": item,
                }
                all_cur_info.append(cur_info)
                my_logger.info(f"Словарь инфо по валюте {name} готов")

    my_logger.info("Курс валют готов.")
    return all_cur_info


def user_settings() -> None:
    """Преобразование курса валют и цен(utils) на акции в json"""

    my_logger.info("Старт функции user_settings")

    user_stocks = ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]  # введите тикеры акций для проверки
    all_cur = ["USD", "CNY", "EUR"]
    excel_file_name = "operations.xlsx"
    all_transactions = excel_reader(excel_file_name)

    # Формат вывода данных
    data = {
        "stocks_hehe": stock_hehe(user_stocks),
        "user_currencies": exchange_rate(all_cur, all_transactions),
    }
    my_logger.info("Данные для функции получены")
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "user_settings.json")
    with open(filename, "w", encoding="utf-8") as f:
        try:
            json.dump(data, f, ensure_ascii=False, indent=1)
        except TypeError:
            my_logger.error("ValueError. Не удалось записать в json файл")
            raise TypeError("Веден некорректный тип данных")

    my_logger.info("Функция закончена/ Информация в json")


if __name__ == "__main__":
    excel_file_name = "operations.xlsx"
    a = all_transactions = excel_reader(excel_file_name)

    # запускаем функции
    user_stocks = ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]  # введите тикеры акций для проверки
    # b = stock_hehe(user_stocks)

    # введите валюты, иначе автоматически USD и EUR и валюты из транзакций operations.xlsx
    all_cur = ["USD", "CNY", "EUR"]

    # c = exchange_rate(all_cur, a)
    d = user_settings()  # Преобразование курса валют и цен(utils) на акции в json
