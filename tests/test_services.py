import json
import os
from pathlib import Path
from unittest.mock import patch

import pytest

from src.services import cash_transfers, search_phones, simple_search


@pytest.fixture()
def my_trans() -> list[dict]:
    return [
        {"description": "Саша К.", "category_name": "Переводы"},
        {"description": "Саша Б.", "category_name": "Покупка"},
        {"description": "Алина Б", "category_name": "Переводы"},
    ]


@pytest.fixture()
def my_phones() -> list[dict]:
    return [
        {"description": "+7 911 592-51-23"},
        {"description": "wodrs +7 911 592-51-24 another words"},
        {"description": "+0 000 000-00-00"},
        {"description": "+7 911 592 51 25"},
    ]


# Тестируем поиск простой при нормальном вводе
@patch("builtins.input", side_effect=["Саша"])
def test_simple_search(mock_input, my_trans: list[dict]):
    simple_search(my_trans)
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "simple_search.json")
    with open(filename, "r", encoding="utf-8") as file:
        result = json.load(file)
        assert result == [{"description": "Саша К.", "category_name": "Переводы"},
                          {"description": "Саша Б.", "category_name": "Покупка"}]


# # Тестируем поиск переводов людям при нормальном вводе
def test_cash_transfers(my_trans: list[dict]):
    cash_transfers(my_trans)
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "cash_transfers.json")
    with open(filename, "r", encoding="utf-8") as file:
        result = json.load(file)
        assert result == [{"description": "Саша К.", "category_name": "Переводы"}]


# # Тестируем поиск номеров телефона при нормальном вводе
def test_search_phones(my_phones: list[dict]):
    search_phones(my_phones)
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "search_phones.json")
    with open(filename, "r", encoding="utf-8") as file:
        result = json.load(file)
        assert result == [{'description': '+7 911 592-51-23'},
                          {'description': 'wodrs +7 911 592-51-24 another words'},
                          {'description': '+0 000 000-00-00'}]


# Тестируем поиск переводов людям из пустого списка
@patch("builtins.input", side_effect=["Саша"])
def test_simple_search_empty(mock_input):
    simple_search([])
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "simple_search.json")
    with open(filename, "r", encoding="utf-8") as file:
        result = json.load(file)
        assert result == []


def test_cash_transfers_empty():
    cash_transfers([])
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "cash_transfers.json")
    with open(filename, "r", encoding="utf-8") as file:
        result = json.load(file)
        assert result == []


def test_search_phones_empty():
    search_phones([])
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "search_phones.json")
    with open(filename, "r", encoding="utf-8") as file:
        result = json.load(file)
        assert result == []


# Тестируем поиск переводов людям при неверном типе данных
def test_simple_search_err(capsys) -> None:
    with pytest.raises(TypeError) as e:
        simple_search(123)
    assert str(e.value) == "Данные аргумента не являются списком"


# Тестируем поиск переводов людям при неверном типе данных
def test_cash_transfers_err(capsys) -> None:
    with pytest.raises(TypeError) as e:
        cash_transfers(123)
    assert str(e.value) == "Данные аргумента не являются списком"


# Тестируем поиск переводов людям при неверном типе данных
def test_search_phones_err(capsys) -> None:
    with pytest.raises(TypeError) as e:
        search_phones(123)
    assert str(e.value) == "Данные аргумента не являются списком"
