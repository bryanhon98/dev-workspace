import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "custom" / "flights-finder" / "scripts"))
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

    def test_four_digit_prices_are_not_truncated(self):
        self.assertEqual(fs.parse("Total RM 1210")[0], 1210)
        self.assertEqual(fs.parse("Total RM1263 AirAsia")[0], 1263)
        self.assertEqual(fs.parse("Total MYR 1,210")[0], 1210)

    def test_decimals_are_kept(self):
        self.assertEqual(fs.parse("Fare RM 361.50")[0], 361.5)
        self.assertEqual(fs.parse("Fare MYR 1,210.50")[0], 1210.5)

    def test_prices_below_50_are_ignored(self):
        self.assertIsNone(fs.parse("Fee RM 45")[0])


class BlockTests(unittest.TestCase):
    def test_challenge_pages_are_detected(self):
        for text in ("Are you a person or a robot?", "Please verify you are human", "Just a moment...",
                     "Press & Hold to confirm", "Unusual traffic from your network"):
            self.assertIsNotNone(fs.blocked_trigger(text), text)

    def test_challenge_with_a_price_is_still_blocked(self):
        self.assertIsNotNone(fs.blocked_trigger("Are you a person or a robot? From RM 300"))

    def test_captcha_in_url(self):
        self.assertEqual(fs.blocked_trigger("hello", "https://x.com/captcha?id=1"), "captcha in url")

    def test_normal_results_are_not_blocked(self):
        self.assertIsNone(fs.blocked_trigger("17:50 KUL Direct DMK AirAsia RM 361 Economy"))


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
