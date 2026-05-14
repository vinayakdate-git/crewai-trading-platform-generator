from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, Integer, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.exc import IntegrityError
import os

Base = declarative_base()

class UserAccount(Base):
    __tablename__ = 'user_accounts'
    
    user_id = Column(String, primary_key=True)
    balance = Column(Float, nullable=False)
    initial_deposit = Column(Float, nullable=False)
    transactions = relationship('Transaction', back_populates='user')


class Transaction(Base):
    __tablename__ = 'transactions'
    
    transaction_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey('user_accounts.user_id'), nullable=False)
    transaction_type = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    symbol = Column(String, nullable=True)
    quantity = Column(Integer, nullable=True)
    timestamp = Column(DateTime, nullable=False)
    user = relationship('UserAccount', back_populates='transactions')


def get_share_price(symbol: str) -> float:
    """
    Returns the current price of a share based on its symbol.
    Test implementation with fixed prices.
    """
    prices = {
        'RELIANCE': 2500.0,
        'TCS': 3500.0,
        'INFY': 1800.0
    }
    if symbol not in prices:
        raise ValueError(f"Unknown symbol: {symbol}")
    return prices[symbol]


class Account:
    """
    Account class for managing user trading accounts with SQLite persistence.
    """
    
    def __init__(self, db_path: str = 'trading_simulation.db'):
        """
        Initialize the Account system with database connection.
        """
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def create_account(self, user_id: str, initial_deposit: float) -> None:
        """
        Creates a new user account with the provided user ID and deposit.
        
        Args:
            user_id: Unique identifier for the user
            initial_deposit: Initial amount to deposit
            
        Raises:
            ValueError: If initial_deposit <= 0 or user already exists
        """
        if initial_deposit <= 0:
            raise ValueError("Initial deposit must be greater than 0")
        
        session = self.Session()
        try:
            existing_user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if existing_user:
                raise ValueError(f"Account with user_id '{user_id}' already exists")
            
            new_user = UserAccount(
                user_id=user_id,
                balance=initial_deposit,
                initial_deposit=initial_deposit
            )
            session.add(new_user)
            
            transaction = Transaction(
                user_id=user_id,
                transaction_type='Deposit',
                amount=initial_deposit,
                symbol=None,
                quantity=None,
                timestamp=datetime.now()
            )
            session.add(transaction)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def deposit(self, user_id: str, amount: float) -> None:
        """
        Adds funds to the user's account balance.
        
        Args:
            user_id: User identifier
            amount: Amount to deposit
            
        Raises:
            ValueError: If amount <= 0
            Exception: If user not found
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than 0")
        
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            user.balance += amount
            
            transaction = Transaction(
                user_id=user_id,
                transaction_type='Deposit',
                amount=amount,
                symbol=None,
                quantity=None,
                timestamp=datetime.now()
            )
            session.add(transaction)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def withdraw(self, user_id: str, amount: float) -> None:
        """
        Withdraws funds from the user's account balance.
        
        Args:
            user_id: User identifier
            amount: Amount to withdraw
            
        Raises:
            ValueError: If amount <= 0 or insufficient balance
            Exception: If user not found
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than 0")
        
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            if user.balance < amount:
                raise ValueError(f"Insufficient balance. Current balance: {user.balance}, Requested: {amount}")
            
            user.balance -= amount
            
            transaction = Transaction(
                user_id=user_id,
                transaction_type='Withdraw',
                amount=amount,
                symbol=None,
                quantity=None,
                timestamp=datetime.now()
            )
            session.add(transaction)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def buy_shares(self, user_id: str, symbol: str, quantity: int) -> None:
        """
        Purchases shares of a specified symbol.
        
        Args:
            user_id: User identifier
            symbol: Stock symbol
            quantity: Number of shares to buy
            
        Raises:
            ValueError: If quantity <= 0, insufficient funds, or user not found
        """
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        
        price = get_share_price(symbol)
        total_cost = price * quantity
        
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            if user.balance < total_cost:
                raise ValueError(f"Insufficient funds. Required: {total_cost}, Available: {user.balance}")
            
            user.balance -= total_cost
            
            transaction = Transaction(
                user_id=user_id,
                transaction_type='Buy',
                amount=total_cost,
                symbol=symbol,
                quantity=quantity,
                timestamp=datetime.now()
            )
            session.add(transaction)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def sell_shares(self, user_id: str, symbol: str, quantity: int) -> None:
        """
        Sells shares of a specified symbol.
        
        Args:
            user_id: User identifier
            symbol: Stock symbol
            quantity: Number of shares to sell
            
        Raises:
            ValueError: If quantity <= 0, insufficient shares, or user not found
        """
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        
        price = get_share_price(symbol)
        total_proceeds = price * quantity
        
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            holdings = self.get_holdings(user_id)
            current_holding = holdings.get(symbol, 0)
            
            if current_holding < quantity:
                raise ValueError(f"Insufficient shares. Owned: {current_holding}, Requested: {quantity}")
            
            user.balance += total_proceeds
            
            transaction = Transaction(
                user_id=user_id,
                transaction_type='Sell',
                amount=total_proceeds,
                symbol=symbol,
                quantity=quantity,
                timestamp=datetime.now()
            )
            session.add(transaction)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_holdings(self, user_id: str) -> dict:
        """
        Returns the current holdings of the user.
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary with symbol as key and quantity as value
        """
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            transactions = session.query(Transaction).filter_by(user_id=user_id).all()
            
            holdings = {}
            for trans in transactions:
                if trans.transaction_type == 'Buy':
                    holdings[trans.symbol] = holdings.get(trans.symbol, 0) + trans.quantity
                elif trans.transaction_type == 'Sell':
                    holdings[trans.symbol] = holdings.get(trans.symbol, 0) - trans.quantity
            
            return {symbol: qty for symbol, qty in holdings.items() if qty > 0}
        finally:
            session.close()
    
    def calculate_total_portfolio_value(self, user_id: str) -> float:
        """
        Calculates the total value of the user's portfolio.
        
        Args:
            user_id: User identifier
            
        Returns:
            Total portfolio value in currency units
        """
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            holdings = self.get_holdings(user_id)
            portfolio_value = 0.0
            
            for symbol, quantity in holdings.items():
                price = get_share_price(symbol)
                portfolio_value += price * quantity
            
            return portfolio_value
        finally:
            session.close()
    
    def calculate_profit_loss(self, user_id: str) -> float:
        """
        Calculates the profit or loss from the initial deposit.
        
        Args:
            user_id: User identifier
            
        Returns:
            Profit/loss amount (positive for profit, negative for loss)
        """
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            portfolio_value = self.calculate_total_portfolio_value(user_id)
            current_total_value = user.balance + portfolio_value
            
            profit_loss = current_total_value - user.initial_deposit
            return profit_loss
        finally:
            session.close()
    
    def get_profit_loss_report(self, user_id: str) -> dict:
        """
        Provides a detailed report on profit/loss status.
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary with profit/loss details
        """
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            portfolio_value = self.calculate_total_portfolio_value(user_id)
            profit_loss = self.calculate_profit_loss(user_id)
            
            return {
                'initial_deposit': user.initial_deposit,
                'current_balance': user.balance,
                'portfolio_value': portfolio_value,
                'total_value': user.balance + portfolio_value,
                'profit_loss': profit_loss,
                'profit_loss_percentage': (profit_loss / user.initial_deposit * 100) if user.initial_deposit > 0 else 0
            }
        finally:
            session.close()
    
    def list_transactions(self, user_id: str) -> list:
        """
        Returns a list of all transactions for the user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of transaction dictionaries
        """
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            transactions = session.query(Transaction).filter_by(user_id=user_id).order_by(Transaction.timestamp).all()
            
            result = []
            for trans in transactions:
                result.append({
                    'transaction_id': trans.transaction_id,
                    'transaction_type': trans.transaction_type,
                    'amount': trans.amount,
                    'symbol': trans.symbol,
                    'quantity': trans.quantity,
                    'timestamp': trans.timestamp.isoformat()
                })
            
            return result
        finally:
            session.close()
    
    def get_account_balance(self, user_id: str) -> float:
        """
        Returns the current account balance for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            Current account balance
        """
        session = self.Session()
        try:
            user = session.query(UserAccount).filter_by(user_id=user_id).first()
            if not user:
                raise ValueError(f"User '{user_id}' not found")
            
            return user.balance
        finally:
            session.close()


if __name__ == '__main__':
    db_file = 'test_trading.db'
    if os.path.exists(db_file):
        os.remove(db_file)
    
    account_system = Account(db_file)
    
    try:
        account_system.create_account('user1', 10000.0)
        print("✓ Account created for user1 with initial deposit of 10000")
        
        account_system.deposit('user1', 5000.0)
        print("✓ Deposited 5000 to user1")
        
        account_system.buy_shares('user1', 'RELIANCE', 2)
        print("✓ Bought 2 RELIANCE shares")
        
        account_system.buy_shares('user1', 'TCS', 1)
        print("✓ Bought 1 TCS share")
        
        holdings = account_system.get_holdings('user1')
        print(f"✓ Holdings: {holdings}")
        
        balance = account_system.get_account_balance('user1')
        print(f"✓ Current balance: {balance}")
        
        portfolio_value = account_system.calculate_total_portfolio_value('user1')
        print(f"✓ Portfolio value: {portfolio_value}")
        
        profit_loss = account_system.calculate_profit_loss('user1')
        print(f"✓ Profit/Loss: {profit_loss}")
        
        report = account_system.get_profit_loss_report('user1')
        print(f"✓ P&L Report: {report}")
        
        account_system.sell_shares('user1', 'RELIANCE', 1)
        print("✓ Sold 1 RELIANCE share")
        
        transactions = account_system.list_transactions('user1')
        print(f"✓ Transactions ({len(transactions)} total):")

        for txn in transactions: print(txn)
        
    except Exception as e: print(f"Error: {e}")