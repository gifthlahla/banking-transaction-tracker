from collections import defaultdict
from datetime import datetime

def generate_report(transactions):
    """Generate and display a financial report."""
    if not transactions:
        print("\nNo transactions to report.")
        return

    # Monthly summary
    monthly = defaultdict(lambda: {'income': 0.0, 'expense': 0.0})
    for t in transactions:
        month_key = t['date'][:7]  # YYYY-MM
        monthly[month_key][t['type']] += t['amount']

    print("\n===== MONTHLY SUMMARY =====")
    for month in sorted(monthly.keys()):
        inc = monthly[month]['income']
        exp = monthly[month]['expense']
        net = inc - exp
        print(f"{month}: Income ${inc:,.2f} | Expense ${exp:,.2f} | Net ${net:,.2f}")

    # Highest transaction
    highest = max(transactions, key=lambda x: x['amount'])
    print(f"\nHighest Transaction: {highest['type']} ${highest['amount']:,.2f} on {highest['date']} - {highest['description']}")

    # Totals
    total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
    total_expense = sum(t['amount'] for t in transactions if t['type'] == 'expense')
    saved = total_income - total_expense
    print(f"\nTotal Earned: ${total_income:,.2f}")
    print(f"Total Spent:  ${total_expense:,.2f}")
    print(f"Total Saved:  ${saved:,.2f}")

    # Optional: current balance
    print(f"\nCurrent Balance: ${saved:,.2f}")