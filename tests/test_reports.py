from datetime import datetime

import pandas as pd
import pytest

from src.reports import report_by_category


def test_report_by_category_err_date():
    with pytest.raises(ValueError) as e:
        report_by_category(pd.DataFrame({}), "", "21:45:00")
    assert str(e.value) == "Введите время в правильном формате: ГГГГ-ММ-ДД"


def test_report_by_category():
    test_df = pd.DataFrame({
        "Дата платежа": ["2021-12-12", "2021-12-10", "2022-01-02", "2021-10-02", "2021-11-11"],
        "Категория": ["Перевод", "Вклад", "Дата поздняя", "Более 90 дней", "Вклад"]})

    expected_df = pd.DataFrame({
        "Дата платежа": ["2021-12-10", "2021-11-11"],
        "Категория": ["Вклад", "Вклад"]})

    result_df = report_by_category(test_df, "Вклад", "2022-01-01")

    pd.testing.assert_frame_equal(result_df.reset_index(drop=True), expected_df)
