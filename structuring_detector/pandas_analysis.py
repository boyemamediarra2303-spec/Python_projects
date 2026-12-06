import pandas as pd
from exceptions import DataFormatError

required_columns = ["transaction_id", "account_id", "counterparty", "timestamp", "amount"]
def load_transactions_df(path):
    df= pd.read_csv(path)
    if not all(col in df.columns for col in required_columns):
        raise  DataFormatError('Invalid column names in the CSV file')
    df= df[required_columns].copy()
    df['timestamp']= pd.to_datetime(df['timestamp'])
    df['amount']= df['amount'].astype("float64")
    sorted_df= df.sort_values( by=['timestamp', 'transaction_id'], ascending= [True, True]).reset_index(drop = True)
    return sorted_df

def daily_totals(df):
    total = df["amount"].groupby([df["account_id"], df["timestamp"].dt.date]).sum().rename("total")
    return total

def rolling_structuring_accounts(df, threshold, window_hours = 24, min_count = 3):
    sub = df[df["amount"] < threshold].copy()
    if sub.empty:
        return set()
    sub = sub.sort_values(by= ["account_id", "timestamp", "transaction_id"])
    sub = sub.set_index("timestamp")
    rolled = sub.groupby("account_id").rolling(f"{window_hours}h", closed="both")["amount"]
    rolling_sum = rolled.sum()
    rolling_count = rolled.count()
    flagged = rolling_sum[(rolling_sum >= threshold) & (rolling_count >= min_count)]
    return set(flagged.index.get_level_values("account_id"))

def account_summary(df, alerts):
    summary = df.groupby("account_id")["amount"].agg(txn_count="count", total_amount="sum", max_amount="max")
    if alerts:
        account_alerts = pd.Series([a.account_id for a in alerts]).value_counts()
        summary["alert_count"]= account_alerts.reindex(summary.index, fill_value=0)
    else:
        summary["alert_count"] = 0
    summary["txn_count"] = summary["txn_count"].astype(int)
    summary["alert_count"] = summary["alert_count"].astype(int)
    df_sorted = summary.reset_index().sort_values(by = ["total_amount", "account_id"], ascending=[False, True]).set_index("account_id")
    return df_sorted
    