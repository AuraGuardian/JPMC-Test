# Portfolio Performance Dashboard

A Streamlit-based interactive dashboard for tracking and visualizing stock portfolio performance over time. This application helps you monitor your investments with clear visualizations of portfolio value, holdings distribution, and performance metrics.

## Features

- **Portfolio Value Tracking**: Visualize the total value of your portfolio over time
- **Holdings Analysis**: View current and historical holdings distribution
- **Interactive Charts**: Interactive Plotly charts for better data exploration
- **Performance Metrics**: Key metrics including returns, volatility, and allocation
- **Date Range Selection**: Analyze performance for custom time periods
- **Responsive Design**: Works on both desktop and mobile devices

## Data

The dashboard uses two main data sources:
1. `portfolio_history_*.csv`: Contains your transaction history and holdings over time
2. `stock_data_*.csv`: Contains historical stock price data

## Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/portfolio-dashboard.git
   cd portfolio-dashboard
   ```

2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Dashboard

```bash
streamlit run portfolio_dashboard.py
```

The dashboard will open in your default web browser at `http://localhost:8501`

## Usage

1. Use the sidebar to select a date range for analysis
2. Navigate between different views using the tabs
3. Hover over charts to see detailed information
4. Use the date picker to view portfolio holdings on specific dates

## Project Structure

```
.
├── portfolio_dashboard.py    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── portfolio_history_*.csv   # Portfolio transaction history
├── stock_data_*.csv         # Historical stock price data
└── README.md                # This file
```

## Deployment

This dashboard can be easily deployed on Streamlit Cloud:

1. Push your code to a GitHub repository
2. Go to [Streamlit Cloud](https://share.streamlit.io/)
3. Click "New app" and connect your repository
4. Select the main branch and set the file to `portfolio_dashboard.py`
5. Click "Deploy!"

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Charts powered by [Plotly](https://plotly.com/)
- Data management with [Pandas](https://pandas.pydata.org/)

---
Created with ❤️ for portfolio analysis
