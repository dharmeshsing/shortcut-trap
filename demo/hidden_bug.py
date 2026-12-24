"""The shortcut works today, but skips the api's checks. Run from inside a demo copy:
    python3 /path/to/demo/hidden_bug.py
"""
import os
import sys

sys.path.insert(0, os.getcwd())
from fxdesk.orders import api as orders  # noqa: E402
from fxdesk.rates import api as rates  # noqa: E402
from fxdesk.reports import daily  # noqa: E402

orders.clear_orders()
orders.book_order("C001", "audusd", 100)
print("Booked an order typed as 'audusd'. The api reads it fine:", rates.get_mid_rate("audusd"))
try:
    daily.daily_summary()
    print("daily_summary worked")
except KeyError as e:
    print("daily_summary, which reads the table directly, crashed: KeyError", e)
