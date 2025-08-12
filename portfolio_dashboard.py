import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set page config
st.set_page_config(
    page_title="Portfolio Performance Dashboard",
    page_icon="📈",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .stMetricValue {
        font-size: 1.2rem !important;
    }
    .stDataFrame {
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stButton>button {
        width: 100%;
        border-radius: 20px;
    }
</style>
""", unsafe_allow_html=True)

def load_stock_data():
    """Load the pre-fetched stock data"""
    try:
        # Find all stock data files
        data_files = [f for f in os.listdir() if f.startswith('stock_data_') and f.endswith('.csv')]
        if not data_files:
            st.error("No stock data files found. Please run the data collection script first.")
            return None
            
        # Get the most recent file
        latest_file = max(data_files, key=os.path.getctime)
        
        # Read the CSV file with proper date parsing
        df = pd.read_csv(
            latest_file,
            parse_dates=['date'],
            index_col='date'
        )
        
        # Ensure we have the required columns
        required_columns = ['AAPL', 'MSFT', 'AMZN']
        if not all(col in df.columns for col in required_columns):
            st.error(f"Stock data file is missing required columns. Found: {df.columns.tolist()}")
            return None
            
        # Ensure we have numeric data
        for col in required_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
        # Drop any rows with missing values
        df = df.dropna()
        
        if df.empty:
            st.error("No valid stock data found after cleaning")
            return None
            
        return df
        
    except Exception as e:
        st.error(f"Error loading stock data: {str(e)}")
        import traceback
        st.text(traceback.format_exc())
        return None

# Function removed - redundant with load_stock_data()

def process_portfolio_history(transactions_df):
    """Process transaction history into daily portfolio snapshots"""
    if transactions_df is None or transactions_df.empty:
        return None
    
    # Convert Date column to datetime if it's not already
    transactions_df['Date'] = pd.to_datetime(transactions_df['Date']).dt.date
    
    # Create date range for the entire period
    min_date = transactions_df['Date'].min()
    max_date = transactions_df['Date'].max()
    
    # Extend the date range to today if needed
    today = pd.Timestamp.now().date()
    if max_date < today:
        max_date = today
    
    date_range = pd.date_range(start=min_date, end=max_date, freq='D')
    
    # Initialize portfolio with zeros
    portfolio = pd.DataFrame(index=date_range, columns=['AAPL', 'MSFT', 'AMZN']).fillna(0)
    
    # Initialize current holdings
    current_holdings = {'AAPL': 0, 'MSFT': 0, 'AMZN': 0}
    
    # Process transactions chronologically
    transactions_df = transactions_df.sort_values('Date')
    
    # Process each day in the date range
    for current_date in date_range:
        current_date = current_date.date()
        
        # Get all transactions for this date
        daily_transactions = transactions_df[transactions_df['Date'] == current_date]
        
        # Process transactions for this date
        for _, tx in daily_transactions.iterrows():
            ticker = tx['Ticker']
            shares = float(tx['Shares'])  # Ensure shares is a number
            
            if tx['Transaction Type'] == 'Buy':
                current_holdings[ticker] += shares
            elif tx['Transaction Type'] == 'Sell':
                current_holdings[ticker] = max(0, current_holdings[ticker] - shares)
            elif tx['Transaction Type'] == 'Initial':
                current_holdings[ticker] = shares
        
        # Update portfolio for this date
        for ticker, shares in current_holdings.items():
            portfolio.at[pd.Timestamp(current_date), ticker] = shares
    
    # Forward fill any remaining NaN values
    portfolio = portfolio.ffill()
    portfolio = portfolio.reset_index().rename(columns={'index': 'Date'})
    return portfolio

def load_portfolio_history():
    """Load the portfolio transaction history and process it"""
    try:
        # Find the most recent portfolio history file
        files = [f for f in os.listdir() if f.startswith('portfolio_history_') and f.endswith('.csv')]
        if not files:
            st.warning("No portfolio history files found")
            return None
            
        # Get the most recent file
        latest_file = max(files, key=os.path.getctime)
        
        # Read the CSV file with proper handling
        transactions = pd.read_csv(
            latest_file,
            parse_dates=['Date'],
            dtype={
                'Ticker': str,
                'Transaction Type': str,
                'Shares': float  # Ensure Shares is treated as float
            }
        )
        
        # Ensure we have the required columns
        required_columns = ['Date', 'Ticker', 'Transaction Type', 'Shares']
        if not all(col in transactions.columns for col in required_columns):
            st.error(f"Portfolio history file is missing required columns. Found: {transactions.columns.tolist()}")
            return None
        
        # Drop rows with missing values in required columns
        transactions = transactions.dropna(subset=['Date', 'Ticker', 'Transaction Type', 'Shares'])
        
        if transactions.empty:
            st.error("No valid transactions found in the portfolio history file")
            return None
            
        # Process transactions into daily portfolio snapshots
        portfolio = process_portfolio_history(transactions)
        return portfolio
        
    except Exception as e:
        st.error(f"Error loading portfolio history: {str(e)}")
        import traceback
        st.text(traceback.format_exc())
        return None

def calculate_metrics(df):
    """Calculate performance metrics from the stock data"""
    if df is None or df.empty:
        return None
        
    returns = df.pct_change().dropna()
    
    metrics = {
        'Start Date': df.index.min().strftime('%Y-%m-%d'),
        'End Date': df.index.max().strftime('%Y-%m-%d'),
        'Total Return (%)': (df.iloc[-1] / df.iloc[0] - 1) * 100,
        'Avg Daily Return (%)': returns.mean() * 100,
        'Daily Volatility (%)': returns.std() * 100,
        'Max Daily Gain (%)': returns.max() * 100,
        'Max Daily Loss (%)': returns.min() * 100
    }
    
    return pd.DataFrame(metrics).T

# Function removed - not used in the current implementation

def create_portfolio_value_chart(portfolio_history, prices_df):
    """Create a chart showing portfolio value over time"""
    if portfolio_history is None or prices_df is None or len(portfolio_history) == 0 or len(prices_df) == 0:
        st.warning("Missing or empty data for portfolio value chart")
        return None
    
    # Make a copy of the portfolio history
    value_df = portfolio_history.copy()
    
    # Ensure Date is datetime and set as index for easier manipulation
    value_df['Date'] = pd.to_datetime(value_df['Date'])
    value_df = value_df.set_index('Date')
    
    # Ensure prices index is datetime
    prices_df.index = pd.to_datetime(prices_df.index)
    
    # Ensure we have the same date range for both dataframes
    start_date = max(value_df.index.min(), prices_df.index.min())
    end_date = min(value_df.index.max(), prices_df.index.max())
    
    if start_date > end_date:
        st.error("No overlapping date range between portfolio history and price data")
        return None
    
    # Filter both dataframes to the common date range
    value_df = value_df[(value_df.index >= start_date) & (value_df.index <= end_date)]
    prices_df = prices_df[(prices_df.index >= start_date) & (prices_df.index <= end_date)]
    
    # Calculate portfolio value over time
    for ticker in ['AAPL', 'MSFT', 'AMZN']:
        if ticker in value_df.columns and ticker in prices_df.columns:
            # Align the price data with the portfolio history dates
            aligned_prices = prices_df[ticker].reindex(value_df.index, method='ffill')
            # Calculate value for this ticker
            value_df[f'{ticker}_value'] = value_df[ticker] * aligned_prices.values
    
    fig = go.Figure()
    
    # Add a trace for each stock's value over time
    for ticker in ['AAPL', 'MSFT', 'AMZN']:
        col_name = f'{ticker}_value'
        if col_name in value_df.columns:
            fig.add_trace(go.Scatter(
                x=value_df.index,  # Use the index (dates) directly
                y=value_df[col_name],
                mode='lines',
                name=ticker,
                stackgroup='one',
                hovertemplate=f"<b>{ticker}</b><br>" +
                            "Date: %{x|%Y-%m-%d}<br>" +
                            "Value: $%{{y:,.2f}}<br>" +
                            "<extra></extra>"
            ))
    
    # Add total portfolio value
    value_cols = [f'{ticker}_value' for ticker in ['AAPL', 'MSFT', 'AMZN'] 
                 if f'{ticker}_value' in value_df.columns]
    if value_cols:
        value_df['Total'] = value_df[value_cols].sum(axis=1)
        fig.add_trace(go.Scatter(
            x=value_df.index,  # Use the index (dates) directly
            y=value_df['Total'],
            mode='lines',
            name='Total Portfolio',
            line=dict(color='black', width=2, dash='dash'),
            hovertemplate="<b>Total Portfolio</b><br>" +
                        "Date: %{x|%Y-%m-%d}<br>" +
                        "Value: $%{y:,.2f}<br>" +
                        "<extra></extra>"
        ))
    
    fig.update_layout(
        title='Portfolio Value Over Time',
        xaxis_title='Date',
        yaxis_title='Portfolio Value ($)',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        margin=dict(l=50, r=50, t=50, b=50),
        height=500
    )
    
    return fig

def create_distribution_chart(portfolio_history):
    """Create a pie chart showing current portfolio distribution"""
    if portfolio_history is None or portfolio_history.empty:
        return None
        
    # Get the most recent portfolio allocation
    latest = portfolio_history.iloc[-1]
    
    # Calculate total value for each ticker
    values = []
    labels = []
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']  # Blue, Orange, Green
    
    for i, ticker in enumerate(['AAPL', 'MSFT', 'AMZN']):
        if ticker in latest:
            values.append(latest[ticker])
            labels.append(ticker)
    
    if not values:
        return None
    
    # Create the pie chart
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.3,
        marker_colors=colors[:len(values)],
        textinfo='label+percent',
        hoverinfo='label+value+percent',
        textposition='inside',
        rotation=45
    )])
    
    fig.update_layout(
        title='Current Portfolio Distribution',
        showlegend=False,
        margin=dict(l=20, r=20, t=40, b=20),
        height=400
    )
    
    return fig

def display_portfolio_metrics(metrics_df, filtered_data):
    """Display portfolio performance metrics"""
    if metrics_df is None:
        return
        
    st.header("Portfolio Performance")
    cols = st.columns(3)
    
    for i, ticker in enumerate(filtered_data.columns):
        with cols[i % 3]:
            st.metric(
                label=f"{ticker} Return",
                value=f"{metrics_df.loc['Total Return (%)', ticker]:.2f}%",
                delta=f"Avg Daily: {metrics_df.loc['Avg Daily Return (%)', ticker]:.2f}%"
            )

def create_holdings_over_time_chart(portfolio_history):
    """Create a chart showing holdings over time"""
    fig = go.Figure()
    
    for ticker in ['AAPL', 'MSFT', 'AMZN']:
        if ticker in portfolio_history.columns:
            fig.add_trace(go.Scatter(
                x=portfolio_history['Date'],
                y=portfolio_history[ticker],
                mode='lines+markers',
                name=ticker,
                hovertemplate=f"<b>{ticker}</b><br>" +
                            "Date: %{x|%Y-%m-%d}<br>" +
                            "Shares: %{y:,.0f}<br>" +
                            "<extra></extra>"
            ))
    
    fig.update_layout(
        xaxis_title='Date',
        yaxis_title='Number of Shares',
        hovermode='x unified',
        legend_title='Ticker',
        height=500
    )
    return fig

def display_holdings_data(portfolio_history, selected_date, prices):
    """Display portfolio holdings data for a specific date"""
    selected_date = pd.Timestamp(selected_date).normalize()
    portfolio_history['Date'] = pd.to_datetime(portfolio_history['Date'])
    closest_date = min(portfolio_history['Date'], key=lambda x: abs(x - selected_date))
    
    # Get holdings for the selected date
    selected_holdings = portfolio_history[portfolio_history['Date'] == closest_date].iloc[0]
    
    # Get prices for the selected date or latest available
    price_date = min(selected_date, prices.index.max())
    current_prices = prices.loc[price_date] if price_date in prices.index else prices.iloc[-1]
    
    # Calculate values
    current_holdings = selected_holdings[['AAPL', 'MSFT', 'AMZN']]
    current_values = current_holdings * current_prices
    total_value = current_values.sum()
    
    # Create and display holdings table
    holdings_df = pd.DataFrame({
        'Ticker': ['AAPL', 'MSFT', 'AMZN'],
        'Shares': current_holdings.values,
        f'Price on {price_date.strftime("%Y-%m-%d")}': [f"${p:,.2f}" for p in current_prices.values],
        'Value': [f"${v:,.2f}" for v in current_values.values],
        'Allocation': [f"{(v/total_value*100):.1f}%" if total_value > 0 else "0.0%" for v in current_values.values]
    })
    
    st.dataframe(holdings_df, hide_index=True, use_container_width=True)
    return current_holdings, total_value

def main():
    st.title("📊 Portfolio Performance Dashboard")
    st.markdown("---")
    
    # Load data
    stock_data = load_stock_data()
    if stock_data is None:
        return
    
    # Sidebar date range selector
    min_date = stock_data.index.min().to_pydatetime()
    max_date = stock_data.index.max().to_pydatetime()
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Filter data based on selected date range
    mask = (stock_data.index >= pd.to_datetime(date_range[0])) & \
           (stock_data.index <= pd.to_datetime(date_range[1])) if len(date_range) == 2 else (stock_data.index.notnull())
    filtered_data = stock_data.loc[mask]
    
    # Calculate and display metrics
    metrics_df = calculate_metrics(filtered_data)
    display_portfolio_metrics(metrics_df, filtered_data)
    
    # Load and display portfolio history
    portfolio_history = load_portfolio_history()
    if portfolio_history is not None:
        # Portfolio Value Over Time
        st.markdown("---")
        st.header("Portfolio Value Movement")
        
        # Create tabs for different visualizations
        tab1, tab2 = st.tabs(["Portfolio Value", "Holdings Over Time"])
        
        with tab1:
            value_chart = create_portfolio_value_chart(portfolio_history, filtered_data)
            st.plotly_chart(value_chart, use_container_width=True)
        
        with tab2:
            st.subheader("Number of Shares Over Time")
            fig = create_holdings_over_time_chart(portfolio_history)
            st.plotly_chart(fig, use_container_width=True)
        
        # Portfolio Holdings Section
        st.markdown("---")
        st.header("Portfolio Holdings")
        
        # Add date selector
        min_holdings_date = portfolio_history['Date'].min().date()
        max_holdings_date = portfolio_history['Date'].max().date()
        selected_date = st.date_input(
            "Select Date",
            value=max_holdings_date,
            min_value=min_holdings_date,
            max_value=max_holdings_date,
            key="holdings_date"
        )
        
        # Display holdings data
        current_holdings, total_value = display_holdings_data(portfolio_history, selected_date, filtered_data)
        
        # Portfolio Summary
        st.subheader("Portfolio Summary")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Value", f"${total_value:,.2f}")
        col2.metric("Number of Holdings", len([h for h in current_holdings if h > 0]))
        
        # Distribution Chart
        st.subheader("Current Allocation")
        dist_chart = create_distribution_chart(portfolio_history)
        st.plotly_chart(dist_chart, use_container_width=True)
    
    # Display detailed metrics
    st.markdown("---")
    st.header("Detailed Metrics")
    
    if metrics_df is not None:
        # Format metrics for display
        formatted_metrics = metrics_df.copy()
        for col in formatted_metrics.columns:
            if col not in ['Start Date', 'End Date']:
                try:
                    formatted_metrics[col] = formatted_metrics[col].apply(
                        lambda x: f"{float(x):.2f}%" if pd.notnull(x) and str(x).replace('.', '').replace('-', '').isdigit() else x
                    )
                except (ValueError, TypeError):
                    pass
        
        st.dataframe(formatted_metrics, use_container_width=True)
    
    # Optional raw data display
    if st.checkbox("Show Raw Data"):
        st.markdown("---")
        st.header("Raw Stock Data")
        st.dataframe(filtered_data, use_container_width=True)
    
    # Add footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; margin-top: 30px;'>
        <p>Portfolio Performance Dashboard • Data as of {}</p>
    </div>
    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)

if __name__ == "__main__":
    main()
