from unittest.mock import patch

import pytest

from src.utils import exchange_rate


@pytest.fixture()
def info_cur():
    return [{"name": "Юань", "rate": 11, "currency": "CNY"},
            {"name": "Доллар", "rate": 78, "currency": "USD"},
            {"name": "Евро", "rate": 89, "currency": "EUR"}]


@pytest.fixture()
def all_trans():
    return [{"payment": {"payment_currency": "CNY"}}, {"payment": {"payment_currency": "RUB"}}]


# тестируем пустые вводные
def test_exchange_rate_empty():
    assert exchange_rate(None, None) is None


# Тест где патчим АПИ
@patch("requests.get")
def test_exchange_rate(mock_get, info_cur, all_trans):
    mock_get.return_value.json.return_value = {"Valute": {"CNY": {"Name": "Юань", 'Value': 11},
                                                          "USD": {"Name": "Доллар", 'Value': 78},
                                                          "EUR": {"Name": "Евро", 'Value': 89}
                                                          }}
    mock_get.return_value.status_code = 200
    assert exchange_rate(["CNY", "USD", "EUR"], None) == info_cur
    assert exchange_rate(["RUB"], None) == []
    assert exchange_rate(None, all_trans) == info_cur
    mock_get.assert_any_call("https://www.cbr-xml-daily.ru/daily_json.js")
