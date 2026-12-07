
class Account:
    def __init__(
        self, name, age, mobile, pin, account_number, balance=0
    ):
        self.name = name
        self.age = age
        self.mobile = mobile
        self.__pin = pin
        self.account_number = account_number
        self.balance = float(balance)

    def verify_pin(self, entered_pin):
        return self.__pin == entered_pin

    def display_details(self):
        print("\n------ ACCOUNT DETAILS ------")
        print(f"Name: {self.name}")
        print(f"Account Number: {self.account_number}")
        print(f"Account Type: {self.account_type}")
        print(f"Balance: Rs. {self.balance:.2f}")


class SavingsAccount(Account):
    account_type = "Savings"

    def __init__(
        self, name, age, mobile, pin, account_number, balance=0
    ):
        super().__init__(
            name, age, mobile, pin, account_number, balance
        )
        self.interest_rate = 0.04
        self.last_interest_date = None

    def calculate_interest(self):
        return round(self.balance * self.interest_rate / 12, 2)


class CurrentAccount(Account):
    account_type = "Current"
    overdraft_limit = 3000

    def calculate_interest(self):
        return 0


class InsufficientBalanceError(Exception):
    pass
