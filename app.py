import streamlit as st
st.set_page_config(page_title="Personal AI Finance Advisor", page_icon="💸", layout="wide")

import pandas as pd
from datetime import datetime
import os

import database as db
import analysis as an
import advisor as adv

# Ensure DB is created in the same directory
db.init_db()

# Theme State
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

# Theme Toggle Button directly rendering CSS
theme_icon = "🌞 Light Mode" if st.session_state.theme == 'dark' else "🌙 Dark Mode"
with st.sidebar:
    if st.button(theme_icon, use_container_width=True):
        st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'
        st.experimental_rerun() if hasattr(st, 'experimental_rerun') else st.rerun()

# Apply Dynamic CSS
if st.session_state.theme == 'dark':
    st.markdown("""
    <style>
        .stButton>button { border-radius: 8px; font-weight: 600; transition: all 0.3s ease; }
        .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.4); }
        [data-testid="stSidebar"] { padding-top: 2rem; }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
        .stApp { background-color: #f7f9fc; color: #1e1e1e; }
        /* Rely on Streamlit's default sidebar styling for light mode so it seamlessly integrates */
        [data-testid="stSidebar"] { padding-top: 2rem; border-right: 1px solid #e0e0e0; }
        [data-testid="stHeader"] { background-color: #f7f9fc; }
        .stButton>button { border-radius: 8px; font-weight: 600; background-color: #ffffff; color: #1e1e1e; border: 1px solid #d0d0d0; transition: all 0.3s ease; }
        .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); border-color: #4ECDC4; }
        div[data-testid="stMetricValue"] { color: #1e1e1e; }
        div[data-testid="stMetricLabel"] { color: #555555; }
        h1, h2, h3, h4, h5, h6, p, li, span, label { color: #1e1e1e !important; }
        .stMarkdown, .stText { color: #1e1e1e !important; }
        .stAlert > div { color: #1e1e1e; }
        div[data-testid="stForm"] { background-color: #ffffff; border-color: #e0e0e0; }
        div[data-testid="stVerticalBlockBorderWrapper"] { border-color: #e0e0e0; background-color: #ffffff; }
        .stTextInput>div>div>input, .stNumberInput>div>div>input, .stSelectbox>div>div>select { background-color: #f0f2f6; color: #1e1e1e; }
        .stDateInput>div>div>input { background-color: #f0f2f6; color: #1e1e1e; }
    </style>
    """, unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("🧭 Navigation")
menu = ["Dashboard", "Add Expense", "Budget Planner", "AI Advisor", "QA Chatbot"]
choice = st.sidebar.radio("Go to", menu)

st.sidebar.markdown("---")
st.sidebar.info("A clean, personal AI-driven finance tracker to optimize your daily habits.")

# Filter by current month globally
current_month = datetime.now().strftime("%Y-%m")
budget = db.get_budget(current_month)
df = db.get_expenses()

if choice == "Dashboard":
    st.title("💸 Financial Dashboard")
    st.markdown(f"**Overview for:** `{current_month}`")
    
    if not df.empty:
        # Filter dataframe for current month
        df['date'] = pd.to_datetime(df['date'])
        df_month = df[df['date'].dt.strftime('%Y-%m') == current_month]
        
        total_expenses = an.get_total_expenses(df_month)
        remaining = budget - total_expenses
        
        # Financial Overview Metrics wrapped in a container
        with st.container(border=True):
            st.subheader("📊 Financial Overview")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Monthly Budget", f"₹{budget:.2f}")
            with col2:
                st.metric("Total Expenses", f"₹{total_expenses:.2f}", delta=f"₹{total_expenses:.2f}", delta_color="inverse")
            with col3:
                st.metric("Remaining Balance", f"₹{remaining:.2f}", delta=f"₹{remaining:.2f}", delta_color="normal")
            
        st.markdown("---")
        
        # Using Plotly charts for interactivity (hover tooltips)
        st.markdown("---")
        
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            with st.container(border=True):
                st.subheader("🍩 Category Breakdown", anchor=False)
                fig_pie = an.plot_category_pie_chart(df_month, st.session_state.theme)
                st.plotly_chart(fig_pie, use_container_width=True)
            
        with col_c2:
            with st.container(border=True):
                st.subheader("📈 Daily Spending Trend", anchor=False)
                fig_bar = an.plot_daily_bar_chart(df_month, st.session_state.theme)
                st.plotly_chart(fig_bar, use_container_width=True)
        
        st.markdown("---")
        st.subheader("🧾 Recent Expenses")
        
        # Display expenses with a delete button for each row
        recent_expenses = df.tail(10).sort_values(by="id", ascending=False)
        
        category_emojis = {
            "Food": "🍔", "Transport": "🚗", "Shopping": "🛍️", 
            "Entertainment": "🎬", "Bills": "💵", "Other": "📦"
        }
        
        for index, row in recent_expenses.iterrows():
            col1, col2, col3, col4, col5 = st.columns([2, 2, 3, 2, 1])
            with col1:
                st.write(row['date'])
            with col2:
                cat = row['category']
                emoji = category_emojis.get(cat, "❓")
                st.write(f"{emoji} {cat}")
            with col3:
                st.write(row['description'])
            with col4:
                st.write(f"₹{row['amount']:.2f}")
            with col5:
                if st.button("❌", key=f"delete_{row['id']}", help="Delete Expense"):
                    db.delete_expense(row['id'])
                    st.success("Expense deleted!")
                    st.experimental_rerun() if hasattr(st, 'experimental_rerun') else st.rerun()
        
    else:
        st.info("👋 Welcome! No expenses found yet. Please go to the 'Add Expense' section to input your first expense.")
        st.metric("Monthly Budget", f"₹{budget:.2f}")

elif choice == "Add Expense":
    st.title("➕ Add New Expense")
    
    with st.form("expense_form", clear_on_submit=True):
        st.markdown("### 📝 Enter Details")
        
        col_date, col_cat = st.columns(2)
        with col_date:
            date = st.date_input("Date", datetime.today())
        with col_cat:
            cat_options = {
                "🍔 Food": "Food", 
                "🚗 Transport": "Transport", 
                "🛍️ Shopping": "Shopping", 
                "🎬 Entertainment": "Entertainment", 
                "💵 Bills": "Bills", 
                "📦 Other": "Other"
            }
            category_label = st.selectbox("Category", list(cat_options.keys()))
            category = cat_options[category_label]
            
        col_amt, col_desc = st.columns([1, 2])
        with col_amt:
            amount = st.number_input("Amount (₹)", min_value=0.01, step=0.01)
        with col_desc:
            description = st.text_input("Description (Optional)", placeholder="e.g. Grocery shopping")
        
        st.write("") # Spacer
        submit = st.form_submit_button("💾 Save Expense", type="primary")
        
        if submit:
            db.add_expense(date.strftime("%Y-%m-%d"), category, description, amount)
            st.success(f"Successfully added expense: {category} - ₹{amount:.2f}")
            st.balloons()

elif choice == "Budget Planner":
    st.title("🎯 Budget Planner")
    
    with st.container(border=True):
        st.write(f"Your currently active budget for **{current_month}** is: **₹{budget:.2f}**")
        
        st.markdown("### ✏️ Set a New Budget")
        with st.form("budget_form"):
            new_budget = st.number_input("Monthly Budget Amount (₹)", min_value=0.0, value=float(budget), step=50.0)
            submit = st.form_submit_button("Update Budget", type="primary", use_container_width=True)
            
            if submit:
                db.set_budget(current_month, new_budget)
                st.success(f"Budget updated and saved for {current_month}: **₹{new_budget:.2f}**")
                st.experimental_rerun() if hasattr(st, 'experimental_rerun') else st.rerun()

elif choice == "AI Advisor":
    st.title("🤖 AI Financial Advisor")
    st.markdown("Get automated insights and suggestions based on your spending patterns.")
    
    if not df.empty:
        # Filter for current month's advice generally
        df['date'] = pd.to_datetime(df['date'])
        df_month = df[df['date'].dt.strftime('%Y-%m') == current_month]
        
        advice_list = adv.generate_advice(df_month, budget)
        
        for idx, advice in enumerate(advice_list):
            if "⚠" in advice:
                st.error(advice, icon="🚨")
            elif "💡" in advice:
                st.warning(advice, icon="💡")
            elif "✅" in advice:
                st.success(advice, icon="🎉")
            else:
                st.info(advice)
    else:
        st.info("I don't have enough data to provide advice yet. Start adding your expenses!")

elif choice == "QA Chatbot":
    st.title("💬 Financial QA Chatbot")
    st.markdown("Talk to your AI Advisor! Try asking: *'How can I save more money?'*, *'Where am I overspending?'*, or *'How is my budget looking?'*")
    
    df_month = pd.DataFrame()
    if not df.empty:
        df_month = df[pd.to_datetime(df['date']).dt.strftime('%Y-%m') == current_month]
        
    # Store messages in session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
        
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    query = st.chat_input("Ask a financial question...")
    
    if query:
        # Save and display user query
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)
            
        # Get and display assistant response
        response = adv.chatbot_response(query, df_month, budget)
        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)
