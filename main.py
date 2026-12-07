from datetime import datetime

from models import InsufficientBalanceError
from storage import load_accounts, save_accounts, load_transactions

from banking import (
    deposit,
    withdraw,
    transfer,
    find_account,
    calculate_monthly_interest
)

from analysis import personal_analytics


def generate_account_number(accounts):
    if not accounts:
        return 100001

    existing_numbers = [
        int(account["account_number"]) for account in accounts
    ]

    return max(existing_numbers) + 1


def create_account(accounts):
    print("\n========== CREATE NEW ACCOUNT ==========")

    name = input("Enter Full Name: ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    try:
        age = int(input("Enter Age: "))

        if age < 18:
            print("Minimum age for opening an account is 18.")
            return

        mobile = input("Enter 10-digit Mobile Number: ").strip()

        if not mobile.isdigit() or len(mobile) != 10:
            print("Please enter a valid 10-digit mobile number.")
            return

        pin = input("Create a 4-digit PIN: ").strip()

        if not pin.isdigit() or len(pin) != 4:
            print("PIN must contain exactly 4 digits.")
            return

        print("\nSelect Account Type:")
        print("1. Savings Account")
        print("2. Current Account")

        account_choice = input("Enter choice: ").strip()

        if account_choice == "1":
            account_type = "Savings"
        elif account_choice == "2":
            account_type = "Current"
        else:
            print("Invalid account type.")
            return

        initial_deposit = float(
            input("Enter Initial Deposit (Rs.): ")
        )

        if initial_deposit < 0:
            print("Initial deposit cannot be negative.")
            return

    except ValueError:
        print("Please enter valid numeric details.")
        return

    account_number = generate_account_number(accounts)

    account = {
        "name": name,
        "age": age,
        "mobile": mobile,
        "pin": pin,
        "account_number": account_number,
        "account_type": account_type,
        "balance": round(initial_deposit, 2),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "last_interest_date": None
    }

    accounts.append(account)

    try:
        save_accounts(accounts)
    except OSError as error:
        accounts.pop()
        print(f"Could not save account: {error}")
        return

    print("\nAccount created successfully!")
    print(f"Account Holder: {name}")
    print(f"Account Number: {account_number}")
    print(f"Account Type: {account_type}")
    print(f"Initial Balance: Rs. {initial_deposit:.2f}")


def login(accounts):
    print("\n========== ACCOUNT LOGIN ==========")

    for attempt in range(3):
        account_number = input("Enter Account Number: ").strip()
        pin = input("Enter 4-digit PIN: ").strip()

        account = find_account(accounts, account_number)

        if account and account["pin"] == pin:
            print(f"\nWelcome, {account['name']}!")
            return account

        remaining_attempts = 2 - attempt

        if remaining_attempts > 0:
            print(
                f"Invalid account number or PIN. "
                f"Attempts left: {remaining_attempts}"
            )

    print("Maximum login attempts reached.")
    return None


def show_history(account):
    transactions = load_transactions()
    account_number = str(account["account_number"])

    personal_transactions = [
        transaction
        for transaction in transactions
        if (
            transaction["sender_account"] == account_number
            or transaction["receiver_account"] == account_number
        )
    ]

    if not personal_transactions:
        print("\nNo transactions found.")
        return

    personal_transactions.sort(
        key=lambda transaction: transaction["date"],
        reverse=True
    )

    print("\n========== TRANSACTION HISTORY ==========")

    for transaction in personal_transactions:
        transaction_type = transaction["transaction_type"]

        if transaction_type == "Transfer":
            if transaction["sender_account"] == account_number:
                display_type = "Transfer (Sent)"
                remaining_balance = transaction[
                    "sender_remaining_balance"
                ]
                other_person = transaction["receiver_name"]
                other_label = "Receiver"

            else:
                display_type = "Transfer (Received)"
                remaining_balance = transaction[
                    "receiver_remaining_balance"
                ]
                other_person = transaction["sender_name"]
                other_label = "Sender"

        elif transaction_type == "Deposit":
            display_type = "Deposit"
            remaining_balance = transaction[
                "receiver_remaining_balance"
            ]
            other_person = "FINORA"
            other_label = "Source"

        elif transaction_type == "Withdrawal":
            display_type = "Withdrawal"
            remaining_balance = transaction[
                "sender_remaining_balance"
            ]
            other_person = "FINORA"
            other_label = "Destination"

        elif transaction_type == "Interest":
            display_type = "Interest"
            remaining_balance = transaction[
                "receiver_remaining_balance"
            ]
            other_person = "FINORA"
            other_label = "Source"

        else:
            display_type = transaction_type
            remaining_balance = ""
            other_person = ""
            other_label = "Other"

        print("\n----------------------------------------")
        print(f"Transaction ID: {transaction['transaction_id']}")
        print(f"Type: {display_type}")
        print(f"Amount: Rs. {float(transaction['amount']):.2f}")
        print(f"Date: {transaction['date']}")
        print(f"{other_label}: {other_person}")

        if remaining_balance:
            print(
                f"Remaining Balance: Rs. "
                f"{float(remaining_balance):.2f}"
            )
        else:
            print("Remaining Balance: Not available")


def banking_menu(accounts, account):
    while True:
        print("\n========== FINORA DASHBOARD ==========")
        print(f"Welcome: {account['name']}")
        print(f"Account Number: {account['account_number']}")
        print(f"Account Type: {account['account_type']}")
        print(f"Current Balance: Rs. {account['balance']:.2f}")

        print("\n1. Deposit Money")
        print("2. Withdraw Money")
        print("3. Transfer Money")
        print("4. Transaction History")
        print("5. Personal Banking Analytics")
        print("6. Calculate Monthly Interest")
        print("7. Logout")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                amount = input("Enter deposit amount: ")
                deposit(accounts, account, amount)

            elif choice == "2":
                amount = input("Enter withdrawal amount: ")
                withdraw(accounts, account, amount)

            elif choice == "3":
                receiver_number = input(
                    "Enter Receiver Account Number: "
                ).strip()

                amount = input("Enter transfer amount: ")
                pin = input("Enter your PIN to confirm transfer: ")

                transfer(
                    accounts,
                    account,
                    receiver_number,
                    amount,
                    pin
                )

            elif choice == "4":
                show_history(account)

            elif choice == "5":
                personal_analytics(account)

            elif choice == "6":
                calculate_monthly_interest(accounts, account)

            elif choice == "7":
                print("Logged out successfully.")
                break

            else:
                print("Invalid choice. Please try again.")

        except ValueError as error:
            print(f"\n{error}")

        except InsufficientBalanceError as error:
            print(f"\n{error}")

        except OSError as error:
            print(f"\nFile or storage error: {error}")

        except Exception as error:
            print(f"\nUnexpected error: {error}")


def about_finora():
    print("\n========== ABOUT FINORA ==========")
    print("FINORA is a Python-based banking simulation system.")
    print("It supports Savings and Current Accounts.")
    print("Users can deposit, withdraw and transfer money.")
    print("It also provides personal banking analytics.")
    print("FINORA is an educational project.")


def main():
    accounts = load_accounts()

    while True:
        print("\n========== FINORA BANKING SYSTEM ==========")
        print("1. Create New Account")
        print("2. Login to Account")
        print("3. About FINORA")
        print("4. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            create_account(accounts)

        elif choice == "2":
            account = login(accounts)

            if account:
                banking_menu(accounts, account)

        elif choice == "3":
            about_finora()

        elif choice == "4":
            print("Thank you for using FINORA!")
            break

        else:
            print("Invalid choice. Please select 1 to 4.")


if __name__ == "__main__":
    main()
