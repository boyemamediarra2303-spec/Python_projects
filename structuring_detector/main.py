import pandas as pd
from exceptions import ComplianceError
from ingest import load_transactions
from detector import StructuringDetector
from pandas_analysis import account_summary
from statistical_tests import bunching_test
from visuals import plot_account_timeline, plot_bunching_histogram, save_figure

txns = None
detector = None
alerts = None
THRESHOLD = 10_000_000
if __name__ == "__main__":
    while True:
        print("\n--- Structuring Detector --- " \
        "1) Load CSV and run detection  " \
        "2) Show all alerts " \
        "3) Review next alert  " \
        "4) Show account summary  " \
        "5) Run bunching test  " \
        "6) Save charts  " \
        "7) Exit.")
        choice = input("Enter your choice: ").strip()

        if choice == "7":
            print("Exiting the Structuring Detector. Goodbye!")
            break
        elif choice == "1":
            path = input("CSV path [data/transactions.csv]: ").strip() or "data/transactions.csv"
            try:
                loaded= load_transactions(path)
                det = StructuringDetector(threshold=THRESHOLD)
                found = det.process(loaded)
                txns, detector, alerts = loaded, det, found
                print(f"Loaded {len(txns)} transactions and found {len(alerts)} alerts.")
            except (FileNotFoundError, ComplianceError) as e:
                print(f"Error: {e}")
        elif choice in ("2", "3", "4", "5", "6"):
            if txns is None:
                print ("No data loaded. Please run option 1 first.")
                continue
            try:
                if choice == "2":
                    for alert in alerts:
                        print(alert)
                elif choice == "3":
                    print(detector.next_alert_for_review())
                elif choice == "4":
                    df = pd.DataFrame([{"account_id": t.account_id, "amount": t.amount} for t in txns])
                    print(account_summary(df, alerts))
                elif choice == "5":
                    res = bunching_test([t.amount for t in txns], THRESHOLD)
                    print(res)
                elif choice == "6":
                    alert_accounts = {a.account_id for a in alerts}
                    for acc in alert_accounts:
                        fig, _ = plot_account_timeline(txns, acc, THRESHOLD, alerts)
                        save_figure(fig, f"output/timeline_{acc}.png")
                    fig, _ = plot_bunching_histogram([t.amount for t in txns], THRESHOLD)
                    save_figure(fig, "output/bunching_histogram.png")
                    print("Charts saved to output/.")
            except (FileNotFoundError, ComplianceError) as e:
                print(f"Error: {e}")
        else:
            print("Invalid choice. Please enter a number from 1 to 7.")
