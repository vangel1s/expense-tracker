from app.db import SessionLocal
from app.db_models import Expense, Category
from sqlalchemy import select, func, delete, update, inspect
from tabulate import tabulate
from datetime import datetime

class ExpenseTracker:

    def __init__(self):
        self.session = SessionLocal()

    def add_expense(self, expense):
        self.session.add(expense)
        self.session.commit()

    def expense_by_name(self, name_expense):
        stmt = (
            select(Expense.expense_name, Expense.amount, Category.name, Expense.id, Expense.updated_at)
            .join(Category)
            .where(Expense.expense_name == name_expense)
        )

        for expense_name, expense_amount, expense_category, expense_id, expense_updatedat in self.session.execute(stmt):
            # We need to check if an expense by that name exists.
            if expense_name:
                return {'name': expense_name, 'amount': expense_amount, 'category_name': expense_category, 'id': expense_id, 'updated_at': expense_updatedat}
            else:
                raise Exception('No expense by that name')

    def list_expenses(self):
        return self.session.query(Expense).all()

    def total_expenses(self):
        total = self.session.query(func.sum(Expense.amount)).scalar()
        return total

    def expense_by_category(self, category_name_input):


        stmt = (
            select(Category.name, func.sum(Expense.amount))
            .join(Expense)
            .where(Category.name == category_name_input)
            .group_by(Category.name)
        )

        for category_name, total in self.session.execute(stmt):
            # We need to check if a category by that name exists
            # Do we need this for the CLI because we make a check in the API
            if category_name:
                return category_name, total
            else:
                raise Exception('No category of this name')

    def new_category(self, category_name):
        # create new category
        new_category = Category(name=category_name)
        self.session.add(new_category)
        self.session.commit()

        # We will return the category id
        stmt = {
            select(Category.id)
            .where(Category.name == category_name)
        }

        for id in self.session.scalars(stmt):
            return id

    def expense_by_month(self, month_str):
        when = datetime.strptime(month_str, "%B").strftime("%m")
        stmt = (
            select(func.sum(Expense.amount))
            .where(func.strftime('%m', Expense.updated_at) == when)
        )

        for total in self.session.scalars(stmt):
            return total

    def remove_expense(self, name_expense):
        stmt = (delete(Expense)
                .where(Expense.expense_name == name_expense)
                )

        self.session.execute(stmt)
        self.session.commit()

    def edit_expense(self, expense_name_input, updated_attribute):

        if updated_attribute[0] == "category_name":

            # We check if the category exists already
            if not self.session.query(Category).filter_by(name=updated_attribute[1]).first():
                self.new_category(updated_attribute[1])

            # Do update the expense though we need the category.id and not the name
            category_id = self.session.query(Category.id).filter_by(name=updated_attribute[1])

            # So we change the column value to category_id to match the db_model for Expense
            updated_attribute[0] = 'category_id'
            # We update the value to id
            updated_attribute[1] = category_id

        # Stmt for editing the expense
        stmt = (
            update(Expense)
            .where(Expense.expense_name == expense_name_input)
            .values({updated_attribute[0]: updated_attribute[1]})
        )

        self.session.execute(stmt)
        self.session.commit()

        stmt = (
            select(Expense.expense_name, Expense.amount, Category.name, Expense.id, Expense.updated_at)
            .join(Category)
            .where(Expense.expense_name == expense_name_input)
        )

        for expense_name, expense_amount, expense_category, expense_id, expense_updatedat in self.session.execute(stmt):
            return {'name': expense_name, 'amount': expense_amount, 'category_name': expense_category, 'id': expense_id, 'updated_at': expense_updatedat}
