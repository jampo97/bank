import json
import logging
import os
import re
from functools import wraps
from pathlib import Path

from src.excel_reader import excel_reader

my_logger = logging.getLogger("services")
my_logger.setLevel(logging.INFO)
log_filename = os.path.join(os.path.dirname(__file__), "..", "logs", "services.log")
file_handler = logging.FileHandler(log_filename, "w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s : %(message)s")
file_handler.setFormatter(file_formatter)
my_logger.addHandler(file_handler)


def my_decorator_json_file(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        data = func(*args, **kwargs)
        filename = os.path.join(Path(__file__).resolve().parents[1], "data", f"{func.__name__}.json")
        with open(filename, "w", encoding="utf-8") as f:
            try:
                json.dump(data, f, ensure_ascii=False, indent=1)
                my_logger.info(f"Результат функции {func.__name__} перенесен в json")
            except TypeError:
                my_logger.error("TypeError/Веден некорректный тип данных")
                raise TypeError("Веден некорректный тип данных")

    return wrapper


@my_decorator_json_file
def simple_search(data: list[dict]) -> list[dict]:
    """Простой поиск"""

    my_logger.info("Старт функции simple_search")

    if not isinstance(data, list):
        my_logger.error("TypeError. Данные аргумента не являются списком")
        raise TypeError("Данные аргумента не являются списком")

    user_input = input("Введите слово для поиска")
    search_word = user_input.lower().strip()  # Все регистры вниз и убираем пробелы
    my_logger.info("Слово для поиска введено")

    # Подробный вариант
    search_result: list[dict] = []
    for transaction in data:
        cat = transaction["category_name"].lower()  # Все регистры вниз
        des = transaction["description"].lower()  # Все регистры вниз
        if search_word in cat + des:
            search_result.append(transaction)

    # Сокращенный вариант
    # search_result = [t for t in data if search_word in t["category_name"].lower() + t["description"].lower()]

    my_logger.info(f"Найдено {len(search_result)} транзакций")
    return search_result


@my_decorator_json_file
def cash_transfers(data: list[dict]) -> list[dict]:
    """Поиск переводов физическим лицам"""

    my_logger.info("Старт функции cash_transfers")

    if not isinstance(data, list):
        my_logger.error("TypeError. Данные аргумента не являются списком")
        raise TypeError("Данные аргумента не являются списком")

    pattern = re.compile(r"\D+\s+\D\.")  # Паттерн для поиска по запросу "имя и первая буква фамилии с точкой"

    # Подробный вариант
    search_result: list[dict] = []
    for transaction in data:
        matches = pattern.search(transaction["description"])
        if matches and transaction["category_name"] == "Переводы":
            search_result.append(transaction)

    # Сокращенный вариант
    # search_result = [t for t in data if pattern.search(t["description"]) and t["category_name"] == "Переводы"]

    my_logger.info(f"Найдено {len(search_result)} транзакций")
    return search_result


@my_decorator_json_file
def search_phones(data: list[dict]) -> list[dict]:
    """Поиск по телефонным номерам"""

    my_logger.info("Старт функции search_phones")

    if not isinstance(data, list):
        my_logger.error("TypeError. Данные аргумента не являются списком")
        raise TypeError("Данные аргумента не являются списком")

    # Подробный вариант
    search_result: list[dict] = []
    pattern = re.compile(r"([+]\d\s\d{3}\s\d{3}-\d{2}-\d{2})")
    for transaction in data:
        matches = pattern.search(transaction["description"])
        if matches:
            search_result.append(transaction)

    # Сокращенный вариант
    # search_result = [t for t in data if pattern.search(t["description"])]

    my_logger.info(f"Найдено {len(search_result)} транзакций")
    return search_result


if __name__ == "__main__":
    a = excel_reader("operations.xlsx")
    b = simple_search(a)
    c = cash_transfers(a)
    d = search_phones(a)
