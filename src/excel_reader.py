import logging
import os

import pandas as pd
from pandas import DataFrame, Series

my_logger = logging.getLogger("excel_reader")
my_logger.setLevel(logging.INFO)
log_filename = os.path.join(os.path.dirname(__file__), "..", "logs", "excel_reader.log")
file_handler = logging.FileHandler(log_filename, "w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s : %(message)s")
file_handler.setFormatter(file_formatter)
my_logger.addHandler(file_handler)


def excel_open(excel_file_name: str) -> DataFrame:
    """Функция открывания excel файла из папки data"""

    my_logger.info("Старт функции excel_open")

    current_dir = os.path.dirname(__file__)  # Получаем путь к текущей директории проекта
    file_path = os.path.join(current_dir, "..", "data", excel_file_name)  # Строим полный путь к файлу

    try:
        df_all = pd.read_excel(file_path)  # открываем файл excel в формате dataframe
    except FileNotFoundError:
        my_logger.error("FileNotFoundError/Файл не найден")
        raise FileNotFoundError("Файл не найден")
    except ValueError:
        my_logger.error("ValueError/Файл не открывается")
        raise ValueError("Файл не открывается")
    except Exception:
        my_logger.error("Непонятненько")
        raise Exception("Непонятненько")
    my_logger.info(f"Файл открыт. Получена информация. Всего - {len(df_all)} строк")
    return df_all


def to_dict_type(transaction: Series) -> dict:
    """Функция преобразования строки датафрейма в словарь"""

    try:
        transaction_dict = {
            "operation": {
                "operation_date": str(transaction["Дата операции"]),
                # дата, когда произошла транзакция.
                "operation_sum": str(transaction["Сумма операции"]),
                # сумма транзакции в оригинальной валюте.
                "operation_currency": str(transaction["Валюта операции"]),
                # валюта, в которой была произведена транзакция.
            },
            "payment": {
                "payment_date": str(transaction["Дата платежа"]),
                # дата, когда был произведен платеж.
                "payment_sum": str(transaction["Сумма платежа"]),
                # сумма транзакции в валюте счета.
                "payment_currency": str(transaction["Валюта платежа"]),
                # валюта счета.
            },
            "card_number": str(transaction["Номер карты"]),
            # последние 4 цифры номера карты.
            "status": str(transaction["Статус"]),
            # статус операции (например, OK, FAILED).
            "category_name": str(transaction["Категория"]),
            # категория транзакции.
            "category_core": str(transaction["MCC"]),
            # код категории транзакции, соответствует международной классификации
            "description": str(transaction["Описание"]),
            # описание транзакции.
            "cashback": str(transaction["Кэшбэк"]),
            # размер полученного кэшбэка.
            "bonus": str(transaction["Бонусы (включая кэшбэк)"]),
            # количество полученных бонусов (включая кешбэк).
            "round": str(transaction["Округление на инвесткопилку"]),
            # сумма, которая была округлена и переведена на «Инвесткопилку».
            "operation_sum_round": str(transaction["Сумма операции с округлением"]),
            # сумма транзакции, округленная до ближайшего целого числа.
        }
    except KeyError:
        my_logger.error("KeyError.Отсутствует один из столбцов")
        raise KeyError("Отсутствует один из столбцов")
    return transaction_dict


def search_empty_value(tr: dict) -> dict | None:
    """Поиск и удаление пустых значений"""

    try:
        if (
            tr["operation_sum_round"]
            and tr["description"]
            and tr["status"] == "OK"
            and tr["category_name"]
            and tr["payment"]["payment_date"]
            and tr["payment"]["payment_currency"]
            and tr["payment"]["payment_sum"]
            and tr["operation"]["operation_sum"]
            and tr["operation"]["operation_date"]
            and tr["operation"]["operation_currency"]
        ):
            if tr["cashback"] is None:
                tr["cashback"] = "0.0"
            if tr["bonus"] is None:
                tr["bonus"] = "0.0"
            if tr["round"] is None:
                tr["round"] = "0.0"

            return tr
        else:
            return None
    except KeyError:
        my_logger.error("KeyError.Отсутствует ключ в словаре")
        raise KeyError("Отсутствует ключ в словаре")


def excel_reader(excel_file_name: str) -> list[dict]:
    """Функция преобразования датафрейма в список операций"""

    my_logger.info("Старт функции excel_reader")
    df_all: DataFrame = excel_open(excel_file_name)
    all_transactions: list = []
    my_logger.info(f"Было {len(df_all)} строк")
    for index, x in enumerate(range(len(df_all))):  # запускаем цикл преобразования таблицы в список словарей
        transaction = df_all.iloc[x]  # обращаемся к строке с индексом "х"
        if search_empty_value(to_dict_type(transaction)):  # проверка словарей на отсутствие пустых значений
            all_transactions.append(to_dict_type(transaction))  # добавляем словарь в список
        else:
            my_logger.info(f"Удаляем строку {index+1} так как тут ошибка")

    my_logger.info(f"стало {len(all_transactions)} словарей")
    return all_transactions


if __name__ == "__main__":
    excel_reader("operations.xlsx")
