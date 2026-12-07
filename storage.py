
import json
import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FOLDER = os.path.join(BASE_DIR, "data")
REPORT_FOLDER = os.path.join(BASE_DIR, "reports")

ACCOUNTS_FILE = os.path.join(DATA_FOLDER, "accounts.json")
TRANSACTIONS_FILE = os.path.join(DATA_FOLDER, "transactions.csv")

TRANSACTION_FIELDS = [
    "transaction_id",
    "sender_account",
    "sender_name",
    "receiver_account",
    "receiver_name",
    "date",
    "transaction_type",
    "amount",
    "sender_remaining_balance",
    "receiver_remaining_balance"
]


def create_folders():
    os.makedirs(DATA_FOLDER, exist_ok=True)
    os.makedirs(REPORT_FOLDER, exist_ok=True)


def load_accounts():
    create_folders()

    if not os.path.exists(ACCOUNTS_FILE):
        return []

    try:
        with open(ACCOUNTS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        print("Warning: Accounts file could not be read.")
        return []


def save_accounts(accounts):
    create_folders()

    with open(ACCOUNTS_FILE, "w", encoding="utf-8") as file:
        json.dump(accounts, file, indent=4)


def migrate_transaction_data(rows):
    migrated_rows = []

    for row in rows:
        transaction_type = row.get("transaction_type", "")

        sender_balance = row.get("sender_remaining_balance", "")
        receiver_balance = row.get("receiver_remaining_balance", "")

        # Support the older CSV format.
        old_balance = row.get("remaining_balance", "")

        if old_balance:
            if transaction_type == "Withdrawal":
                sender_balance = sender_balance or old_balance

            elif transaction_type in ("Deposit", "Interest"):
                receiver_balance = receiver_balance or old_balance

            elif transaction_type == "Transfer":
                sender_balance = sender_balance or old_balance

        migrated_rows.append({
            "transaction_id": row.get("transaction_id", ""),
            "sender_account": row.get("sender_account", ""),
            "sender_name": row.get("sender_name", ""),
            "receiver_account": row.get("receiver_account", ""),
            "receiver_name": row.get("receiver_name", ""),
            "date": row.get("date", ""),
            "transaction_type": transaction_type,
            "amount": row.get("amount", ""),
            "sender_remaining_balance": sender_balance,
            "receiver_remaining_balance": receiver_balance
        })

    return migrated_rows


def load_transactions():
    create_folders()

    if not os.path.exists(TRANSACTIONS_FILE):
        return []

    try:
        with open(
            TRANSACTIONS_FILE,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:
            reader = csv.DictReader(file)
            rows = list(reader)
            old_fields = reader.fieldnames or []

        migrated_rows = migrate_transaction_data(rows)

        # Rewrite file if it uses the old CSV structure.
        if old_fields != TRANSACTION_FIELDS:
            save_all_transactions(migrated_rows)

        return migrated_rows

    except (OSError, csv.Error):
        print("Warning: Transaction history could not be read.")
        return []


def save_all_transactions(transactions):
    create_folders()

    with open(
        TRANSACTIONS_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=TRANSACTION_FIELDS
        )

        writer.writeheader()

        for transaction in transactions:
            writer.writerow({
                field: transaction.get(field, "")
                for field in TRANSACTION_FIELDS
            })


def save_transaction(transaction):
    create_folders()

    # Ensure old transaction files are migrated first.
    existing_transactions = load_transactions()
    existing_transactions.append(transaction)

    save_all_transactions(existing_transactions)
