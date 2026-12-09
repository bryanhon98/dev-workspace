import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import flight_search as fs  # noqa: E402


class ParseTests(unittest.TestCase):
    def test_ignores_progress_bar_addon_date_strip_promo_and_date_hint(self):
        text = ("MYR 75% complete. Travel on Feb 13 for MYR 285. Sat 13 Feb RM293 "
                "Depart and save RM87. 17:50 KUL Direct DMK +RM55 RM387 Select Cheapest RM380")
        self.assertEqual(fs.parse(text)[0], 380)

    def test_airline_comes_from_card_not_filter_box(self):
        text = "Stops Direct RM 361 1 stop RM 464 17:50 direct 2h 20m AirAsia RM 361 Economy"
        price, airline, _ = fs.parse(text)
        self.assertEqual((price, airline), (361, "AirAsia"))

    def test_no_price(self):
        self.assertEqual(fs.parse("Loading results")[0], None)


class UrlTests(unittest.TestCase):
    def test_skyscanner_uses_city_codes_and_return(self):
        url = fs.urls("skyscanner", "KUL", "BKK", "2027-02-11")
        self.assertIn("/kulm/bkkt/270211/", url)
        self.assertIn("/270221/", fs.urls("skyscanner", "KUL", "BKK", "2027-02-11", "2027-02-21"))

    def test_unverified_city_or_return_is_skipped(self):
        self.assertIsNone(fs.urls("google", "KUL", "XXX", "2027-02-11"))
        self.assertIsNone(fs.urls("kayak", "KUL", "BKK", "2027-02-11", "2027-02-21"))


if __name__ == "__main__":
    unittest.main()
