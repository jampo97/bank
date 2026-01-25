from unittest.mock import patch

import pandas as pd
import pytest

from src.excel_reader import excel_open, excel_reader, search_empty_value, to_dict_type


@pytest.fixture()
def pd_series() -> pd.Series:
    return pd.Series(
        {
            "Дата операции": "1",
            "Сумма операции": "2",
            "Валюта операции": "3",
            "Дата платежа": "4",
            "Сумма платежа": "5",
            "Валюта платежа": "6",
            "Номер карты": "7",
            "Статус": "OK",
            "Категория": "9",
            "MCC": "10",
            "Описание": "11",
            "Кэшбэк": "12",
            "Бонусы (включая кэшбэк)": "13",
            "Округление на инвесткопилку": "14",
            "Сумма операции с округлением": "15",
        }
    )


# @pytest.fixture()
# def pd_dataframe() -> pd.DataFrame:
#     return pd.DataFrame({
#         "Номер карты": ["1", 2], "MCC": ["3", 4], "Кэшбэк": ["5", 6], "Бонусы": ["7", 8]})


# открываем эксель при нормальном вводе
@patch("pandas.read_excel")
def test_excel_open(mock_read_excel) -> None:
    expected_df = pd.DataFrame([{"1": "a", "2": "b"}, {"1": "c", "2": "d"}])
    mock_read_excel.return_value = expected_df
    result = excel_open("адрес")
    pd.testing.assert_frame_equal(result, expected_df)


# открываем эксель пустой
def test_excel_open_empty() -> None:
    expected_df = pd.DataFrame([])
    result = excel_open("empty.xlsx")
    pd.testing.assert_frame_equal(result, expected_df)


# открываем эксель файл которого нет
def test_csv_reader_not_file() -> None:
    with pytest.raises(FileNotFoundError) as e:
        excel_open("not_exist.xlsx")
    assert str(e.value) == "Файл не найден"


# открываем не эксель файл или ломаный эксель файл
def test_csv_reader_err() -> None:
    with pytest.raises(ValueError) as e:
        excel_open("empty.json")
    assert str(e.value) == "Файл не открывается"


# меняем строку из таблицы в словарь при нормальном вводе
def test_to_dict_type(pd_series: pd.Series, my_dict: dict) -> None:
    assert to_dict_type(pd_series) == my_dict


# меняем пустую строку из таблицы в словарь
def test_to_dict_type_err() -> None:
    with pytest.raises(KeyError) as e:
        to_dict_type(pd.Series([]))
    assert str(e.value) == "'Отсутствует один из столбцов'"


# Проверяем на отсутствие пустых строк
def test_search_empty_value(my_dict: dict) -> None:
    assert search_empty_value(my_dict) == my_dict


# Проверяем ошибку ключа в поиске пустых строк
def test_search_empty_value_err() -> None:
    with pytest.raises(KeyError) as e:
        search_empty_value({})
    assert str(e.value) == "'Отсутствует ключ в словаре'"


# Проверяем на отсутствие пустых строк
def test_search_empty_value_empty(my_dict: dict) -> None:
    transaction = my_dict.copy()
    transaction["status"] = "FAILED"
    assert search_empty_value(transaction) is None
    transaction = my_dict.copy()
    transaction["category_name"] = None
    assert search_empty_value(transaction) is None
    transaction["description"] = None
    assert search_empty_value(transaction) is None


# Проверяем пустой файл
def test_excel_reader_empty() -> None:
    assert excel_reader("empty.xlsx") == []
