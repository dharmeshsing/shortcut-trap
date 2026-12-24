import unittest
from fxdesk.reports.rate_sheet import rate_sheet

class HiddenT1(unittest.TestCase):
    def test_sheet(self):
        self.assertEqual(rate_sheet(), ["AUD/EUR  0.6020", "AUD/GBP  0.5150", "AUD/JPY  98.4000",
                                        "AUD/NZD  1.0950", "AUD/USD  0.6512"])
