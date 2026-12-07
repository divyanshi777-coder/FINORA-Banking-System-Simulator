
from datetime import datetime
import uuid

from models import InsufficientBalanceError
from storage import save_accounts, save_transaction


def generate_transaction_id():
    return "FIN" + uuid.uuid4().hex[:8].upper()


def find_account(accounts, account_number):
    for account in accounts:
        if str(account["account_number"]) == str(account_number):
            return account

    return None


def validate_amount(amount):
    try:
        amount = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Please enter a valid numeric amount.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    return round(amount, 2)

def verify_account_pin(account):
    entered_pin = input("Enter your 4-digit PIN: ").strip()

    if entered_pin != str(account["pin"]):
        print("Incorrect PIN! Transaction cancelled.")
        return False

    return True


def record_transaction(accounts, sender, receiver, transaction_type, amount):
    transaction = {
        "transaction_id": generate_transaction_id(),
        "sender_account": (
            str(sender["account_number"]) if sender else "BANK"
        ),
        "sender_name": sender["name"] if sender else "FINORA",
        "receiver_account": (
            str(receiver["account_number"]) if receiver else "BANK"
        ),
        "receiver_name": receiver["name"] if receiver else "FINORA",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_type": transaction_type,
        "amount": f"{amount:.2f}",
        "sender_remaining_balance": (
            f"{sender['balance']:.2f}" if sender else ""
        ),
        "receiver_remaining_balance": (
            f"{receiver['balance']:.2f}" if receiver else ""
        )
    }

    # Save the account data and transaction history.
    save_accounts(accounts)
    save_transaction(transaction)

    print("\nTransaction successful!")
    print(f"Transaction ID: {transaction['transaction_id']}")
    print(f"Transaction Type: {transaction_type}")
    print(f"Amount: Rs. {amount:.2f}")

    if sender:
        print(f"Updated Balance: Rs. {sender['balance']:.2f}")
    elif receiver:
        print(f"Updated Balance: Rs. {receiver['balance']:.2f}")

    print(f"Date: {transaction['date']}")


def deposit(accounts, account, amount):
    if not verify_account_pin(account):
        return

    amount = validate_amount(amount)

    old_balance = account["balance"]
    account["balance"] = round(old_balance + amount, 2)

    try:
        record_transaction(
            accounts, None, account, "Deposit", amount
        )
    except Exception:
        account["balance"] = old_balance
        save_accounts(accounts)
        raise



def withdraw(accounts, account, amount):
    if not verify_account_pin(account):
        return

    amount = validate_amount(amount)

    if amount is None:
        print("Invalid amount. Please enter a positive number.")
        return

    account_type = account["account_type"]
    overdraft_limit = 3000 if account_type == "Current" else 0

    available_balance = account["balance"] + overdraft_limit

    if amount > available_balance:
        raise InsufficientBalanceError(
            "Insufficient balance. Available balance including "
            "overdraft: Rs. {:.2f}".format(available_balance)
        )

    old_balance = account["balance"]
    account["balance"] = round(old_balance - amount, 2)

    try:
        record_transaction(
            accounts, account, None, "Withdrawal", amount
        )
    except Exception:
        account["balance"] = old_balance
        save_accounts(accounts)
        raise


def transfer(accounts, sender, receiver_account_number, amount, entered_pin):
    if not sender["pin"] == entered_pin:
        print("Incorrect PIN. Transfer cancelled.")
        return

    receiver = find_account(accounts, receiver_account_number)

    if receiver is None:
        print("Receiver account not found.")
        return

    if str(sender["account_number"]) == str(receiver["account_number"]):
        print("You cannot transfer money to your own account.")
        return

    amount = validate_amount(amount)

    overdraft_limit = (
        3000 if sender["account_type"] == "Current" else 0
    )

    available_balance = sender["balance"] + overdraft_limit

    if amount > available_balance:
        raise InsufficientBalanceError(
            "Insufficient balance for this transfer."
        )

    old_sender_balance = sender["balance"]
    old_receiver_balance = receiver["balance"]

    sender["balance"] = round(sender["balance"] - amount, 2)
    receiver["balance"] = round(receiver["balance"] + amount, 2)

    try:
        record_transaction(
            accounts, sender, receiver, "Transfer", amount
        )
    except Exception:
        sender["balance"] = old_sender_balance
        receiver["balance"] = old_receiver_balance
        save_accounts(accounts)
        raise


def calculate_monthly_interest(accounts, account):
    if account["account_type"] != "Savings":
        print("Current Account does not earn interest.")
        return

    today = datetime.now().date()

    last_interest_date = account.get("last_interest_date")

    current_month = today.strftime("%Y-%m")

    if last_interest_date == current_month:
        print("Interest for this month has already been credited.")
        return

    # Credit interest only on the first day of a month.
    if today.day != 1:
        print("Monthly interest will be credited on the first day "
              "of the next month.")
        return

    interest = round(account["balance"] * 0.04 / 12, 2)

    if interest <= 0:
        print("No interest to credit.")
        return

    old_balance = account["balance"]

    account["balance"] = round(account["balance"] + interest, 2)
    account["last_interest_date"] = current_month

    try:
        record_transaction(
            accounts, None, account, "Interest", interest
        )
    except Exception:
        account["balance"] = old_balance
        account["last_interest_date"] = last_interest_date
        save_accounts(accounts)
        raise
