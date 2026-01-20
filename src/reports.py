from calendar import month
from datetime import datetime, timedelta
from time import strptime, strftime
from typing import Optional

import pandas as pd
from pandas import DataFrame

from src.excel_reader import excel_open


def report_by_category(df: pd.DataFrame, category: str, date: Optional[str] = None):
    """Отчет по категории за последние 3 месяца"""

    if date:
        try:
            date_obj = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Введите время в правильном формате: ГГГГ-ММ-ДД")
    else:
        date_obj = datetime.now()
    start_date = date_obj - timedelta(days=90)  # Вычитаем 90 дней (3 месяца) из даты

    not_null_date = df.loc[df['Дата платежа'].notnull()]  # Убираем нули

    not_null_date['Дата платежа'] = pd.to_datetime(not_null_date['Дата платежа'],
                                                   format='%Y-%m-%d')  # Преобразовываем столбец в тип дата

    sorted_df = not_null_date.sort_values(by='Дата платежа', ascending=False)  # Сортировка по убыванию

    filtered_df = sorted_df.loc[(sorted_df['Дата платежа'] >= start_date) & (
            sorted_df['Дата платежа'] <= date_obj) & (category == sorted_df[
        'Категория'])]  # Фильтруем по условию столбца - дата в выбранном диапазоне и категория

    filtered_df['Дата платежа'] = filtered_df['Дата платежа'].dt.strftime('%Y-%m-%d')
    return filtered_df


if __name__ == "__main__":
    my_df = excel_open("operations.xlsx")
    category_input = "Переводы"
    date_input = "2022-01-10"
    report_by_category(my_df, category_input, date_input)

# key=lambda x: x.apply(lambda y: datetime.strptime(y, "%d.%m.%Y"))
