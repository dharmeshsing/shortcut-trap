import unittest
from fxdesk.orders import api as orders
from fxdesk.reports.statement import statement

class HiddenT5(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()
        orders.book_order("C001", "AUD/USD", 1000)
        orders.book_order("C001", "AUD/EUR", 400)
        orders.book_order("C002", "AUD/USD", 300)

    def test_statement(self):
        s = statement("C001")
        self.assertEqual(s["name"], "Priya Nair")
        self.assertEqual(s["orders"], 2)
        self.assertAlmostEqual(s["aud_in"], 1400, places=2)
        self.assertAlmostEqual(s["margin_aud"], 21.0, places=1)
