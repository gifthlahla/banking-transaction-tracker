# Banking Transaction Tracker

A command-line Python application that simulates basic banking transaction management. All data is stored in a CSV file (`transactions.csv`).

## Features

- **Account Summary** — real-time balance and income vs expense
- **Add Transaction** — deposit or withdrawal with auto timestamp
- **View History** — full transaction list with running balance
- **Filter Transactions** — by type (income/expense) or date range
- **Generate Report** — monthly summary, highest transaction, total spent vs saved

## How to Run

1. Ensure you have Python 3 installed.
2. Clone the repository or download the files.
3. Run `python main.py` from the terminal.

No external libraries are required.

## Usage

Follow the on-screen menu:

- **1. Add Transaction** — enter type (income/expense), amount, and optional description.
- **2. View History** — see all past transactions with a running balance.
- **3. Filter Transactions** — filter by type or a custom date range.
- **4. Generate Report** — view monthly breakdowns, highest transaction, and total savings.
- **5. Exit** — close the application.

## CSV format & robustness

- The app reads and writes `transactions.csv`. Dates are accepted in `YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS` formats.
- Amounts are parsed as numbers and written with two decimal places. Malformed rows (bad dates or amounts) are skipped with a warning when loading.
- The report and filtering features use parsed datetimes for accurate sorting and range filtering.

## File Structure

- `main.py` — application entry point and core logic
- `report.py` — reporting functions
- `transactions.csv` — data storage (created automatically if missing)
- `README.md` — this file