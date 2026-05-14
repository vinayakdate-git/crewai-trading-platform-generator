import gradio as gr
from accounts import Account, get_share_price
import os

account_system = Account('trading_simulation.db')

def create_account_fn(user_id, initial_deposit):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        if initial_deposit <= 0:
            return "Error: Initial deposit must be greater than 0"
        account_system.create_account(user_id, initial_deposit)
        return f"Success: Account created for {user_id} with initial deposit of {initial_deposit}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def deposit_fn(user_id, amount):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        if amount <= 0:
            return "Error: Deposit amount must be greater than 0"
        account_system.deposit(user_id, amount)
        return f"Success: Deposited {amount} to {user_id}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def withdraw_fn(user_id, amount):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        if amount <= 0:
            return "Error: Withdrawal amount must be greater than 0"
        account_system.withdraw(user_id, amount)
        return f"Success: Withdrew {amount} from {user_id}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def buy_shares_fn(user_id, symbol, quantity):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        if not symbol.strip():
            return "Error: Symbol cannot be empty"
        if quantity <= 0:
            return "Error: Quantity must be greater than 0"
        symbol = symbol.upper()
        price = get_share_price(symbol)
        account_system.buy_shares(user_id, symbol, quantity)
        total_cost = price * quantity
        return f"Success: Bought {quantity} shares of {symbol} for {total_cost}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def sell_shares_fn(user_id, symbol, quantity):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        if not symbol.strip():
            return "Error: Symbol cannot be empty"
        if quantity <= 0:
            return "Error: Quantity must be greater than 0"
        symbol = symbol.upper()
        price = get_share_price(symbol)
        account_system.sell_shares(user_id, symbol, quantity)
        total_proceeds = price * quantity
        return f"Success: Sold {quantity} shares of {symbol} for {total_proceeds}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_balance_fn(user_id):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        balance = account_system.get_account_balance(user_id)
        return f"Current Balance: ₹{balance:.2f}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_holdings_fn(user_id):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        holdings = account_system.get_holdings(user_id)
        if not holdings:
            return "No holdings"
        result = "Current Holdings:\n"
        for symbol, qty in holdings.items():
            price = get_share_price(symbol)
            value = price * qty
            result += f"{symbol}: {qty} shares @ ₹{price:.2f} = ₹{value:.2f}\n"
        return result
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_portfolio_value_fn(user_id):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        value = account_system.calculate_total_portfolio_value(user_id)
        return f"Portfolio Value: ₹{value:.2f}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_profit_loss_fn(user_id):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        profit_loss = account_system.calculate_profit_loss(user_id)
        status = "Profit" if profit_loss >= 0 else "Loss"
        return f"{status}: ₹{abs(profit_loss):.2f}"
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_report_fn(user_id):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        report = account_system.get_profit_loss_report(user_id)
        result = f"Account Report for {user_id}\n"
        result += f"Initial Deposit: ₹{report['initial_deposit']:.2f}\n"
        result += f"Current Balance: ₹{report['current_balance']:.2f}\n"
        result += f"Portfolio Value: ₹{report['portfolio_value']:.2f}\n"
        result += f"Total Value: ₹{report['total_value']:.2f}\n"
        result += f"Profit/Loss: ₹{report['profit_loss']:.2f}\n"
        result += f"P&L Percentage: {report['profit_loss_percentage']:.2f}%\n"
        return result
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_transactions_fn(user_id):
    try:
        if not user_id.strip():
            return "Error: User ID cannot be empty"
        transactions = account_system.list_transactions(user_id)
        if not transactions:
            return "No transactions"
        result = "Transaction History:\n\n"
        for trans in transactions:
            result += f"ID: {trans['transaction_id']}\n"
            result += f"Type: {trans['transaction_type']}\n"
            result += f"Amount: ₹{trans['amount']:.2f}\n"
            if trans['symbol']:
                result += f"Symbol: {trans['symbol']}\n"
                result += f"Quantity: {trans['quantity']}\n"
            result += f"Timestamp: {trans['timestamp']}\n"
            result += "-" * 40 + "\n"
        return result
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_share_prices_fn():
    try:
        prices = {
            'RELIANCE': get_share_price('RELIANCE'),
            'TCS': get_share_price('TCS'),
            'INFY': get_share_price('INFY')
        }
        result = "Current Share Prices:\n\n"
        for symbol, price in prices.items():
            result += f"{symbol}: ₹{price:.2f}\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"

with gr.Blocks(title="Trading Simulation Platform", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📈 Trading Simulation Platform")
    gr.Markdown("Manage your trading account, buy/sell shares, and track your portfolio performance")
    
    with gr.Tabs():
        with gr.Tab("Account Management"):
            gr.Markdown("### Create and Manage Your Account")
            with gr.Row():
                with gr.Column():
                    user_id_create = gr.Textbox(label="User ID", placeholder="Enter your user ID")
                    initial_deposit = gr.Number(label="Initial Deposit (₹)", value=10000)
                    create_btn = gr.Button("Create Account", variant="primary")
                    create_output = gr.Textbox(label="Result", interactive=False)
                    
            create_btn.click(create_account_fn, inputs=[user_id_create, initial_deposit], outputs=create_output)
            
            gr.Markdown("### Deposit & Withdraw")
            with gr.Row():
                with gr.Column():
                    user_id_dep = gr.Textbox(label="User ID", placeholder="Enter your user ID")
                    deposit_amount = gr.Number(label="Deposit Amount (₹)", value=5000)
                    deposit_btn = gr.Button("Deposit", variant="primary")
                    deposit_output = gr.Textbox(label="Result", interactive=False)
                    
                with gr.Column():
                    user_id_with = gr.Textbox(label="User ID", placeholder="Enter your user ID")
                    withdraw_amount = gr.Number(label="Withdraw Amount (₹)", value=1000)
                    withdraw_btn = gr.Button("Withdraw", variant="primary")
                    withdraw_output = gr.Textbox(label="Result", interactive=False)
            
            deposit_btn.click(deposit_fn, inputs=[user_id_dep, deposit_amount], outputs=deposit_output)
            withdraw_btn.click(withdraw_fn, inputs=[user_id_with, withdraw_amount], outputs=withdraw_output)
        
        with gr.Tab("Trading"):
            gr.Markdown("### Buy & Sell Shares")
            gr.Markdown("Available symbols: RELIANCE, TCS, INFY")
            
            prices_output = gr.Textbox(label="Current Share Prices", interactive=False)
            refresh_btn = gr.Button("Refresh Prices")
            refresh_btn.click(get_share_prices_fn, outputs=prices_output)
            
            with gr.Row():
                with gr.Column():
                    gr.Markdown("#### Buy Shares")
                    user_id_buy = gr.Textbox(label="User ID", placeholder="Enter your user ID")
                    symbol_buy = gr.Textbox(label="Stock Symbol", placeholder="e.g., RELIANCE", value="RELIANCE")
                    quantity_buy = gr.Number(label="Quantity", value=1, precision=0)
                    buy_btn = gr.Button("Buy Shares", variant="primary")
                    buy_output = gr.Textbox(label="Result", interactive=False)
                    
                with gr.Column():
                    gr.Markdown("#### Sell Shares")
                    user_id_sell = gr.Textbox(label="User ID", placeholder="Enter your user ID")
                    symbol_sell = gr.Textbox(label="Stock Symbol", placeholder="e.g., RELIANCE", value="RELIANCE")
                    quantity_sell = gr.Number(label="Quantity", value=1, precision=0)
                    sell_btn = gr.Button("Sell Shares", variant="primary")
                    sell_output = gr.Textbox(label="Result", interactive=False)
            
            buy_btn.click(buy_shares_fn, inputs=[user_id_buy, symbol_buy, quantity_buy], outputs=buy_output)
            sell_btn.click(sell_shares_fn, inputs=[user_id_sell, symbol_sell, quantity_sell], outputs=sell_output)
        
        with gr.Tab("Portfolio"):
            gr.Markdown("### View Your Portfolio")
            
            with gr.Row():
                with gr.Column():
                    user_id_portfolio = gr.Textbox(label="User ID", placeholder="Enter your user ID")
                    
            with gr.Row():
                with gr.Column():
                    gr.Markdown("#### Account Balance")
                    balance_btn = gr.Button("Get Balance")
                    balance_output = gr.Textbox(label="Balance", interactive=False)
                    
                with gr.Column():
                    gr.Markdown("#### Current Holdings")
                    holdings_btn = gr.Button("Get Holdings")
                    holdings_output = gr.Textbox(label="Holdings", interactive=False, lines=6)
                    
                with gr.Column():
                    gr.Markdown("#### Portfolio Value")
                    portfolio_btn = gr.Button("Get Portfolio Value")
                    portfolio_output = gr.Textbox(label="Portfolio Value", interactive=False)
            
            balance_btn.click(get_balance_fn, inputs=[user_id_portfolio], outputs=balance_output)
            holdings_btn.click(get_holdings_fn, inputs=[user_id_portfolio], outputs=holdings_output)
            portfolio_btn.click(get_portfolio_value_fn, inputs=[user_id_portfolio], outputs=portfolio_output)
        
        with gr.Tab("Performance"):
            gr.Markdown("### Track Your Performance")
            
            user_id_perf = gr.Textbox(label="User ID", placeholder="Enter your user ID")
            
            with gr.Row():
                with gr.Column():
                    gr.Markdown("#### Profit/Loss")
                    pl_btn = gr.Button("Calculate Profit/Loss")
                    pl_output = gr.Textbox(label="Result", interactive=False)
                    
            gr.Markdown("#### Detailed Report")
            report_btn = gr.Button("Generate Full Report")
            report_output = gr.Textbox(label="Report", interactive=False, lines=10)
            
            pl_btn.click(get_profit_loss_fn, inputs=[user_id_perf], outputs=pl_output)
            report_btn.click(get_report_fn, inputs=[user_id_perf], outputs=report_output)
        
        with gr.Tab("Transaction History"):
            gr.Markdown("### View All Transactions")
            
            user_id_trans = gr.Textbox(label="User ID", placeholder="Enter your user ID")
            trans_btn = gr.Button("Get Transaction History")
            trans_output = gr.Textbox(label="Transactions", interactive=False, lines=15)
            
            trans_btn.click(get_transactions_fn, inputs=[user_id_trans], outputs=trans_output)
    
    gr.Markdown("---")
    gr.Markdown("### ℹ️ Information")
    gr.Markdown("""
    - **Create Account**: Start with an initial deposit
    - **Deposit/Withdraw**: Add or remove funds from your account
    - **Buy/Sell**: Trade shares of available stocks
    - **Track Portfolio**: Monitor your holdings and total portfolio value
    - **Performance**: Track your profit/loss and see detailed reports
    - **Available Stocks**: RELIANCE, TCS, INFY
    """)

if __name__ == "__main__":
    demo.launch()