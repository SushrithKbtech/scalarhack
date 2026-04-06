BUGGY_CODE = """
class BankAccount:
    def __init__(self, balance=0):
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        self.balance -= amount
        return True

    def get_balance(self):
        return self.balance
""".strip()

BUG_REPORT = (
    "The BankAccount class has two bugs: deposits are being applied twice, "
    "and withdrawals don't check for sufficient funds."
)

TEST_CODE = """
from solution import BankAccount


def test_deposit_updates_balance_once():
    account = BankAccount(100)
    assert account.deposit(50) == 150


def test_no_double_deposit():
    account = BankAccount(20)
    account.deposit(5)
    assert account.get_balance() == 25


def test_overdraft_prevention():
    account = BankAccount(40)
    assert account.withdraw(50) is False
    assert account.get_balance() == 40


def test_normal_withdraw():
    account = BankAccount(100)
    assert account.withdraw(30) is True
    assert account.get_balance() == 70


def test_balance_accuracy_after_mixed_operations():
    account = BankAccount(20)
    account.deposit(5)
    account.withdraw(10)
    assert account.get_balance() == 15
""".strip()

MAX_STEPS = 5
STEP_MULTIPLIERS = [1.0, 0.85, 0.7, 0.6, 0.5]
