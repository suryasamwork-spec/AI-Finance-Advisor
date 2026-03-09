import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import database as db
from datetime import datetime, timedelta
import random

db.init_db()

current_month = datetime.now().strftime("%Y-%m")
db.set_budget(current_month, 1000.0)

categories = ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Other"]

# Add some expenses for this month
for i in range(15):
    amount = round(random.uniform(10.0, 150.0), 2)
    cat = random.choice(categories)
    # create some random dates in the current month
    day = random.randint(1, 28)
    date_str = f"{current_month}-{day:02d}"
    db.add_expense(date_str, cat, f"Sample {cat} Expense", amount)

print("Sample data populated successfully.")
