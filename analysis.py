import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def get_total_expenses(df):
    if df.empty:
        return 0.0
    return df['amount'].sum()

def get_category_wise_spending(df):
    if df.empty:
        return pd.Series(dtype=float)
    return df.groupby('category')['amount'].sum()

def plot_category_pie_chart(df, theme='dark'):
    if df.empty:
        fig = go.Figure()
        fig.add_annotation({"text": "No data available", "showarrow": False, "font": {"size": 20, "color": "white" if theme=='dark' else "black"}})
        fig.update_layout({
            "paper_bgcolor": 'rgba(0,0,0,0)',
            "plot_bgcolor": 'rgba(0,0,0,0)',
            "xaxis": {"visible": False},
            "yaxis": {"visible": False}
        })
        return fig
    
    cat_spending = get_category_wise_spending(df).reset_index()
    cat_spending.columns = ['Category', 'Amount']
    cat_spending = cat_spending[cat_spending['Amount'] > 0]
    
    # Mapping emojis for better visualization
    category_emojis = {
        "Food": "🍔 Food", 
        "Transport": "🚗 Transport", 
        "Shopping": "🛍️ Shopping", 
        "Entertainment": "🎬 Entertainment", 
        "Bills": "💵 Bills", 
        "Other": "📦 Other"
    }
    cat_spending['Category'] = cat_spending['Category'].apply(lambda x: category_emojis.get(x, x))
    
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEEAD', '#D4A5A5', '#9B5DE5']
    
    fig = px.pie(
        cat_spending, 
        values='Amount', 
        names='Category',
        color_discrete_sequence=colors,
        hole=0.4 # Donut chart style
    )
    
    fig.update_traces({
        "textposition": 'inside', 
        "textinfo": 'percent+label',
        "marker": {"line": {"color": 'rgba(0,0,0,0)', "width": 0.0}}, # No borders for cleaner look
        "hovertemplate": "<b>Category:</b> %{label}<br><b>Spent:</b> ₹%{value:.2f}<br><b>Share:</b> %{percent}"
    })
    
    # Theme configuration
    text_color = "white" if theme == 'dark' else "#1e1e1e"
    fig.update_layout({
        "showlegend": False,
        "margin": {"t": 20, "b": 20, "l": 20, "r": 20},
        "paper_bgcolor": 'rgba(0,0,0,0)',
        "plot_bgcolor": 'rgba(0,0,0,0)',
        "font": {"color": text_color}
    })
    
    return fig

def plot_daily_bar_chart(df, theme='dark'):
    if df.empty:
        fig = go.Figure()
        fig.add_annotation({"text": "No data available", "showarrow": False, "font": {"size": 20, "color": "white" if theme=='dark' else "black"}})
        fig.update_layout({
            "paper_bgcolor": 'rgba(0,0,0,0)',
            "plot_bgcolor": 'rgba(0,0,0,0)',
            "xaxis": {"visible": False},
            "yaxis": {"visible": False}
        })
        return fig
    
    df_chart = df.copy()
    df_chart['date'] = pd.to_datetime(df_chart['date']).dt.strftime('%d %b')
    # Group by the formatted date string to show daily bars
    daily_spending = df_chart.groupby('date', sort=False)['amount'].sum().reset_index()
    daily_spending.columns = ['Date', 'Amount']
    
    fig = px.bar(
        daily_spending, 
        x='Date', 
        y='Amount',
        color_discrete_sequence=['#4ECDC4']
    )
    
    text_color = "white" if theme == 'dark' else "#1e1e1e"
    axis_color = "#aaaaaa" if theme == 'dark' else "#555555"
    
    fig.update_layout({
        "xaxis": {
            "title": "Date", 
            "color": axis_color, 
            "type": 'category', # Force category to avoid weird date interpolation
            "gridcolor": 'rgba(255,255,255,0.1)' if theme=='dark' else 'rgba(0,0,0,0.1)'
        },
        "yaxis": {
            "title": "Amount (₹)", 
            "color": axis_color, 
            "gridcolor": 'rgba(255,255,255,0.1)' if theme=='dark' else 'rgba(0,0,0,0.1)'
        },
        "paper_bgcolor": 'rgba(0,0,0,0)',
        "plot_bgcolor": 'rgba(0,0,0,0)',
        "margin": {"t": 20, "b": 40, "l": 40, "r": 20},
        "font": {"color": text_color},
        "hoverlabel": {"bgcolor": "#1a1c24" if theme=='dark' else "#ffffff"}
    })
    
    fig.update_traces(
        hovertemplate="<b>Date:</b> %{x}<br><b>Spent:</b> ₹%{y:.2f}"
    )
    
    return fig

