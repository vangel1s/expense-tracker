import argparse
from app.tracker import ExpenseTracker
from app.db_models import Expense, Category
from app.db import init_db
from tabulate import tabulate

def cli():

    init_db()

    tracker = ExpenseTracker()
    parser = argparse.ArgumentParser(description="Expense Tracker CLI")

    parser.add_argument("-a", "--add", nargs=3, metavar=("NAME", "AMOUNT", "CATEGORY"))
    parser.add_argument("-l", "--list", action="store_true")
    parser.add_argument("-t", "--total", action="store_true")
    parser.add_argument("-c", "--category", action="store_true")
    parser.add_argument("-m", "--month", type=str)
    parser.add_argument("-d", "--delete", type=str)
    parser.add_argument("-e", "--edit", nargs='*', metavar=("NAME", "ATTRIBUTE = NEW VALUE"))

    args = parser.parse_args()

    if args.add:
        name, amount, category_name = args.add
        category = tracker.session.query(Category).filter_by(name=category_name).first()
        if not category:
            category = Category(name=category_name)
            tracker.session.add(category)
            tracker.session.commit()
        tracker.add_expense(Expense(name, float(amount), category=category))

    if args.list:
        data = tracker.list_expenses()
        data = [
            [row.expense_name, row.amount, row.category.name if row.category else None, row.updated_at]
            for row in data
        ]
        print(tabulate(data, headers=["Expense", "Amount", "Category", "Updated At"], tablefmt="pretty"))


    if args.total:
        tracker.total_expenses()

    if args.category:
        tracker.expenses_by_category()

    if args.month:
        tracker.expense_by_month(args.month)

    if args.delete:
        tracker.remove_expense(args.delete)

    # if args.edit:
    #     update = {}
    #     for x in range(1, len(args.edit)):
    #         # We check that the data is added in key = value format
    #         if '=' not in args.edit[x]:
    #             print(f"Invalid format: '{arg}'. Use key=value format.")
    #             return
    #
    #         key, value = args.edit[x].split('=')
    #         update[key] = value
    #
    #     tracker.edit_expense(args.edit[0], **update)


