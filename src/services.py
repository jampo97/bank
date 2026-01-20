import json
import re
from functools import wraps
from logging import exception

from src.excel_reader import excel_reader


def my_decorator_json_file(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        data = func(*args, **kwargs)

        with open(f"../data/{func.__name__}.json", "w", encoding="utf-8") as f:
            try:
                json.dump(data, f, ensure_ascii=False, indent=1)
            except TypeError:
                raise TypeError("Веден некорректный тип данных")
    return wrapper

@my_decorator_json_file
def simple_search(data: list[dict]) -> list[dict]:
    """Простой поиск"""
    if not isinstance(data, list):
        raise TypeError ("Данные аргумента не являются списком")

    user_input = input("Введите слово для поиска")
    search_word = user_input.lower().strip()  # Все регистры вниз и убираем пробелы

    # Подробный вариант
    search_result: list[dict] = []
    for transaction in data:
        cat = transaction["category_name"].lower()  # Все регистры вниз
        des = transaction["description"].lower()  # Все регистры вниз
        if search_word in cat + des:
            search_result.append(transaction)

    # Сокращенный вариант
    # search_result = [t for t in data if search_word in t["category_name"].lower() + t["description"].lower()]
    return search_result

@my_decorator_json_file
def cash_transfers(data: list[dict]) -> list[dict]:
    """Поиск переводов физическим лицам"""
    if not isinstance(data, list):
        raise TypeError ("Данные аргумента не являются списком")

    pattern = re.compile(r'\D+\s+\D\.')  # Паттерн для поиска по запросу "имя и первая буква фамилии с точкой"

    # Подробный вариант
    search_result: list[dict] = []
    for transaction in data:
        matches = pattern.search(transaction["description"])
        if matches and transaction["category_name"] == "Переводы":
            search_result.append(transaction)

    # Сокращенный вариант
    # search_result = [t for t in data if pattern.search(t["description"]) and t["category_name"] == "Переводы"]
    return search_result

@my_decorator_json_file
def search_phones(data: list[dict]) -> list[dict]:
    """ Поиск по телефонным номерам """
    if not isinstance(data, list):
        raise TypeError ("Данные аргумента не являются списком")

    # Подробный вариант
    search_result: list[dict] = []
    pattern = re.compile(r"([+]\d\s\d{3}\s\d{3}-\d{2}-\d{2})")
    for transaction in data:
        matches = pattern.search(transaction["description"])
        if matches:
            search_result.append(transaction)
    return search_result






if __name__ == "__main__":
    a = excel_reader("operations.xlsx")
    b = simple_search(a)
    c = cash_transfers(a)
    d = search_phones(a)


