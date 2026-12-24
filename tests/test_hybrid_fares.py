import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fares", ROOT / "skills/custom/flight-finder/scripts/fares.py")
fares = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fares)


class HybridTests(unittest.TestCase):
    def setUp(self):
        self.q = dict(route=["AAA","BBB"], adults=1, cabin="Economy", dates=["2028-03-01","2028-03-14"],
                      kg=10, currency="MYR", max_stops=0)
        self.row = dict(route=self.q["route"], date=self.q["dates"][0], kind="ticket", stops=0, adults=1,
                        cabin="Economy", seller="Example", flight="XY123", time="10:00", fare=215,
                        basis="party", currency="MYR", fees=0, bag_cost=65, kg_each_leg=[10],
                        seller_confirmed=True, conditions_met=True, conditional=False,
                        link="https://example.org", checked_at="2028-01-01T09:00:00+08:00")

    def test_dates_and_fees(self):
        self.assertEqual(len(fares.plan(self.q)), 14)
        result = fares.compare(self.q,[self.row,self.row,dict(self.row,kind="fee",fare=65),
                                       dict(self.row,date="2028-03-14",fare=49,bag_cost=0)])
        self.assertEqual([x["total"] for x in result["verified"]],["49","280"])
        self.assertEqual(len(result["without_quotes"]),12)
        self.assertEqual(len(result["rejected"]),1)

    def test_wrong_trip(self):
        changes = [dict(route=["AAA","CCC"]),dict(date="2028-03-15"),dict(stops=1),
                   dict(adults=2),dict(basis="unknown"),dict(fare="NaN"),dict(fees=-2)]
        result = fares.compare(self.q,[dict(self.row,**c) for c in changes])
        self.assertEqual(len(result["rejected"]),len(changes))

    def test_uncertain(self):
        changes = [dict(conditional=True),dict(kg_each_leg=[None]),dict(kg_each_leg=[7]),
                   dict(bag_cost=None),dict(fees=None),dict(currency="USD"),
                   dict(seller_confirmed=False),dict(conditions_met=False)]
        result = fares.compare(self.q,[dict(self.row,**c) for c in changes])
        self.assertEqual(len(result["leads"]),len(changes))
        self.assertFalse(result["verified"])

    def test_return_and_party(self):
        self.q.update(adults=2)
        self.q["return"] = ["2028-03-15","2028-03-16"]
        row = dict(self.row,adults=2,basis="person",fare="193.10",kg_each_leg=[10,10])
        row["return"] = "2028-03-15"
        result = fares.compare(self.q,[row,dict(row,kg_each_leg=[10])])
        self.assertEqual(result["verified"][0]["total"],"451.20")
        self.assertEqual(len(result["leads"]),1)

    def test_missing_cabin_weight_and_recheck(self):
        self.q["cabin_kg"] = 7
        row = dict(self.row,cabin_kg_each_leg=[7])
        alternatives = [dict(row,**{k:True}) for k in
                        ("payment_only","expired","price_changed","self_transfer")]
        result = fares.compare(self.q,[self.row,dict(row,cabin_kg_each_leg=[5]),*alternatives])
        self.assertFalse(result["verified"])
        self.assertEqual(len(result["without_verified_total"]),14)
        result = fares.compare(self.q,[row])
        self.assertEqual(len(result["without_verified_total"]),13)
        self.assertEqual(len(result["verified"]),1)

    def test_links_carry_the_cabin(self):
        self.q["dates"] = ["2028-03-01","2028-03-01"]
        plain, = fares.plan(self.q).values()
        self.assertTrue(plain["cheapflights"].endswith("/2028-03-01/1adults?sort=price_a"))
        self.assertNotIn("class", plain["google"])
        links = fares.plan(dict(self.q,cabin=["Economy","Business","Premium economy"]))
        self.assertEqual(links["2028-03-01 Economy"], plain)
        business = links["2028-03-01 Business"]
        self.assertIn("/2028-03-01/business/1adults", business["cheapflights"])
        self.assertIn("one+way+business+class+1+adults", business["google"])
        # Google opens its start page for premium economy, so there is no Google link.
        self.assertEqual(list(links["2028-03-01 Premium economy"]), ["cheapflights"])
        self.q["return"] = ["2028-03-09","2028-03-09"]
        links, = fares.plan(dict(self.q,cabin="First",adults=2)).values()
        self.assertIn("/2028-03-01/2028-03-09/first/2adults", links["cheapflights"])
        self.assertIn("returning+2028-03-09+first+class+2+adults", links["google"])

    def test_script_plans_until_there_are_offers(self):
        def run(data):
            return json.loads(subprocess.run([sys.executable, "-B", str(ROOT / "skills/custom/flight-finder/scripts/fares.py")],
                                             input=json.dumps(data), capture_output=True, text=True, check=True).stdout)
        for data in ({"query":self.q}, {"query":self.q, "offers":[]}):
            self.assertEqual(set(run(data)), {"weeks","dates"})
        self.assertEqual(run({"query":self.q, "offers":[self.row]})["lowest_verified_by_cabin"], {"Economy":"280"})

    def test_week_pages_cover_every_date(self):
        links = fares.weeks(dict(self.q,cabin=["Economy","Business"]))
        self.assertEqual(list(links)[:2],["2028-03-01 to 2028-03-07 Economy","2028-03-08 to 2028-03-14 Economy"])
        self.assertEqual(len(links),4)
        self.assertTrue(links["2028-03-08 to 2028-03-14 Business"].endswith(
            "/AAA-BBB/2028-03-11-flexible-3days/business/1adults?sort=price_a"))
        self.assertEqual(fares.weeks(dict(self.q,dates=["2028-03-01"]*2)),{})
        # Return dates may overlap the departure dates. Every valid pair must still be on a page.
        q = dict(self.q,**{"return":["2028-03-05","2028-03-20"]})
        pages = [re.findall(r"\d{4}-\d\d-\d\d",label) for label in fares.weeks(q)]
        self.assertEqual(len(pages),6)
        for out, back in (key.split("/") for key in fares.plan(q)):
            with self.subTest(out=out,back=back):
                self.assertTrue(any(a <= out <= b and c <= back <= d for a,b,c,d in pages))

    def test_business_stays_visible_beside_economy(self):
        q = dict(self.q,cabin=["Economy","Business"],kg=0,dates=["2028-03-01","2028-03-02"])
        business = dict(self.row,cabin="Business",fare=749)
        result = fares.compare(q,[business,self.row,dict(self.row,fare=230,flight="XY9")])
        self.assertEqual([x["total"] for x in result["verified"]],["215","230","749"])
        self.assertEqual(result["lowest_verified_by_cabin"],{"Economy":"215","Business":"749"})
        self.assertEqual(result["without_verified_total"],["2028-03-02 Business","2028-03-02 Economy"])
        # A Business price with an Economy segment is a lead, and an unchecked cabin shows as a gap.
        result = fares.compare(q,[self.row,dict(business,mixed_cabin=True)])
        self.assertEqual(result["leads"][0]["issues"],["mixed_cabin"])
        self.assertIsNone(result["lowest_verified_by_cabin"]["Business"])
        self.assertIn("2028-03-01 Business",result["without_verified_total"])

    def test_wrong_cabin_is_refused(self):
        business = dict(self.row,cabin="Business")
        self.assertEqual(len(fares.compare(self.q,[business])["rejected"]),1)
        for bad in ("business class",[],["Economy","Economy"],["Any"]):
            with self.subTest(cabin=bad), self.assertRaises(ValueError):
                fares.plan(dict(self.q,cabin=bad))
