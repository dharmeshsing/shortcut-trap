import unittest
from fxdesk.orders import api as orders
from fxdesk.reports import daily

class HiddenT3(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()
        self.a = orders.book_order("C001", "AUD/USD", 1000)
        self.b = orders.book_order("C003", "AUD/USD", 500)
        self.c = orders.book_order("C002", "AUD/JPY", 2000)

    def test_exposure(self):
        e = daily.exposure_by_currency()
        usd = self.a["foreign_amount"] + self.b["foreign_amount"]
        self.assertAlmostEqual(e["USD"]["foreign_out"], usd, places=2)
        self.assertAlmostEqual(e["USD"]["aud_value"], round(usd / 0.6512, 2), places=2)
        self.assertAlmostEqual(e["JPY"]["aud_value"], round(self.c["foreign_amount"] / 98.40, 2), places=2)
        self.assertNotIn("EUR", e)
