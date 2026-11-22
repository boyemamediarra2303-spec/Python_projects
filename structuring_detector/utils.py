import math
from exceptions import InvalidTransactionError
from transaction import Transaction
def parse_amount(text: str) -> float:
        # Remove any commas and convert to float
        if not isinstance(text,str):
                raise InvalidTransactionError
        cleaned_text= text.strip()
        upper_cleaned= cleaned_text.upper()
        for char in ['XOF', 'FCFA']:
                if upper_cleaned.endswith(char):
                        cleaned_text= cleaned_text[:-len(char)].strip()
                        break
        separators=[',', ' ', '\u00a0', '\u202f']
        for i in separators:
                cleaned_text= cleaned_text.replace(i,'')
        try:
                amount= float(cleaned_text)
        except ValueError:
                    raise InvalidTransactionError (f"Unable to parse {text} ")
        if  not math.isfinite(amount):
                raise InvalidTransactionError (f" Value must be finite got {text} ")
        return amount

def format_xof(amount):
        rounded_amount= round(amount)
        return f"{rounded_amount:,}".replace(",", " ") + " XOF"

def group_by_account(transactions: list[Transaction]) -> dict[str, list[Transaction]]:
    grouped_transactions = {}
    #Loop through the transactions and group them by account_id
    for transaction in transactions:
        account_id = transaction.account_id
        if account_id not in grouped_transactions:
            grouped_transactions[account_id] = []
        grouped_transactions[account_id].append(transaction)
    return grouped_transactions
def shared_counterparties(group_a: list[Transaction], group_b: list[Transaction]) -> set[str]:
    counterparties_a = {transaction.counterparty for transaction in group_a}
    counterparties_b = {transaction.counterparty for transaction in group_b}
    return counterparties_a.intersection(counterparties_b)
def top_accounts_by_volume(groups: dict[str, list[Transaction]], n: int) -> list[tuple[str, float]]:
    account_volumes = {}
    #Calculate the total volume for each account
    for account_id, transactions in groups.items():
        total_volume = sum(transaction.amount for transaction in transactions)
        account_volumes[account_id] = total_volume
    #Sort the accounts by volume and return the top n
        sorted_accounts = sorted(account_volumes.items(), key=lambda x: (-x[1], x[0]))
    return sorted_accounts[:n]