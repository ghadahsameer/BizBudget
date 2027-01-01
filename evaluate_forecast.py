"""Compare the forecast methods with the naive baseline on the demo data.

Run:  python seed.py   then   python evaluate_forecast.py
"""
from app.analytics import evaluate_forecast
from app.db import get_db_connection

DEMO_EMAIL = "demo@bizbudget.com"


def monthly_totals(connection, kind):
    """Demo business totals per finished month (fils), oldest first."""
    rows = connection.execute(
        "SELECT SUM(t.amount_fils) AS total FROM transactions t "
        "JOIN businesses b ON b.business_id = t.business_id "
        "JOIN users u ON u.user_id = b.user_id "
        "WHERE u.email = ? AND t.txn_type = ? "
        "AND strftime('%Y-%m', t.txn_date) < strftime('%Y-%m', 'now', 'localtime') "
        "GROUP BY strftime('%Y-%m', t.txn_date) "
        "ORDER BY strftime('%Y-%m', t.txn_date)",
        (DEMO_EMAIL, kind),
    ).fetchall()
    return [row["total"] for row in rows]


def main():
    connection = get_db_connection()
    try:
        for kind in ("income", "expense"):
            values = monthly_totals(connection, kind)
            if len(values) <= 3:
                print(f"{kind}: not enough data. Run python seed.py first.")
                continue
            print(f"\n{kind} ({len(values)} months, tested on {len(values) - 3})")
            for name, (mae, mape) in evaluate_forecast(values).items():
                print(f"  {name:15} MAE {mae / 1000:10.3f} JOD   MAPE {mape:6.2f}%")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
