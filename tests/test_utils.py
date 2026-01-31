import json
import os
from pathlib import Path
from unittest.mock import patch

import pytest
from twelvedata.exceptions import InvalidApiKeyError

from src.utils import exchange_rate, stock_hehe, user_settings


@pytest.fixture()
def info_cur() -> list[dict]:
    return [
        {"name": "Юань", "rate": 11, "currency": "CNY"},
        {"name": "Доллар", "rate": 78, "currency": "USD"},
        {"name": "Евро", "rate": 89, "currency": "EUR"},
    ]


@pytest.fixture()
def all_trans() -> list[dict]:
    return [{"payment": {"payment_currency": "CNY"}}, {"payment": {"payment_currency": "RUB"}}]


# тестируем пустые вводные
def test_exchange_rate_empty() -> None:
    assert exchange_rate(None, None) is None


# Тест где патчим АПИ
@patch("requests.get")
def test_exchange_rate(mock_get, info_cur: list[dict], all_trans: list[dict]) -> None:
    mock_get.return_value.json.return_value = {
        "Valute": {
            "CNY": {"Name": "Юань", "Value": 11},
            "USD": {"Name": "Доллар", "Value": 78},
            "EUR": {"Name": "Евро", "Value": 89},
        }
    }
    mock_get.return_value.status_code = 200
    assert exchange_rate(["CNY", "USD", "EUR"], None) == info_cur
    assert exchange_rate(["RUB"], None) == []
    assert exchange_rate(None, all_trans) == info_cur
    mock_get.assert_any_call("https://www.cbr-xml-daily.ru/daily_json.js")


@patch('src.utils.stock_hehe')
@patch('src.utils.exchange_rate')
def test_user_settings(mock_exchange, mock_stock) -> None:
    mock_exchange.return_value = "exchange"
    mock_stock.return_value = "stock"
    user_settings()
    filename = os.path.join(Path(__file__).resolve().parents[1], "data", "user_settings.json")
    with open(filename, 'r', encoding="utf-8") as file:
        result = json.load(file)
        assert result == {"stocks_hehe": "stock",
                          "user_currencies": "exchange"}


# Тест где патчим TDClient и мокаем результат
@patch("src.utils.TDClient")
def test_stock_hehe(mock_td_client) -> None:
    mock_td = mock_td_client.return_value
    mock_td.price.return_value.as_json.return_value = {"price": 100, "stock": "AAPL"}
    assert stock_hehe(["AAPL"]) == [{"price": 100, "stock": "AAPL"}]


@patch("src.utils.TDClient")
def test_stock_hehe_err(mock_td_client) -> None:
    mock_td = mock_td_client.return_value
    mock_td.price.side_effect = InvalidApiKeyError
    with pytest.raises(InvalidApiKeyError) as e:
        stock_hehe(["AAPL"])
    assert str(e.value) == "Неверный апи ключ"
