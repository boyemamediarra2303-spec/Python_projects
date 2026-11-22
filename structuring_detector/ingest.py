import csv
from exceptions import DataFormatError, InvalidTransactionError
from transaction import Transaction

def load_transactions(path: str) -> list[Transaction]:
    required_headers= {"transaction_id", "account_id", "counterparty", "timestamp", "amount"}
    transactions = []
    #Open and read files, encode 
    with open(path, mode="r", encoding="utf-8", newline = "") as file:
        reader = csv.DictReader(file)
    #Error handlng, for missing headers
        if not reader.fieldnames or not required_headers.issubset(set(reader.fieldnames)):
            raise DataFormatError("Missing required headers in the CSV file.")
        #counting from 1 and loading the data 
        for row_num, row in enumerate(reader, start=1):
            try:
                transaction = Transaction.from_row(row)
                transactions.append(transaction)
            except InvalidTransactionError as e:
                raise InvalidTransactionError(f"Invalid transaction data at row {row_num}: {e}") from e
    return transactions
