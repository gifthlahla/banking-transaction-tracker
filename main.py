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
        transactions = list(reader)
    # Convert amount to float for calculations
    for t in transactions:
        t['amount'] = float(t['amount'])
    # Sort by date (string format ISO works for sorting)
    transactions.sort(key=lambda x: x['date'])
    return transactions

def save_transactions(transactions):
    """Save transactions list to CSV."""
    with open(CSV_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        # Write amount as string
        for t in transactions:
            writer.writerow({
                'date': t['date'],
                'type': t['type'],
                'amount': t['amount'],
                'description': t['description']
            })

def get_balance(transactions):
    """Calculate current balance: income - expense."""
    income = sum(t['amount'] for t in transactions if t['type'] == 'income')
    expense = sum(t['amount'] for t in transactions if t['type'] == 'expense')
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

    transactions.append({
        'date': date_now,
        'type': t_type,
        'amount': amount,
        'description': description
    })
    save_transactions(transactions)
    print("Transaction added successfully.")

def view_history(transactions):
    """Display all transactions with a running balance."""
    print("\n--- Transaction History ---")
    if not transactions:
        print("No transactions yet.")
        return

    running_balance = 0.0
    print(f"{'Date':<20} {'Type':<10} {'Amount':>10} {'Balance':>10}  Description")
    print("-" * 70)
    for t in transactions:
        if t['type'] == 'income':
            running_balance += t['amount']
        else:
            running_balance -= t['amount']
        print(f"{t['date']:<20} {t['type']:<10} {t['amount']:>10.2f} {running_balance:>10.2f}  {t['description']}")

def filter_transactions(transactions):
    """Filter transactions by type or date range."""
    print("\n--- Filter Transactions ---")
    print("1. By type (income/expense)")
    print("2. By date range")
    choice = input("Select filter: ").strip()

    if choice == '1':
        f_type = input("Enter type (income/expense): ").strip().lower()
        filtered = [t for t in transactions if t['type'] == f_type]
    elif choice == '2':
        start = input("Start date (YYYY-MM-DD): ").strip()
        end = input("End date (YYYY-MM-DD): ").strip()
        filtered = [t for t in transactions if start <= t['date'][:10] <= end]
    else:
        print("Invalid choice.")
        return

    if not filtered:
        print("No transactions match the filter.")
        return

    print(f"\nFiltered Results ({len(filtered)} transactions):")
    view_history(filtered)  # reuse view_history to show filtered list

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