import pytest

from src.main_page import card_info, good_morning, top_transactions


@pytest.fixture()
def list_of_trans():
    return [
        {
            'payment': {'payment_date': '10.01.2018', 'payment_sum': '27068.0', 'payment_currency': 'RUB'},
            'card_number': 'nan', 'status': 'OK', 'category_name': 'Пополнения', 'category_core': '6012.0',
            'description': 'Перевод с карты', 'cashback': '0.0', 'operation_sum_round': '27068.0'},
        {
            'payment': {'payment_date': '10.01.2018', 'payment_sum': '0.0', 'payment_currency': 'RUB'},
            'card_number': '9999', 'status': 'OK', 'category_name': 'Пополнения', 'category_core': '6012.0',
            'description': 'Перевод с карты', 'cashback': '0.0', 'operation_sum_round': '0.0'},
        {

            'payment': {'payment_date': '10.01.2018', 'payment_sum': '3000.0', 'payment_currency': 'RUB'},
            'card_number': '1234', 'status': 'OK', 'category_name': 'Пополнения', 'category_core': '6012.0',
            'description': 'Перевод с карты', 'cashback': '0.0', 'operation_sum_round': '30000.0'},
        {

            'payment': {'payment_date': '10.01.2018', 'payment_sum': '-1364.49', 'payment_currency': 'RUB'},
            'card_number': '1234', 'status': 'OK', 'category_name': 'Супермаркеты', 'category_core': '5411.0',
            'description': 'Дикси', 'cashback': '13.6', 'operation_sum_round': '364.49'},
        {
            'payment': {'payment_date': '10.01.2018', 'payment_sum': '250.0', 'payment_currency': 'RUB'},
            'card_number': '5678', 'status': 'OK', 'category_name': 'Связь', 'category_core': '4814.0',
            'description': 'МТС', 'cashback': '10.0', 'operation_sum_round': '250.0'},
        {
            'payment': {'payment_date': '10.01.2018', 'payment_sum': '-1004.9', 'payment_currency': 'CNY'},
            'card_number': '1234', 'status': 'OK', 'category_name': 'Различные товары', 'category_core': '5311.0',
            'description': 'Torgovyy Dom Mayak', 'cashback': '3.0', 'operation_sum_round': '5000'}
    ]


@pytest.fixture()
def list_of_card_info():
    return [{'all_sum': {'RUB': 27068.0},
             'card_number': 'nan',
             'cashback': {'RUB': 0.0},
             'idk': 270.68},
            {'all_sum': {'RUB': 0.0},
             'card_number': '9999',
             'cashback': {'RUB': 0.0},
             'idk': 0.0},
            {'all_sum': {'CNY': -5000.0, 'RUB': 29635.51},
             'card_number': '1234',
             'cashback': {'CNY': 3.0, 'RUB': 13.6},
             'idk': 296.36},
            {'all_sum': {'RUB': 250.0},
             'card_number': '5678',
             'cashback': {'RUB': -10.0},
             'idk': 2.5}]


# тестируем приветствие по времени
def test_good_morning():
    assert good_morning("2026-01-10 21:45:00") == "Добрый вечер"
    assert good_morning("2026-01-10 07:45:00") == "Доброе утро"
    assert good_morning("2026-01-10 13:45:00") == "Добрый день"
    assert good_morning("2026-01-10 01:45:00") == "Доброй ночи"


# тестируем приветствие по некорректному времени
def test_good_morning_err() -> None:
    with pytest.raises(ValueError) as e:
        good_morning("21:45:00")
    assert str(e.value) == "Введите время в правильном формате: ГГГГ-ММ-ДД ЧЧ:ММ:СС"


# тестируем информацию о картах в нормальном состоянии
def test_card_info(list_of_trans, list_of_card_info) -> None:
    assert card_info(list_of_trans) == list_of_card_info


# тестируем информацию о картах пустую
def test_card_info_empty() -> None:
    assert card_info([]) == []


# тестируем информацию о картах ошибка
def test_card_info_err(list_of_trans) -> None:
    transactions = list_of_trans.copy()
    transactions[2]["cashback"] = "abs"
    with pytest.raises(ValueError): card_info(transactions)


# тестируем информацию о топе транзакций в рублях
def test_top_transactions(list_of_trans) -> None:
    assert top_transactions(list_of_trans, "RUB") == [
        {'amount': 27068.0, 'category': 'Пополнения', 'date': '10.01.2018', 'description': 'Перевод с карты'},
        {'amount': 3000.0, 'category': 'Пополнения', 'date': '10.01.2018', 'description': 'Перевод с карты'},
        {'amount': -1364.49, 'category': 'Супермаркеты', 'date': '10.01.2018', 'description': 'Дикси'},
        {'amount': 250.0, 'category': 'Связь', 'date': '10.01.2018', 'description': 'МТС'},
        {'amount': 0.0, 'category': 'Пополнения', 'date': '10.01.2018', 'description': 'Перевод с карты'}]


# тестируем информацию о топе транзакций в юанях
def test_top_transactions_cny(list_of_trans) -> None:
    assert top_transactions(list_of_trans, "CNY") == [
        {'amount': -1004.9, 'category': 'Различные товары', 'date': '10.01.2018', 'description': 'Torgovyy Dom Mayak'}]


# тестируем информацию о топе транзакций в неизвестной валюте
def test_top_transactions_usd(list_of_trans) -> None:
    assert top_transactions(list_of_trans, "USD") == []


# тестируем информацию о топе транзакций в пустом списке
def test_top_transactions_empty() -> None:
    assert top_transactions([], "RUB") == []
