
import os

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from storage import load_transactions, REPORT_FOLDER


def personal_analytics(account):
    transactions = load_transactions()

    account_number = str(account["account_number"])

    # Keep only the logged-in user's transactions.
    personal_data = [
        transaction
        for transaction in transactions
        if (
            transaction["sender_account"] == account_number
            or transaction["receiver_account"] == account_number
        )
    ]

    if not personal_data:
        print("No transaction history available for analytics.")
        return

    df = pd.DataFrame(personal_data)

    # Convert numeric and date columns.
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    df = df.dropna(subset=["amount", "date"])
    df = df.drop_duplicates(subset=["transaction_id"])

    if df.empty:
        print("Not enough valid data for analytics.")
        return

    os.makedirs(REPORT_FOLDER, exist_ok=True)

    # Calculate the logged-in user's balance for each transaction.
    def get_personal_balance(row):
        if row["receiver_account"] == account_number:
            return pd.to_numeric(
                row["receiver_remaining_balance"], errors="coerce"
            )

        if row["sender_account"] == account_number:
            return pd.to_numeric(
                row["sender_remaining_balance"], errors="coerce"
            )

        return np.nan

    df["personal_balance"] = df.apply(
        get_personal_balance, axis=1
    )

    df = df.sort_values("date")

    # Chart 1: Personal balance over time.
    balance_data = df.dropna(subset=["personal_balance"])

    if not balance_data.empty:
        plt.figure(figsize=(9, 5))

        plt.plot(
            balance_data["date"],
            balance_data["personal_balance"],
            marker="o"
        )

        plt.title("Personal Balance Over Time")
        plt.xlabel("Date")
        plt.ylabel("Balance (Rs.)")
        plt.xticks(rotation=45)
        plt.tight_layout()

        plt.savefig(
            os.path.join(REPORT_FOLDER, "balance_over_time.png")
        )
        plt.show()
        plt.close()

    # Chart 2: Monthly deposits vs withdrawals.
    df["month"] = df["date"].dt.to_period("M").astype(str)

    monthly = df[
        df["transaction_type"].isin(["Deposit", "Withdrawal"])
    ].copy()

    if not monthly.empty:
        grouped = monthly.groupby(
            ["month", "transaction_type"]
        )["amount"].sum().unstack(fill_value=0)

        for transaction_type in ["Deposit", "Withdrawal"]:
            if transaction_type not in grouped.columns:
                grouped[transaction_type] = 0

        grouped = grouped[["Deposit", "Withdrawal"]]

        grouped.plot(kind="bar", figsize=(9, 5))

        plt.title("Monthly Deposits vs Withdrawals")
        plt.xlabel("Month")
        plt.ylabel("Amount (Rs.)")
        plt.xticks(rotation=45)
        plt.tight_layout()

        plt.savefig(
            os.path.join(REPORT_FOLDER, "monthly_transactions.png")
        )
        plt.show()
        plt.close()

    # Chart 3: Transaction amount distribution.
    plt.figure(figsize=(9, 5))

    plt.hist(df["amount"], bins=10, edgecolor="black")

    plt.title("Transaction Amount Distribution")
    plt.xlabel("Transaction Amount (Rs.)")
    plt.ylabel("Frequency")
    plt.tight_layout()

    plt.savefig(
        os.path.join(REPORT_FOLDER, "transaction_distribution.png")
    )
    plt.show()
    plt.close()

    # NumPy statistics.
    amounts = df["amount"].to_numpy()

    average = np.mean(amounts)
    standard_deviation = np.std(amounts)

    if standard_deviation > 0:
        outliers = amounts[
            np.abs(amounts - average) > 2 * standard_deviation
        ]
    else:
        outliers = np.array([])

    # Save personal analytics report.
    report_path = os.path.join(REPORT_FOLDER, "insights.txt")

    with open(report_path, "w", encoding="utf-8") as file:
        file.write("FINORA - Personal Banking Analytics\n")
        file.write("-----------------------------------\n")
        file.write(f"Account Number: {account_number}\n")
        file.write(f"Account Holder: {account['name']}\n")
        file.write(f"Total Transactions: {len(df)}\n")
        file.write(f"Average Transaction: Rs. {average:.2f}\n")
        file.write(
            f"Standard Deviation: Rs. {standard_deviation:.2f}\n"
        )
        file.write(f"Potential Outliers: {len(outliers)}\n")

    print("\nPersonal analytics generated successfully!")
    print(f"Reports saved in: {REPORT_FOLDER}")
