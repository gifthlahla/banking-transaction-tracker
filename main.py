import csv
import os
from datetime import datetime
from report import generate_report

CSV_FILE = 'transactions.csv'
FIELDNAMES = ['date', 'type', 'amount', 'description']

def load_transactions():
    """Load transactions from CSV. Returns list of dicts sorted by date."""
    if not os.path.exists(CSV_FILE):
        return []
    with open(CSV_FILE, 'r', newline='') as f:
        reader = csv.DictReader(f)
        raw = list(reader)

    transactions = []
    bad_rows = 0
    for row in raw:
        # Make sure the transaction type is consistent (lowercase)
        t_type = row.get('type', '').strip().lower()
        # Turn the amount into a float; skip rows that aren't valid numbers
        try:
            amount = float(row.get('amount', 0))
        except (ValueError, TypeError):
            bad_rows += 1
            continue
        # Try to parse the date; accept 'YYYY-MM-DD HH:MM:SS' or just 'YYYY-MM-DD'
        date_str = row.get('date', '').strip()
        dt = None
        try:
            dt = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        except Exception:
            try:
                dt = datetime.strptime(date_str, '%Y-%m-%d')
            except Exception:
                bad_rows += 1
                continue

        transactions.append({
            'date': date_str,
            'type': t_type,
            'amount': amount,
            'description': row.get('description', '').strip(),
            'dt': dt,
        })

    # Sort transactions by their parsed datetime so history is chronological
    transactions.sort(key=lambda x: x['dt'])
    if bad_rows:
        print(f"Warning: skipped {bad_rows} malformed CSV row(s)")
    return transactions

def save_transactions(transactions):
    """Save transactions list to CSV."""
    with open(CSV_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        # Write a normalized CSV row; format the amount with two decimals
        for t in transactions:
            writer.writerow({
                'date': t.get('date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                'type': t.get('type', ''),
                'amount': f"{t.get('amount', 0):.2f}",
                'description': t.get('description', '')
            })

def get_balance(transactions):
    """Calculate current balance: income - expense."""
    # Sum incomes and expenses separately, then return their difference
    income = sum(t['amount'] for t in transactions if t.get('type') == 'income')
    expense = sum(t['amount'] for t in transactions if t.get('type') == 'expense')
    return income - expense

def add_transaction(transactions):
    """Prompt user to add a new transaction."""
    print("\n--- Add Transaction ---")
    t_type = input("Type (income/expense): ").strip().lower()
    while t_type not in ('income', 'expense'):
        t_type = input("Invalid. Type (income/expense): ").strip().lower()

    try:
        amount = float(input("Amount: "))
        if amount <= 0:
            print("Amount must be positive.")
            return
    except ValueError:
        print("Invalid amount.")
        return

    description = input("Description (optional): ").strip()
    date_now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    # Add the new transaction into memory (include parsed datetime for later use)
    transactions.append({
        'date': date_now,
        'type': t_type,
        'amount': amount,
        'description': description,
        'dt': datetime.strptime(date_now, '%Y-%m-%d %H:%M:%S')
    })
    save_transactions(transactions)
    print("Transaction added successfully.")

def view_history(transactions, starting_balance=0.0):
    """Display transactions with a running balance. `starting_balance` lets filtered views show real balance at range start."""
    print("\n--- Transaction History ---")
    if not transactions:
        print("No transactions yet.")
        return

    # Start with the provided starting balance (useful for filtered views)
    running_balance = float(starting_balance)
    print(f"{ 'Date':<20} {'Type':<10} {'Amount':>10} {'Balance':>10}  Description")
    print("-" * 70)
    for t in transactions:
        if t.get('type') == 'income':
            running_balance += t['amount']
        else:
            running_balance -= t['amount']
        print(f"{t.get('date',''):<20} {t.get('type',''):<10} {t.get('amount',0):>10.2f} {running_balance:>10.2f}  {t.get('description','')}")

def filter_transactions(transactions):
    """Filter transactions by type or date range."""
    print("\n--- Filter Transactions ---")
    print("1. By type (income/expense)")
    print("2. By date range")
    choice = input("Select filter: ").strip()

    if choice == '1':
        f_type = input("Enter type (income/expense): ").strip().lower()
        # Keep only transactions that match the requested type
        filtered = [t for t in transactions if t.get('type') == f_type]
    elif choice == '2':
        start = input("Start date (YYYY-MM-DD): ").strip()
        end = input("End date (YYYY-MM-DD): ").strip()
        try:
            start_dt = datetime.strptime(start, '%Y-%m-%d')
            end_dt = datetime.strptime(end, '%Y-%m-%d')
        except Exception:
            print("Invalid date format. Use YYYY-MM-DD")
            return

        # Select transactions whose parsed date falls inside the requested range
        filtered = [t for t in transactions if start_dt.date() <= t['dt'].date() <= end_dt.date()]
    else:
        print("Invalid choice.")
        return

    if not filtered:
        print("No transactions match the filter.")
        return
    # Compute the balance immediately before the first filtered transaction
    first_dt = filtered[0]['dt']
    starting_balance = sum(
        (t['amount'] if t.get('type') == 'income' else -t['amount'])
        for t in transactions if t['dt'] < first_dt
    )

    print(f"\nFiltered Results ({len(filtered)} transactions):")
    view_history(filtered, starting_balance=starting_balance)  # show filtered list with correct starting balance

def main():
    transactions = load_transactions()
    balance = get_balance(transactions)

    while True:
        print("\n===== BANKING TRANSACTION TRACKER =====")
        print(f"Balance: ${balance:,.2f}")
        print("\n1. Add Transaction")
        print("2. View History")
        print("3. Filter Transactions")
        print("4. Generate Report")
        print("5. Exit")

        option = input("\nSelect option: ").strip()

        if option == '1':
            add_transaction(transactions)
            balance = get_balance(transactions)  # refresh balance
        elif option == '2':
            view_history(transactions)
        elif option == '3':
            filter_transactions(transactions)
        elif option == '4':
            generate_report(transactions)
        elif option == '5':
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == '__main__':
    main()