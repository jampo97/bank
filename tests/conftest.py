import pytest


@pytest.fixture()
def my_dict() -> dict:
    return {
        "operation": {"operation_date": "1", "operation_sum": "2", "operation_currency": "3"},
        "payment": {
            "payment_date": "4",
            "payment_sum": "5",
            "payment_currency": "6",
        },
        "card_number": "7",
        "status": "OK",
        "category_name": "9",
        "category_core": "10",
        "description": "11",
        "cashback": "12",
        "bonus": "13",
        "round": "14",
        "operation_sum_round": "15",
    }
