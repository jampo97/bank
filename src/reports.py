import logging
import os
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd

from src.excel_reader import excel_open

my_logger = logging.getLogger("reports")
my_logger.setLevel(logging.INFO)
log_filename = os.path.join(os.path.dirname(__file__), "..", "logs", "reports.log")
file_handler = logging.FileHandler(log_filename, "w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s : %(message)s")
file_handler.setFormatter(file_formatter)
my_logger.addHandler(file_handler)


def report_by_category(df: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """Отчет по категории за последние 3 месяца"""

    my_logger.info("Старт функции report_by_category")

    if date:
        try:
            date_obj = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            my_logger.error("Неверно введен формат времени")
            raise ValueError("Введите время в правильном формате: ГГГГ-ММ-ДД")
    else:
        date_obj = datetime.now()
    start_date = date_obj - timedelta(days=90)  # Вычитаем 90 дней (3 месяца) из даты
    my_logger.info("Дата отсчета есть")

    # Удаляем строки с пустыми значениями в столбце "Дата платежа"
    df_cleaned = df.drop(df[df["Дата платежа"].isnull()].index)
    my_logger.info("Удалили пустые строки")

    # Преобразовываем столбец в тип дата
    df_cleaned["Дата платежа"] = pd.to_datetime(df_cleaned["Дата платежа"], format="%d.%m.%Y")
    my_logger.info("Поменяли 'дату' в тип дата")

    # Сортировка по убыванию
    sorted_df = df_cleaned.sort_values(by="Дата платежа", ascending=False)
    my_logger.info("Сортировали даты по убыванию")

    # Фильтруем по условию столбца
    filtered_df = sorted_df.loc[
        (sorted_df["Дата платежа"] >= start_date)
        & (sorted_df["Дата платежа"] <= date_obj)
        & (category == sorted_df["Категория"])
    ]
    my_logger.info("Отфильтровали даты за 3 месяца")

    # Преобразуем столбец "Дата платежа" в строку
    filtered_df["Дата платежа"] = filtered_df["Дата платежа"].astype(str)
    my_logger.info(f"Отчет за 3 месяца готов. всего - {len(filtered_df)} строк")

    return filtered_df


if __name__ == "__main__":
    my_df = excel_open("operations.xlsx")
    category_input = "Переводы"
    date_input = "2022-01-10"
    report_by_category(my_df, category_input, date_input)
