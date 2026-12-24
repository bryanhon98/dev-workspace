import importlib.util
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
