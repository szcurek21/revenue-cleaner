import httpx


def parse_amount(raw: str | None) -> float | None:
    if raw is None or raw.strip() == "":
        return None
    try:
        return float(raw.replace(",", "."))                   
    except ValueError as err:
        raise ValueError(f"Invalid amount: {raw!r}") from err


def total_revenue(rows: list[dict[str, str | None]]) -> tuple[float, list[dict[str, str | None]]]:
    total = 0.0
    bad_rows: list[dict[str, str | None]] = []
    for row in rows:
        try:
            amount = parse_amount(row.get("amount"))
        except ValueError:
            bad_rows.append(row)
        else:
            if amount is not None:
                total += amount
    return total, bad_rows


def fetch_exchange_rate(currency: str) -> float:
    try:
        response = httpx.get(
            f"https://api.nbp.pl/api/exchangerates/rates/a/{currency.strip().lower()}/",
            params={"format": "json"},
            timeout=10.0
        )
    except httpx.RequestError as err:
        raise RuntimeError(f"Network error while requesting {err.request.url}") from err
    try:
        response.raise_for_status()
    except httpx.HTTPStatusError as err:
        raise RuntimeError(f"HTTP {err.response.status_code} for currency {currency!r} ({err.response.url})") from err
    try:
        data = response.json()
        return float(data["rates"][0]["mid"])
    except (KeyError, IndexError, TypeError, ValueError) as err:
        raise ValueError(f"Unexpected NBP response for {currency!r}") from err


def main() -> None:
    sample_rows = [
        {"order_id": "1", "amount": "19.99"},
        {"order_id": "2", "amount": " 10,50 "},
        {"order_id": "3", "amount": ""},
        {"order_id": "4", "amount": None},
        {"order_id": "5", "amount": "abc"},
        {"order_id": "7", "amount": "N/A"},
        {"order_id": "8"},
    ]
    rate = fetch_exchange_rate("EUR")
    total, _ = total_revenue(sample_rows)
    amount_in_pln = total * rate
    print(f"Fetched rate in Euro {rate:.4f}, total amount in new currency (PLN) {amount_in_pln:.2f}")


if __name__ == "__main__":
    main()
