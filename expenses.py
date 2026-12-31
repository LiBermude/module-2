"""Command line expense tracker (data stored in a CSV file).

The file emma_expenses.csv shipped with the project already contains a full
year of expenses, so the statistics are meaningful from the first run.
"""

import csv
from datetime import datetime
import math
import os


FILENAME = "emma_expenses.csv"  # or "personnal_expenses.csv"
COLUMNS = ["date", "category", "description", "amount"]
INCOME_FILENAME = "income.txt"  # holds a single number: the monthly income
MAX_DEBT_RATIO = 0.35  # a loan payment cannot exceed 35 % of the income


class Expense:
    """One expense, with its values already converted to the right type.

    A CSV file only stores text, so the amount arrives as "68.72" and not as a
    number: the conversion is done once, here.
    """

    def __init__(self, date, category, description, amount):
        self.date = date  # kept as text, e.g. "05/03/2025"
        self.category = category
        self.description = description
        self.amount = float(amount)

    def to_row(self):
        """Return the expense as a list of texts, ready to be written in the CSV."""
        return [self.date, self.category, self.description, f"{self.amount:.2f}"]


def read_expenses():
    """Return the list of expenses saved in the CSV file."""
    if not os.path.exists(FILENAME):
        return []

    expenses = []

    with open(FILENAME, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        # Each row is a dictionary of texts: we turn it into an Expense.
        for row in reader:
            expense = Expense(
                row["date"], row["category"], row["description"], row["amount"]
            )
            expenses.append(expense)

    return expenses


def save_expense(expense):
    """Append one expense at the end of the CSV file."""
    file_exists = os.path.exists(FILENAME)

    with open(FILENAME, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        # A brand new file needs its header line first.
        if not file_exists:
            writer.writerow(COLUMNS)

        writer.writerow(expense.to_row())


def show_history():
    """Display every saved expense along with the total."""
    expenses = read_expenses()

    if not expenses:
        print("No expense saved yet, add one first.\n")
        return

    print("\n--- Expense history ---")
    header = f"{'Date':<12}{'Category':<20}{'Description':<30}{'Amount':>10}"
    print(header)

    total = 0
    for expense in expenses:
        line = (
            f"{expense.date:<12}{expense.category:<20}"
            f"{expense.description:<30}{expense.amount:>10.2f}"
        )
        print(line)
        total += expense.amount

    print(f"\nTotal: {total:.2f} EUR over {len(expenses)} expense(s).\n")


def add_expense():
    """Ask for the details of an expense and append it to the CSV file."""
    category = input("Category (e.g. groceries, transport): ").strip()
    description = input("Description: ").strip()

    # In French a comma is used for decimals, but Python needs a dot.
    answer = input("Amount in euros: ").strip().replace(",", ".")

    try:
        amount = float(answer)
    except ValueError:
        print("Invalid amount, the expense was not saved.\n")
        return

    today = datetime.now().strftime("%d/%m/%Y")
    expense = Expense(today, category, description, amount)
    save_expense(expense)

    print(f"Expense of {expense.amount:.2f} EUR saved.\n")


def show_statistics():
    expenses = read_expenses()
    if not expenses:
        print("No expense saved yet, add one first.\n")
        return
    total = 0
    months = set()
    totals_by_category = {}

    for expense in expenses:
        total += expense.amount
        months.add(expense.date[3:])
        category = expense.category
        totals_by_category[category] = totals_by_category.get(category, 0) + expense.amount  
    month_count = len(months)
    monthly_average = total / month_count

    print("\n--- Statistics ---")
    print(f"Total spent: {total:.2f} EUR")
    print(f"Months covered: {month_count}")
    print(f"Monthly average: {monthly_average:.2f} EUR\n")

    header = f"{'Category':<20}{'Total':>12}{'Per month':>12}"
    print(header)

    sorted_totals = sorted(totals_by_category.items(), key=lambda item: item[1], reverse=True)

    for category, category_total in sorted_totals:
        category_average = category_total / month_count
        print(f"{category:<20}{category_total:>12.2f}{category_average:>12.2f}")

    print()


def read_income():
    """Return the saved monthly income, or None if none was set yet."""
    if not os.path.exists(INCOME_FILENAME):
        return None

    with open(INCOME_FILENAME, "r", encoding="utf-8") as file:
        content = file.read().strip()

    try:
        return float(content)
    except ValueError:
        return None


def save_income(amount):
    """Write the monthly income in its file, replacing the previous value."""
    with open(INCOME_FILENAME, "w", encoding="utf-8") as file:
        file.write(f"{amount:.2f}")


def set_income():
    """Ask for the monthly income and save it."""
    income = read_income()
    if income is not None:
        print(f"Current monthly income: {income:.2f} EUR")
    answer = input("Monthly income in euros: ").strip().replace(",", ".")

    try:
        amount = float(answer)
    except ValueError:
        print("Invalid amount, the income was not saved.\n")
        return

    if amount < 0:
        print("The income cannot be negative, it was not saved.\n")
        return

    save_income(amount)
    print(f"Monthly income of {amount:.2f} EUR saved.\n")

def monthly_average_expenses():
    expenses = read_expenses()

    if not expenses:
        return None

    total = 0 
    months = set()

    for expense in expenses:
        total += expense.amount
        months.add(expense.date[3:])

    return total / len(months)
    
def monthly_savings():
    income = read_income()
    if income is None:
        print("No monthly income set yet, choose option 4 to add one.\n")
        return None

    average_expenses = monthly_average_expenses()
    if average_expenses is None:
        print("No expense saved yet, add one first.\n")
        return None

    return income - average_expenses

def simulate_car_purchase():

    savings: float = monthly_savings()
    if savings is None:
        return

    if savings <= 0:
        print(f"\nYour monthly savings are {savings:.2f} EUR: "
              "you spend all your income, so the car cannot be financed.\n")
        return

    answer = input("Car price in euros: ").strip().replace(",", ".")

    try:
        price = float(answer)
    except ValueError:
        print("Invalid price.\n")
        return

    if price <= 0:
        print("The price must be greater than 0.\n")
        return

    months_needed = math.ceil(price / savings)

    print("\n--- Car purchase simulation ---")
    print(f"Car price: {price:.2f} EUR")
    print(f"Monthly savings available: {savings:.2f} EUR")
    print(f"Months needed: {months_needed}\n")

def monthly_average_rent():
    """Return the average amount spent on housing per month."""
    expenses = read_expenses()

    if not expenses:
        return None

    total = 0
    months = set()

    for expense in expenses:
        months.add(expense.date[3:])
        if expense.category == "housing":
            total += expense.amount

    return total / len(months)


def borrowable_amount(payment, annual_rate, years):
    """Return the loan that a monthly payment can repay (standard loan formula)."""
    monthly_rate = annual_rate / 100 / 12
    payment_count = years * 12

    # Without interest the formula would divide by zero.
    if monthly_rate == 0:
        return payment * payment_count

    return payment * (1 - (1 + monthly_rate) ** -payment_count) / monthly_rate


def simulate_home_loan():
    """Ask for a rate and a duration, then display the amount that can be borrowed."""
    savings = monthly_savings()
    if savings is None:
        return

    # The loan replaces the rent, so the rent can be used to repay it.
    rent = monthly_average_rent()
    debt_limit = read_income() * MAX_DEBT_RATIO
    payment = min(rent + savings, debt_limit)

    if payment <= 0:
        print("\nYour budget leaves nothing to repay a loan.\n")
        return

    try:
        rate_answer = input("Annual interest rate in %: ").strip().replace(",", ".")
        annual_rate = float(rate_answer)
        years = int(input("Loan duration in years: ").strip())
    except ValueError:
        print("Invalid rate or duration.\n")
        return

    if annual_rate < 0 or years <= 0:
        print("The rate cannot be negative or the duration must be at least 1 year.\n")
        return

    amount = borrowable_amount(payment, annual_rate, years)

    print("\n--- Home loan simulation ---")
    print(f"Average monthly rent: {rent:.2f} EUR")
    print(f"Monthly savings available: {savings:.2f} EUR")
    print(f"35% debt limit: {debt_limit:.2f} EUR")
    print(f"Maximum monthly payment: {payment:.2f} EUR")
    print(f"Amount you can borrow: {amount:.2f} EUR\n")


def show_menu():
    """Display the available choices."""
    print("=== Expense tracker ===")
    print("1. Show history")
    print("2. Add an expense")
    print("3. Statistics")
    print("4. Set monthly income")
    print("5. Simulate car purchase")
    print("6. Simulate home loan")
    print("7. Quit")


def main():
    while True:
        show_menu()
        choice = input("Your choice: ").strip()

        if choice == "1":
            show_history()
        elif choice == "2":
            add_expense()
        elif choice == "3":
            show_statistics()
        elif choice == "4":
            set_income()
        elif choice == "5":
            simulate_car_purchase()
        elif choice == "6":
            simulate_home_loan()
        elif choice == "7":
            print("See you soon!")
            break
        else:
            print("Invalid choice, please enter a number between 1 and 7.\n")


if __name__ == "__main__":
    main()