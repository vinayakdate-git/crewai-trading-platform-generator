import unittest
import os
import tempfile
from datetime import datetime
from accounts import Account, UserAccount, Transaction, Base, get_share_price


class TestGetSharePrice(unittest.TestCase):
    """Test cases for the get_share_price function."""
    
    def test_get_share_price_reliance(self):
        """Test getting price for RELIANCE stock."""
        price = get_share_price('RELIANCE')
        self.assertEqual(price, 2500.0)
    
    def test_get_share_price_tcs(self):
        """Test getting price for TCS stock."""
        price = get_share_price('TCS')
        self.assertEqual(price, 3500.0)
    
    def test_get_share_price_infy(self):
        """Test getting price for INFY stock."""
        price = get_share_price('INFY')
        self.assertEqual(price, 1800.0)
    
    def test_get_share_price_unknown_symbol(self):
        """Test getting price for unknown symbol raises ValueError."""
        with self.assertRaises(ValueError) as context:
            get_share_price('UNKNOWN')
        self.assertIn("Unknown symbol", str(context.exception))


class TestAccountCreation(unittest.TestCase):
    """Test cases for account creation."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.account = Account(self.db_path)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_create_account_success(self):
        """Test successful account creation."""
        self.account.create_account('user1', 1000.0)
        balance = self.account.get_account_balance('user1')
        self.assertEqual(balance, 1000.0)
    
    def test_create_account_zero_deposit(self):
        """Test account creation with zero deposit raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.create_account('user1', 0)
        self.assertIn("Initial deposit must be greater than 0", str(context.exception))
    
    def test_create_account_negative_deposit(self):
        """Test account creation with negative deposit raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.create_account('user1', -100.0)
        self.assertIn("Initial deposit must be greater than 0", str(context.exception))
    
    def test_create_duplicate_account(self):
        """Test creating duplicate account raises ValueError."""
        self.account.create_account('user1', 1000.0)
        with self.assertRaises(ValueError) as context:
            self.account.create_account('user1', 2000.0)
        self.assertIn("already exists", str(context.exception))
    
    def test_create_multiple_accounts(self):
        """Test creating multiple accounts."""
        self.account.create_account('user1', 1000.0)
        self.account.create_account('user2', 2000.0)
        self.account.create_account('user3', 3000.0)
        
        balance1 = self.account.get_account_balance('user1')
        balance2 = self.account.get_account_balance('user2')
        balance3 = self.account.get_account_balance('user3')
        
        self.assertEqual(balance1, 1000.0)
        self.assertEqual(balance2, 2000.0)
        self.assertEqual(balance3, 3000.0)
    
    def test_create_account_initial_transaction(self):
        """Test that initial deposit creates a transaction."""
        self.account.create_account('user1', 1000.0)
        transactions = self.account.list_transactions('user1')
        
        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0]['transaction_type'], 'Deposit')
        self.assertEqual(transactions[0]['amount'], 1000.0)


class TestDeposit(unittest.TestCase):
    """Test cases for deposit functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.account = Account(self.db_path)
        self.account.create_account('user1', 1000.0)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_deposit_success(self):
        """Test successful deposit."""
        self.account.deposit('user1', 500.0)
        balance = self.account.get_account_balance('user1')
        self.assertEqual(balance, 1500.0)
    
    def test_deposit_multiple_times(self):
        """Test multiple deposits."""
        self.account.deposit('user1', 500.0)
        self.account.deposit('user1', 300.0)
        self.account.deposit('user1', 200.0)
        balance = self.account.get_account_balance('user1')
        self.assertEqual(balance, 2000.0)
    
    def test_deposit_zero_amount(self):
        """Test deposit with zero amount raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.deposit('user1', 0)
        self.assertIn("Deposit amount must be greater than 0", str(context.exception))
    
    def test_deposit_negative_amount(self):
        """Test deposit with negative amount raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.deposit('user1', -100.0)
        self.assertIn("Deposit amount must be greater than 0", str(context.exception))
    
    def test_deposit_nonexistent_user(self):
        """Test deposit for nonexistent user raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.deposit('nonexistent_user', 100.0)
        self.assertIn("not found", str(context.exception))
    
    def test_deposit_creates_transaction(self):
        """Test that deposit creates a transaction record."""
        self.account.deposit('user1', 500.0)
        transactions = self.account.list_transactions('user1')
        
        self.assertEqual(len(transactions), 2)
        self.assertEqual(transactions[1]['transaction_type'], 'Deposit')
        self.assertEqual(transactions[1]['amount'], 500.0)


class TestWithdraw(unittest.TestCase):
    """Test cases for withdrawal functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.account = Account(self.db_path)
        self.account.create_account('user1', 1000.0)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_withdraw_success(self):
        """Test successful withdrawal."""
        self.account.withdraw('user1', 300.0)
        balance = self.account.get_account_balance('user1')
        self.assertEqual(balance, 700.0)
    
    def test_withdraw_multiple_times(self):
        """Test multiple withdrawals."""
        self.account.withdraw('user1', 200.0)
        self.account.withdraw('user1', 300.0)
        balance = self.account.get_account_balance('user1')
        self.assertEqual(balance, 500.0)
    
    def test_withdraw_zero_amount(self):
        """Test withdrawal with zero amount raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.withdraw('user1', 0)
        self.assertIn("Withdrawal amount must be greater than 0", str(context.exception))
    
    def test_withdraw_negative_amount(self):
        """Test withdrawal with negative amount raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.withdraw('user1', -100.0)
        self.assertIn("Withdrawal amount must be greater than 0", str(context.exception))
    
    def test_withdraw_insufficient_balance(self):
        """Test withdrawal with insufficient balance raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.withdraw('user1', 1500.0)
        self.assertIn("Insufficient balance", str(context.exception))
    
    def test_withdraw_exact_balance(self):
        """Test withdrawal of exact balance amount."""
        self.account.withdraw('user1', 1000.0)
        balance = self.account.get_account_balance('user1')
        self.assertEqual(balance, 0.0)
    
    def test_withdraw_nonexistent_user(self):
        """Test withdrawal for nonexistent user raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.withdraw('nonexistent_user', 100.0)
        self.assertIn("not found", str(context.exception))
    
    def test_withdraw_creates_transaction(self):
        """Test that withdrawal creates a transaction record."""
        self.account.withdraw('user1', 200.0)
        transactions = self.account.list_transactions('user1')
        
        self.assertEqual(len(transactions), 2)
        self.assertEqual(transactions[1]['transaction_type'], 'Withdraw')
        self.assertEqual(transactions[1]['amount'], 200.0)


class TestBuyShares(unittest.TestCase):
    """Test cases for buying shares."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.account = Account(self.db_path)
        self.account.create_account('user1', 10000.0)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_buy_shares_success(self):
        """Test successful share purchase."""
        self.account.buy_shares('user1', 'RELIANCE', 2)
        holdings = self.account.get_holdings('user1')
        
        self.assertEqual(holdings['RELIANCE'], 2)
        balance = self.account.get_account_balance('user1')
        self.assertEqual(balance, 10000.0 - (2500.0 * 2))
    
    def test_buy_multiple_different_shares(self):
        """Test buying multiple different shares."""
        self.account.buy_shares('user1', 'RELIANCE', 2)
        self.account.buy_shares('user1', 'TCS', 1)
        self.account.buy_shares('user1', 'INFY', 3)
        
        holdings = self.account.get_holdings('user1')
        
        self.assertEqual(holdings['RELIANCE'], 2)
        self.assertEqual(holdings['TCS'], 1)
        self.assertEqual(holdings['INFY'], 3)
    
    def test_buy_same_shares_multiple_times(self):
        """Test buying same shares multiple times."""
        self.account.buy_shares('user1', 'RELIANCE', 2)
        self.account.buy_shares('user1', 'RELIANCE', 3)
        
        holdings = self.account.get_holdings('user1')
        self.assertEqual(holdings['RELIANCE'], 5)
    
    def test_buy_zero_quantity(self):
        """Test buying zero shares raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('user1', 'RELIANCE', 0)
        self.assertIn("Quantity must be greater than 0", str(context.exception))
    
    def test_buy_negative_quantity(self):
        """Test buying negative shares raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('user1', 'RELIANCE', -5)
        self.assertIn("Quantity must be greater than 0", str(context.exception))
    
    def test_buy_insufficient_funds(self):
        """Test buying shares with insufficient funds raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('user1', 'RELIANCE', 10)
        self.assertIn("Insufficient funds", str(context.exception))
    
    def test_buy_nonexistent_user(self):
        """Test buying shares for nonexistent user raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('nonexistent_user', 'RELIANCE', 1)
        self.assertIn("not found", str(context.exception))
    
    def test_buy_unknown_symbol(self):
        """Test buying unknown symbol raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('user1', 'UNKNOWN', 1)
        self.assertIn("Unknown symbol", str(context.exception))
    
    def test_buy_creates_transaction(self):
        """Test that purchase creates a transaction record."""
        self.account.buy_shares('user1', 'RELIANCE', 2)
        transactions = self.account.list_transactions('user1')
        
        buy_transaction = [t for t in transactions if t['transaction_type'] == 'Buy'][0]
        self.assertEqual(buy_transaction['symbol'], 'RELIANCE')
        self.assertEqual(buy_transaction['quantity'], 2)
        self.assertEqual(buy_transaction['amount'], 5000.0)


class TestSellShares(unittest.TestCase):
    """Test cases for selling shares."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.account = Account(self.db_path)
        self.account.create_account('user1', 20000.0)
        self.account.buy_shares('user1', 'RELIANCE', 5)
        self.account.buy_shares('user1', 'TCS', 3)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_sell_shares_success(self):
        """Test successful share sale."""
        initial_balance = self.account.get_account_balance('user1')
        self.account.sell_shares('user1', 'RELIANCE', 2)
        
        holdings = self.account.get_holdings('user1')
        self.assertEqual(holdings['RELIANCE'], 3)
        
        new_balance = self.account.get_account_balance('user1')
        self.assertEqual(new_balance, initial_balance + (2500.0 * 2))
    
    def test_sell_all_shares(self):
        """Test selling all shares of a symbol."""
        self.account.sell_shares('user1', 'RELIANCE', 5)
        
        holdings = self.account.get_holdings('user1')

        self.assertNotIn('RELIANCE', holdings)