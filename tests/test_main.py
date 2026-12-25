import pytest
import httpx

from main import parse_amount, total_revenue, fetch_exchange_rate


class FakeResponse:
    def __init__(self, payload: dict):
        self.payload = payload

    def raise_for_status(self) -> None:
        pass

    def json(self) -> dict:
        return self.payload


@pytest.mark.parametrize("amount_str, expected", [("123.45", 123.45), ("123,45", 123.45), (" 123.45 ", 123.45)])
def test_parse_amount(amount_str, expected):
    assert parse_amount(amount_str) == pytest.approx(expected)


@pytest.mark.parametrize("amount", [None, "", "   "])
def test_parse_amount_blank(amount):
    assert parse_amount(amount) is None


@pytest.mark.parametrize("amount_str", ["abc", "123.45.67", "12,34,56"])
def test_parse_amount_invalid(amount_str):
    with pytest.raises(ValueError, match="Invalid amount"):
        parse_amount(amount_str)


@pytest.mark.parametrize("rows, expected, expected_bad_list", [
    ([{'amount': '123.45'}, {'amount': '678.90'}], 802.35, []),
    ([{'amount': '123.45'}, {'amount': None}], 123.45, []),
    ([{'amount': None}, {'amount': '678.90'}], 678.90, []),
    ([{'amount': None}, {'amount': None}], 0, []),
    ([{'order_id': '1'}], 0, []),
    ([{'order_id': '1'}, {'amount': 'abc'}], 0, [{'amount': 'abc'}]),
    ([{'amount': '123.45'}, {'amount': '678.90'}, {'amount': 'invalid'}], 802.35, [{'amount': 'invalid'}]),
    ([], 0, [])
])
def test_total_revenue(rows, expected, expected_bad_list):
    total, bad_rows = total_revenue(rows)
    assert total == pytest.approx(expected)
    assert bad_rows == expected_bad_list


def test_fetch_exchange_rate_success(monkeypatch):
    def fake_get(url, params=None, timeout=None):
        return FakeResponse({"rates": [{"mid": 4.25}]})
    monkeypatch.setattr(httpx, "get", fake_get)
    result = fetch_exchange_rate("EUR")
    assert result == pytest.approx(4.25)


def test_fetch_exchange_rate_failure(monkeypatch):
    def fake_get(*args, **kwargs):
        return FakeResponse({})
    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(ValueError, match="Unexpected NBP response"): 
        fetch_exchange_rate("EUR")
        