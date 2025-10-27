import pandas as pd
import requests
import uuid
from datetime import datetime
import time
import argparse

COLLECTOR_URL = 'http://localhost:3000/track'

# Expected OnlineRetail.csv columns include: InvoiceNo, StockCode (product_id), Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country

def replay(csv_path: str, rate_per_sec: float = 5.0, max_rows: int | None = None):
    df = pd.read_csv(csv_path, encoding_errors='ignore')
    if max_rows:
        df = df.head(max_rows)

    delay = 1.0 / max(rate_per_sec, 0.1)

    for _, row in df.iterrows():
        product_id = str(row.get('StockCode', 'UNKNOWN'))
        price = float(row.get('UnitPrice', 0.0))
        event = {
            "event_type": "view_product",
            "user_id": f"user_{uuid.uuid4().hex[:8]}",
            "session_id": str(uuid.uuid4()),
            "product_id": product_id,
            "category": None,
            "price": price,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": {
                "source": "csv_replay",
                "invoice": str(row.get('InvoiceNo', '')),
                "country": str(row.get('Country', '')),
            },
        }
        try:
            r = requests.post(COLLECTOR_URL, json=event, timeout=5)
            if r.status_code not in (204, 200):
                print('post error', r.status_code)
        except Exception as e:
            print('request failed', e)
        time.sleep(delay)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', default=r"C:\\Users\\Lenovo\\Downloads\\archive (30)\\OnlineRetail.csv")
    parser.add_argument('--rate', type=float, default=5.0, help='events per second')
    parser.add_argument('--max', type=int, default=None, help='max rows to replay')
    args = parser.parse_args()

    replay(args.csv, args.rate, args.max)
