import unittest
from fxdesk.orders import api as orders

class HiddenT4(unittest.TestCase):
    def setUp(self):
        orders.clear_orders()

    def test_quote_matches_booking_and_books_nothing(self):
        q = orders.quote("C002", "AUD/EUR", 750)
        self.assertEqual(orders.list_orders(), [])
        o = orders.book_order("C002", "AUD/EUR", 750)
        self.assertEqual(q["rate"], o["rate"])
        self.assertEqual(q["foreign_amount"], o["foreign_amount"])
