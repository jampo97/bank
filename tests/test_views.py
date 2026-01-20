import json
from logging import raiseExceptions
from unittest.mock import patch

import pytest

from src.views import web_page, user_settings


def test_web_page_err_date():
    with pytest.raises(ValueError) as e:
        web_page("21:45:00")
    assert str(e.value) == "Введите время в правильном формате: ГГГГ-ММ-ДД ЧЧ:ММ:СС"


@patch('src.views.top_transactions')
@patch('src.views.good_morning')
@patch('src.views.card_info')
def test_web_page_err_(mock_card, mock_good, mock_top):
    mock_top.return_value = 1
    mock_good.return_value = 2
    mock_card.return_value = 3
    web_page("2026-01-14 23:45:00")
    with open("../data/web_page.json", 'r', encoding="utf-8") as file:
        result = json.load(file)
        assert result == {"greeting": 2,
                          "card_info": 3,
                          "top_transactions": 1}


@patch('src.views.stock_hehe')
@patch('src.views.exchange_rate')
def test_user_settings(mock_exchange, mock_stock):
    mock_exchange.return_value = "exchange"
    mock_stock.return_value = "stock"
    user_settings()
    with open("../data/user_settings.json", 'r', encoding="utf-8") as file:
        result = json.load(file)
        assert result == {"stocks_hehe": "stock",
                          "user_currencies": "exchange", }
