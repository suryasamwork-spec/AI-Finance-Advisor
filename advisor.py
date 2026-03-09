import pandas as pd

def generate_advice(df, budget_amount):
    warnings = []
    suggestions = []
    
    if df.empty:
        return ["Not enough data to provide advice. Please add some expenses."]
    
    total_spent = df['amount'].sum()
    cat_spending = df.groupby('category')['amount'].sum()
    
    # Check Budget
    if budget_amount > 0:
        if total_spent > budget_amount:
            excess = total_spent - budget_amount
            warnings.append(f"⚠ Budget exceeded by ₹{excess:.2f} this month.")
        
        savings = budget_amount - total_spent
        savings_rate = (savings / budget_amount) * 100 if budget_amount > 0 else 0
        
        if 0 <= savings_rate < 20:
            suggestions.append("💡 Your savings are below 20% of your budget. Consider following the 50/30/20 rule to improve savings.")
        elif savings_rate < 0:
            suggestions.append("⚠ You are saving a negative amount (spending more than budget). Stop unnecessary expenses!")

    # Category analysis
    if 'Shopping' in cat_spending:
        shopping_spent = cat_spending['Shopping']
        if (shopping_spent / total_spent) > 0.40:
            warnings.append(f"⚠ You are spending {(shopping_spent/total_spent)*100:.1f}% on Shopping. Consider reducing it to improve savings.")
            
    if 'Food' in cat_spending:
        food_spent = cat_spending['Food']
        if (food_spent / total_spent) > 0.30:
            suggestions.append("💡 Your Food expenses are a bit high. Suggest cooking at home more often to save money.")
            
    if 'Entertainment' in cat_spending:
        ent_spent = cat_spending['Entertainment']
        if (ent_spent / total_spent) > 0.20:
             suggestions.append("💡 Consider finding free or cheaper entertainment options.")
    
    advice = warnings + suggestions
    if not advice:
         advice.append("✅ Your spending looks healthy and balanced. Keep it up!")
         
    return advice


def chatbot_response(query, df, budget_amount):
    query = query.lower()
    
    if df.empty:
        return "Please add some expenses first so I can analyze your financial data."
        
    total_spent = df['amount'].sum()
    
    if "save" in query or "saving" in query:
        return "To save more money, try the 50/30/20 rule: 50% of income on needs, 30% on wants, and 20% to savings. Check your highest spending categories to see where you can cut back."
        
    if "overspend" in query or "spending too much" in query or "where" in query:
        cat_spending = df.groupby('category')['amount'].sum()
        highest_cat = cat_spending.idxmax()
        amount = cat_spending.max()
        percentage = (amount / total_spent) * 100 if total_spent > 0 else 0
        return f"You are spending the most on **{highest_cat}** (₹{amount:.2f}). This is {percentage:.1f}% of your total expenses. Consider reducing your {highest_cat.lower()} expenses."
        
    if "budget" in query:
        remaining = budget_amount - total_spent
        if remaining < 0:
            return f"Your current monthly budget is **₹{budget_amount:.2f}**. You have exceeded it by **₹{abs(remaining):.2f}** (Total expenses: ₹{total_spent:.2f})."
        else:
            return f"Your current monthly budget is **₹{budget_amount:.2f}**. You have spent **₹{total_spent:.2f}**, leaving **₹{remaining:.2f}** remaining."
            
    if "hi" in query or "hello" in query:
        return "Hello! I am your AI Financial Advisor. Ask me 'How can I save more money?' or 'Where am I overspending?'"
        
    return "I am a simple finance AI. Try asking me a question like 'How can I save more money?', 'Where am I overspending?', or 'What is my budget status?'"
