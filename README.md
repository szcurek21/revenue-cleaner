# Revenue Cleaner

A Python utility for cleaning order revenue data, fetching exchange rates from the National Bank of Poland (NBP) API, and converting totals to PLN.

## Table of Contents

1. [Features & Functions](#features--functions)
   - [parse_amount](#parse_amount)
   - [total_revenue](#total_revenue)
   - [fetch_exchange_rate](#fetch_exchange_rate)
2. [Setup & Usage](#setup--usage)
3. [Tests](#tests)
4. [Author](#author)

## Features & Functions

### `parse_amount`

Parses a string-formatted monetary amount into a `float`.

- **Signature:** `parse_amount(raw: str | None) -> float | None`
- **Behavior:**
  - Returns `None` if `raw` is `None` or empty/whitespace-only.
  - Normalizes commas to dots (`","` → `"."`) before converting to `float`.
  - Raises `ValueError` (`Invalid amount: <raw!r>`) if the value cannot be parsed.

#### Usage Example

```python
from main import parse_amount

parse_amount("120,50")   # 120.5
parse_amount("79.50")    # 79.5
parse_amount("  ")       # None
parse_amount(None)       # None
parse_amount("invalid")  # raises ValueError: Invalid amount: 'invalid'
```

### `total_revenue`

Aggregates revenue from a list of row dictionaries while collecting rows that fail amount parsing.

- **Signature:** `total_revenue(rows: list[dict[str, str | None]]) -> tuple[float, list[dict[str, str | None]]]`
- **Behavior:**
  - Iterates over `rows` and parses `row.get("amount")` using `parse_amount`.
  - Adds non-`None` parsed amounts to `total` (starting at `0.0`).
  - Appends rows that raise `ValueError` during parsing to `bad_rows` without aborting aggregation.
  - Returns `(total, bad_rows)`.

#### Usage Example

```python
from main import total_revenue

rows = [
    {"order_id": "1", "amount": "120,50"},
    {"order_id": "2", "amount": "79.50"},
    {"order_id": "3", "amount": ""},
    {"order_id": "4", "amount": "invalid"},
]

total, bad_rows = total_revenue(rows)
print(total)     # 200.0
print(bad_rows)  # [{"order_id": "4", "amount": "invalid"}]
```

### `fetch_exchange_rate`

Fetches the latest mid-market exchange rate (Table A) for a given currency against PLN from the National Bank of Poland (NBP) API.

- **Signature:** `fetch_exchange_rate(currency: str) -> float`
- **Behavior:**
  - Normalizes `currency` (trims whitespace and lowercases) and requests `[https://api.nbp.pl/api/exchangerates/rates/a/](https://api.nbp.pl/api/exchangerates/rates/a/){currency}/?format=json` with a 10-second timeout via `httpx`.
  - Raises `RuntimeError` on network/request errors (`httpx.RequestError`) or non-2xx HTTP responses (`httpx.HTTPStatusError`).
  - Raises `ValueError` if the JSON payload lacks the expected `rates[0].mid` structure or cannot be converted to `float`.

#### Usage Example

```python
from main import fetch_exchange_rate

rate = fetch_exchange_rate("EUR")  # e.g., 4.4388
```

## Setup & Usage

### Prerequisites

- Git
- [uv](https://docs.astral.sh/uv/) (manages the virtual environment, Python version pinned in `.python-version`, and locked dependencies from `uv.lock`)

### Installation

Clone the repository and sync dependencies:

```bash
git clone https://github.com/szcurek21/revenue-cleaner.git
cd revenue-cleaner
uv sync
```

`uv sync` installs both the runtime dependency (`httpx`) and the default `dev` dependency group (`pytest`). If you only want runtime dependencies without test tools, run `uv sync --no-dev`.

### Running the Script

```bash
uv run main.py
```

Example output (using sample rows totaling `30.49` EUR and a live NBP rate):

```text
Fetched rate in Euro 4.4388, total amount in new currency (PLN) 135.34
```

### Importing Functions

Because the script uses an `if __name__ == "__main__":` guard, you can import its functions from another module or interactive session inside the project directory without triggering `main()`:

```python
from main import fetch_exchange_rate, parse_amount, total_revenue
```

_(Note: `main.py` depends on `httpx` for HTTP requests, so run your code through `uv run` or inside the project's `.venv`.)_

## Tests

The test suite lives in `tests/test_main.py` and uses `pytest` (`@pytest.mark.parametrize`, `pytest.approx`, `pytest.raises`). API calls are mocked with `monkeypatch` and a local `FakeResponse` class, so tests run offline and do not hit the live NBP API.

Run all tests with:

```bash
uv run python -m pytest
```

Expected result: 19 passing tests (`19 passed`) covering:

- `parse_amount` (dot/comma/whitespace formats, blank/`None` inputs, invalid strings raising `ValueError`)
- `total_revenue` (valid rows, missing keys, `None` values, invalid rows collected in `bad_rows`, empty input)
- `fetch_exchange_rate` (valid NBP payload parsing and malformed payload raising `ValueError`)

## Author

- **GitHub:** [@szcurek21](https://github.com/szcurek21)
- **LinkedIn:** [LikedIn](www.linkedin.com/in/piotr-szymura-629b3a410)
