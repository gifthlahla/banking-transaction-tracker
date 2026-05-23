from collections import defaultdict
from datetime import datetime


def generate_report(transactions):
    """Create and print a small financial report from a transactions list.

    This function is defensive: it will try to parse missing or string fields
    (amount/date) so it works whether transactions came from the app loader
    or were constructed elsewhere.
    """
    if not transactions:
        print("\nNo transactions to report.")
        return

    cleaned = []
    skipped = 0
    for t in transactions:
        # Try to get a numeric amount; skip if it's not parseable
        amt = t.get('amount')
        try:
            amt = float(amt)
        except (TypeError, ValueError):
            skipped += 1
            continue

        # Normalize type text
        t_type = (t.get('type') or '').strip().lower()

        # Parse a datetime object if not already present
        dt = t.get('dt')
        if not dt:
            date_str = (t.get('date') or '').strip()
            try:
                dt = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            except Exception:
                try:
                    dt = datetime.strptime(date_str, '%Y-%m-%d')
                except Exception:
                    skipped += 1
                    continue

        cleaned.append({
            'date': t.get('date') or dt.strftime('%Y-%m-%d %H:%M:%S'),
            'dt': dt,
            'type': t_type,
            'amount': amt,
            'description': (t.get('description') or '').strip(),
        })

    if not cleaned:
        print("\nNo valid transactions to report (skipped malformed rows).")
        return

    if skipped:
        print(f"Note: skipped {skipped} malformed transaction(s) when building report.")

    # Group by month (YYYY-MM) using the parsed datetime
    monthly = defaultdict(lambda: {'income': 0.0, 'expense': 0.0})
    for t in cleaned:
        month_key = t['dt'].strftime('%Y-%m')
        if t['type'] == 'income':
            monthly[month_key]['income'] += t['amount']
        else:
            monthly[month_key]['expense'] += t['amount']

    print("\n===== MONTHLY SUMMARY =====")
    for month in sorted(monthly.keys()):
        inc = monthly[month]['income']
        exp = monthly[month]['expense']
        net = inc - exp
        print(f"{month}: Income ${inc:,.2f} | Expense ${exp:,.2f} | Net ${net:,.2f}")

    # Show the single largest transaction by positive amount
    largest = max(cleaned, key=lambda x: x['amount'])
    print(f"\nLargest Transaction: {largest['type']} ${largest['amount']:,.2f} on {largest['date']} - {largest['description']}")

    # Totals and balance
    total_income = sum(t['amount'] for t in cleaned if t['type'] == 'income')
    total_expense = sum(t['amount'] for t in cleaned if t['type'] == 'expense')
    saved = total_income - total_expense
    print(f"\nTotal Earned: ${total_income:,.2f}")
    print(f"Total Spent:  ${total_expense:,.2f}")
    print(f"Total Saved:  ${saved:,.2f}")

    # Report current balance derived from totals
    print(f"\nCurrent Balance: ${saved:,.2f}")