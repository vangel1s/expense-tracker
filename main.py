from app.tracker import ExpenseTracker
from app.db_models import Expense, Category
from app.db import init_db
from app.cli import cli
from API.API_models import ExpenseRead, ExpenseUpdate, ExpenseCreate
import argparse
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn


# Initiate Database
init_db()

# Initiate Expense Tracker Class
tracker = ExpenseTracker()

# Templates
templates = Jinja2Templates(directory="Templates")

# Initiate API Class
app = FastAPI()

# Get list of expenses
@app.get('/list', response_class=HTMLResponse)
async def list(request: Request):
    return templates.TemplateResponse("Expense.html", {
        "request": request,
        "expenses": tracker.list_expenses()
    })

# Get total expenses
@app.get(path='/total_expenses/')
async def total_expense():
    total_expenses = tracker.total_expenses()
    return {'Total':int(total_expenses)}

# Get total expenses for a specific month
@app.get(path='/total_expenses/{month}')
async def total_expense_month(month: str, request: Request):

    months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

    # If expense name does not exist in database raise an error
    if month not in months:
        raise HTTPException(status_code=404, detail="Not a valid month input")

    # What I want to do is use plotly to make a bar graph consisting  of all the expense that add up to the monthly expense



    # We return the
    return {month: tracker.expense_by_month(month)}

# Get graph outlining the expenses per month -- maybe also a table would make sense
@app.get(path='/total_expenses_by_month/')
async def total_expense_by_month(month: str):

    """
    What we want to do i make a line graph showing total expense for each month and also a table showint Month -> Expense
    :param month:
    :return:
    """
    pass

# Get graph and json response for the expense by category
@app.get(path='/total_expenses_by_category/{category}')
async def total_expense_by_category(category: str):

    # We need to check if this category exists or not
    if not tracker.session.query(Category).filter_by(name=category).first():
        raise HTTPException(status_code=404, detail="Expense not found")


    tracker.expense_by_category(category)

# Add an expense
@app.post(path='/add_expense/', response_model=ExpenseRead)
async def new_expense(expense: ExpenseCreate):

    category = tracker.session.query(Category).filter_by(name=expense.category_name).first()

    if not category:
        tracker.new_category(expense.category_name)

    db_expense = Expense(expense.name, expense.amount, category)
    tracker.add_expense(db_expense)

    return tracker.expense_by_name(expense.name)

# Remove an Expense
@app.delete(path='/remove_expense/', response_model=ExpenseRead)
async def remove_expense(name: str):

    # We find the expense we need removed
    removed_expense = tracker.expense_by_name(name)

    # We remove the expense
    tracker.remove_expense(name)

    return removed_expense

@app.put(path='/edit_expense/{expense_name}', response_model=ExpenseRead)
async def edit_expense(expense_name: str, expense_update: ExpenseUpdate):

    expense_update_dict = expense_update.dict()
    # Get all expense names
    all_expense_names = [x.expense_name for x in tracker.list_expenses()]

    # If expense name does not exist in database raise an error
    if expense_name not in all_expense_names:
        raise HTTPException(status_code=404, detail="Expense not found")

    # Update expense name
    if expense_update_dict['expense_name']:
        expense_update = tracker.edit_expense(expense_name, ['expense_name', expense_update_dict['expense_name']])

    # Update expense amount
    if expense_update_dict['amount'] is not None:
        expense_update =tracker.edit_expense(expense_name, ['amount', expense_update_dict['amount']])

    # Update expense category
    if expense_update_dict['category_name']:
        expense_update =tracker.edit_expense(expense_name, ['category_name', expense_update_dict['category_name']])

    return expense_update


"""
Run the CLI part of the code
"""

# Used for running the CLI
if __name__ == "__main__":
    uvicorn.run(app, host = "0.0.0.0", port=8000)