import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "custom" / "flight-finder" / "scripts"))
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

    def test_cheap_fares_survive_and_fees_are_ignored(self):
        self.assertIsNone(fs.parse("Fee RM 45")[0])
        self.assertEqual(fs.parse("AirAsia RM49 Firefly RM89")[0],49)
        self.assertEqual(fs.parse("Flight RM215 Checked bag 20 kg RM65")[0],215)
        self.assertEqual(fs.parse("RM193 per person Total RM386", adults=2)[0],386)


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

    def test_unknown_city_is_skipped_unless_mapped(self):
        self.assertIsNone(fs.urls("google", "KUL", "XXX", "2027-02-11"))
        self.assertIsNone(fs.urls("kiwi", "KUL", "SIN", "2027-02-11"))
        mapped = fs.urls("kiwi", "KUL", "SIN", "2027-02-11", maps=fs.parse_maps(["kiwi:SIN=singapore-singapore"]))
        self.assertIn("/singapore-singapore/", mapped)

    def test_every_engine_builds_a_return_link_with_adults(self):
        for engine in ("cheapflights", "kayak", "skyscanner", "kiwi", "google"):
            url = fs.urls(engine, "KUL", "BKK", "2027-02-11", "2027-02-21", adults=2)
            self.assertIsNotNone(url, engine)
            self.assertTrue("2adults" in url or "adultsv2=2" in url or "adults=2" in url or "2+passengers" in url, engine)
            self.assertTrue("2027-02-21" in url or "270221" in url, engine)

    def test_one_way_kiwi_and_cabin(self):
        self.assertIn("/no-return/", fs.urls("kiwi", "KUL", "BKK", "2027-02-11"))
        self.assertIn("cabinclass=business", fs.urls("skyscanner", "KUL", "BKK", "2027-02-11", cabin="business"))
        self.assertIn("business/1adults", fs.urls("kayak", "KUL", "BKK", "2027-02-11", cabin="business"))

    def test_google_has_no_premium_economy_link(self):
        self.assertIsNone(fs.urls("google", "KUL", "BKK", "2027-02-11", cabin="premium"))
        self.assertIn("one+way+business+1+passenger", fs.urls("google", "KUL", "BKK", "2027-02-11", cabin="business"))

    def test_google_start_page_is_not_a_result(self):
        self.assertTrue(fs.start_page("Find Cheap Flights Worldwide & Book Your Ticket - Google Flights"))
        self.assertFalse(fs.start_page("Kuching to Federal Territory of Kuala Lumpur | Google Flights"))

    def test_url_has_no_nested_f_string_error_on_return(self):
        self.assertIn("/2027-02-11/2027-02-21/1adults", fs.urls("cheapflights", "KUL", "BKK", "2027-02-11", "2027-02-21"))


class EchoTests(unittest.TestCase):
    def test_dates_in_common_formats(self):
        self.assertTrue(fs.date_seen("Thu, Feb 11 KUL", "2027-02-11"))
        self.assertTrue(fs.date_seen("Departs 11 Feb 2027", "2027-02-11"))
        self.assertTrue(fs.date_seen("11th February", "2027-02-11"))
        self.assertFalse(fs.date_seen("Fri, Feb 110", "2027-02-11"))
        self.assertFalse(fs.date_seen("Thu, Feb 12", "2027-02-11"))

    def test_travellers_and_cabin(self):
        self.assertTrue(fs.travellers_seen("anything", 1))
        self.assertTrue(fs.travellers_seen("2 travellers, Economy", 2))
        self.assertFalse(fs.travellers_seen("1 traveller", 2))
        self.assertFalse(fs.cabin_seen("Economy", "business"))
        self.assertTrue(fs.cabin_seen("Business class", "business"))

    def test_wrong_return_date_fails_the_check(self):
        text = "Feb 11 - Feb 20 2 adults Economy"
        checks = fs.echo_check(text, "2027-02-11", "2027-02-21", 2, "economy")
        self.assertFalse(all(checks.values()))
        self.assertFalse(checks["return_date"])

    def test_price_basis(self):
        self.assertEqual(fs.price_basis("RM 361 per person"), "per_person")
        self.assertEqual(fs.price_basis("RM 722 total"), "total")
        self.assertEqual(fs.price_basis("RM 361"), "unknown")


class TotalTests(unittest.TestCase):
    PAGE = "AirAsia RM 683 per person RM 1,366 total  Batik Air RM 685 RM 1,370 total"

    def test_two_adults_prefer_the_labelled_total(self):
        self.assertEqual(fs.parse(self.PAGE, adults=2)[0], 1366)
        self.assertEqual(fs.parse(self.PAGE, adults=1)[0], 683)

    def test_party_size_is_shown_by_price_pair(self):
        self.assertTrue(fs.travellers_seen(self.PAGE, 2))
        self.assertFalse(fs.travellers_seen("AirAsia RM 683 RM 1,500 total", 2))

    def test_no_labelled_total_falls_back_to_lowest(self):
        self.assertEqual(fs.parse("AirAsia RM 900 Batik RM 950", adults=2)[0], 900)


class ArgTests(unittest.TestCase):
    def test_bad_inputs_are_rejected(self):
        for argv in (["KUL", "BKK", "2027-02-11", "--adults", "0"],
                     ["KUL", "BKK", "2027-02-11", "--return-date", "2027-02-01"],
                     ["KUL", "BKK", "2020-01-01"]):
            with self.assertRaises(SystemExit):
                fs.main_args(argv)

    def test_good_inputs(self):
        a = fs.main_args(["KUL", "BKK", "2027-02-11", "--adults", "2", "--cabin", "business",
                          "--return-date", "2027-02-21", "--map", "kiwi:SIN=singapore-singapore"])
        self.assertEqual((a.adults, a.cabin), (2, "business"))
        self.assertEqual(a.maps["kiwi"]["SIN"], "singapore-singapore")


class SettleTests(unittest.TestCase):
    def test_cloudflare_security_verification_page_is_blocked(self):
        self.assertIsNotNone(fs.blocked_trigger("www.wego.com.my Performing security verification", "https://www.wego.com.my/x"))

    def test_numeric_dates_and_url_date(self):
        self.assertTrue(fs.date_seen("Thu 11/2 1 adult", "2027-02-11"))
        self.assertFalse(fs.date_seen("price 211/2", "2027-02-11"))
        self.assertFalse(fs.date_seen("12/2", "2027-02-11"))
        self.assertTrue(fs.date_in_url("https://x/270211/y", "2027-02-11"))
        self.assertFalse(fs.date_in_url("https://x/y", "2027-02-11"))
        self.assertTrue(fs.echo_check("no date here", "2027-02-11", None, 1, "economy", "https://x/2027-02-11")["dates"])

    def test_settled_needs_stable_reads_and_time(self):
        self.assertFalse(fs.is_settled([2366, 2366, 2366, 2366], 8))
        self.assertFalse(fs.is_settled([1222, 2366, 2366, 2366], 14))
        self.assertTrue(fs.is_settled([1900, 2068, 2068, 2068, 2068], 14))
        self.assertFalse(fs.is_settled([None, None, None, None], 20))


if __name__ == "__main__":
    unittest.main()
