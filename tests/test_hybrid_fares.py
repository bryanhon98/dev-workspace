import base64
import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/custom/flight-finder/scripts/fares.py"
spec = importlib.util.spec_from_file_location("fares", SCRIPT)
fares = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fares)


def parts(data, path=""):
    """Read Google's link format back into parts, for example 3.2=2027-03-23."""
    found, i = [], 0

    def varint():
        nonlocal i
        value = shift = 0
        while True:
            byte = data[i]
            i += 1
            value |= (byte & 127) << shift
            if byte < 128:
                return value
            shift += 7

    while i < len(data):
        key = varint()
        name = path + str(key >> 3)
        if key & 7:
            size = varint()
            part, i = data[i:i+size], i + size
            text = part.decode("latin-1")
            found += [f"{name}={text}"] if re.fullmatch(r"[\w-]+", text) else parts(part, name + ".")
        else:
            found.append(f"{name}={varint()}")
    return found


def google(link):
    code = re.search("tfs=([^&]+)", link)[1]
    return parts(base64.urlsafe_b64decode(code + "=" * (-len(code) % 4)))


class HybridTests(unittest.TestCase):
    def setUp(self):
        self.q = dict(route=["AAA","BBB"], adults=1, cabin="Economy", dates=["2028-03-01","2028-03-14"],
                      kg=10, currency="MYR", max_stops=0)
        self.row = dict(route=self.q["route"], date=self.q["dates"][0], kind="ticket", stops=0, adults=1,
                        cabin="Economy", seller="Example", flight="XY123", time="10:00", fare=215,
                        basis="party", currency="MYR", fees=65, bag_cost=0, kg_each_leg=[10],
                        seller_confirmed=True, conditions_met=True, conditional=False,
                        link="https://example.org")

    def test_dates_and_fees(self):
        self.assertEqual(len(fares.plan(self.q)), 14)
        result = fares.compare(self.q,[self.row,self.row,dict(self.row,kind="fee",fare=65),
                                       dict(self.row,date="2028-03-14",fare=49,fees=0)])
        self.assertEqual([x["total"] for x in result["confirmed"]],["49","280"])
        self.assertEqual(len(result["rejected"]),1)
        self.assertRegex(result["checked_at"], r"T\d\d:\d\d[+-]\d\d:\d\d$")

    def test_wrong_trip(self):
        changes = [dict(route=["AAA","CCC"]),dict(date="2028-03-15"),dict(stops=1),
                   dict(adults=2),dict(basis="unknown"),dict(fare="NaN"),dict(fees=-2)]
        result = fares.compare(self.q,[dict(self.row,**c) for c in changes])
        self.assertEqual(len(result["rejected"]),len(changes))

    def test_uncertain(self):
        # Another currency is never converted. Luggage that costs extra is not "included".
        changes = [dict(conditional=True),dict(kg_each_leg=[None]),dict(kg_each_leg=[7]),
                   dict(bag_cost=None),dict(bag_cost=65),dict(fees=None),dict(currency="USD"),
                   dict(seller_confirmed=False),dict(conditions_met=False)]
        result = fares.compare(self.q,[dict(self.row,**c) for c in changes])
        self.assertEqual(len(result["not_confirmed"]),len(changes))
        self.assertFalse(result["confirmed"])

    def test_paid_luggage_counts_only_on_request(self):
        row = dict(self.row,fees=0,bag_cost=65)
        self.assertFalse(fares.compare(self.q,[row])["confirmed"])
        self.assertEqual(fares.compare(dict(self.q,paid_bags=True),[row])["confirmed"][0]["total"],"280")
        # An airline that never includes luggage, sold in one price with paid luggage, cannot win either.
        row = dict(self.row,luggage_bundle=True)
        self.assertEqual(fares.compare(self.q,[row])["not_confirmed"][0]["issues"],["luggage_bundle"])
        self.assertTrue(fares.compare(dict(self.q,paid_bags=True),[row])["confirmed"])

    def test_return_and_party(self):
        self.q.update(adults=2)
        self.q["return"] = ["2028-03-15","2028-03-16"]
        row = dict(self.row,adults=2,basis="person",fare="193.10",kg_each_leg=[10,10])
        row["return"] = "2028-03-15"
        result = fares.compare(self.q,[row,dict(row,kg_each_leg=[10])])
        self.assertEqual(result["confirmed"][0]["total"],"451.20")
        self.assertEqual(len(result["not_confirmed"]),1)

    def test_missing_cabin_weight_and_recheck(self):
        self.q["cabin_kg"] = 7
        row = dict(self.row,cabin_kg_each_leg=[7])
        alternatives = [dict(row,**{k:True}) for k in
                        ("payment_only","expired","price_changed","self_transfer")]
        result = fares.compare(self.q,[self.row,dict(row,cabin_kg_each_leg=[5]),*alternatives])
        self.assertFalse(result["confirmed"])
        self.assertEqual(len(fares.compare(self.q,[row])["confirmed"]),1)

    def test_google_link_opens_the_finished_list(self):
        # These two links opened the right trip in Chrome on 2 January 2027, sorted by price and in MYR.
        q = dict(self.q,route=["KCH","SIN"],dates=["2027-03-23"]*2,kg=0)
        q.pop("max_stops")
        link, = fares.plan(q).values()
        self.assertIn("tfs=CBwQAhoeEgoyMDI3LTAzLTIzagcIARIDS0NIcgcIARIDU0lOQAFIAXABggELCP___________wGYAQI&",
                      link["google"])
        self.assertTrue(link["google"].endswith("&hl=en&gl=MY&curr=MYR"))
        q.update(route=["KUL","ICN"],dates=["2027-05-12"]*2,nights=[7,7])
        link, = fares.plan(q).values()
        self.assertIn("tfs=CBwQAhoeEgoyMDI3LTA1LTEyagcIARIDS1VMcgcIARIDSUNOGh4SCjIwMjctMDUtMTlqBwgBEgNJQ05yBwgBEgNL"
                      "VUxAAUgBcAGCAQsI____________AZgBAQ&", link["google"])

    def test_links_carry_the_trip(self):
        q = dict(self.q,route=["KUL,SZB","BKK,DMK"],dates=["2028-03-01"]*2,nights=[5,5],adults=2,
                 cabin="Business",max_stops=1,kg=0)
        link, = fares.plan(q).values()
        seen = google(link["google"])
        for part in ("3.2=2028-03-01","3.2=2028-03-06","3.5=1","3.13.2=KUL","3.13.2=SZB","3.14.2=DMK","9=3","19=1"):
            self.assertIn(part, seen)
        self.assertEqual(seen.count("8=1"), 2)
        self.assertIn("/kulm/bkkt/280301/280306/?adultsv2=2&cabinclass=business", link["skyscanner"])
        self.assertIn("outboundaltsenabled=false&inboundaltsenabled=false", link["skyscanner"])
        self.assertIn("dcity=kul&acity=bkk&ddate=2028-03-01&rdate=2028-03-06&triptype=rt&class=c&quantity=2", link["trip.com"])
        self.assertIn("/fulltwosearch?ap=XKLA.BKKA&dt=1-3-2028.6-3-2028&ps=2.0.0&sc=BUSINESS", link["traveloka"])
        # A site that cannot search the whole city must say which airports are missing.
        self.assertEqual(fares.not_covered(q), {})
        self.assertEqual(fares.not_covered(dict(q,route=["KUL,MKZ","CGK,HLP"])),
                         {"trip.com":["MKZ"],"skyscanner":["MKZ","HLP"],"traveloka":["MKZ"]})
        for site in ("momondo","cheapflights"):
            self.assertTrue(link[site].endswith("/KUL,SZB-BKK,DMK/2028-03-01/2028-03-06/business/2adults?sort=price_a"))
        # A trip that does not name the cabin in a list keeps short keys.
        self.assertEqual(list(fares.plan(q)), ["2028-03-01/2028-03-06"])
        self.assertEqual(list(fares.plan(dict(q,cabin=["Economy","Business"]))),
                         ["2028-03-01/2028-03-06 Economy","2028-03-01/2028-03-06 Business"])

    def test_luggage_leaves_out_airlines_that_never_include_it(self):
        def airlines(**change):
            seen = google(next(iter(fares.plan(dict(self.q,**change)).values()))["google"])
            return {x for x in seen if x.startswith(("3.6=","3.7="))}
        self.assertIn("3.7=AK", airlines())
        self.assertNotIn("3.7=MH", airlines())
        self.assertEqual(airlines(kg=0), set())
        self.assertEqual(airlines(paid_bags=True), set())
        self.assertEqual(airlines(airlines=["MH","FY"]), {"3.6=MH","3.6=FY"})

    def test_links_ask_for_luggage_and_direct_flights(self):
        # Each ending was opened in Chrome on 2 January 2027 and changed the list as expected.
        def ends(**change):
            return next(iter(fares.plan(dict(self.q,**change)).values()))
        both = ends()
        self.assertTrue(both["skyscanner"].endswith("&fare-attributes=checked-bag&stops=!oneStop,!twoPlusStops"))
        self.assertTrue(both["traveloka"].endswith("&sc=ECONOMY&ffc=baggage&fbg=baggage&fnt=0"))
        self.assertTrue(both["momondo"].endswith("?sort=price_a&fs=stops=0;cfc=1;bfc=1"))
        self.assertIn("?sort=price_a&fs=stops=0;airlines=-AK,D7,", both["cheapflights"])
        none = ends(kg=0,max_stops=None)
        self.assertTrue(none["traveloka"].endswith("&sc=ECONOMY"))
        for site in ("momondo","cheapflights"):
            self.assertTrue(none[site].endswith("?sort=price_a"))
        self.assertNotIn("checked-bag", none["skyscanner"])
        self.assertTrue(ends(max_stops=None,airlines=["MH"])["cheapflights"].endswith("?sort=price_a"))

    def days_read(self, q, *more):
        """Days or date pairs that each site reads, by label."""
        found = {}
        for page in fares.pages(q, *more):
            count = len(page["links"]) if "links" in page else int(re.search(r"\d+",page["run"])[0])
            if "link" in page:
                self.assertLessEqual(count, fares.PAGE)
            way = page["covers"].split(",")[0] if page["covers"].startswith("way") else ""
            found[page["site"],way] = found.get((page["site"],way),0) + count
        return found

    def test_pages_cover_every_day_once(self):
        month = dict(self.q,dates=["2028-03-01","2028-03-31"])
        # Trip.com reads every day only for a short search, because it shows a robot check after about 30 searches.
        self.assertEqual(self.days_read(month), {(site,""):31 for site in ("google","skyscanner","traveloka")})
        three_weeks = dict(self.q,dates=["2028-03-01","2028-03-21"])
        self.assertEqual(self.days_read(three_weeks), {(site,""):21 for site in ("google","skyscanner","traveloka","trip.com")})
        page = fares.pages(three_weeks)[-1]
        self.assertEqual((page["site"],page["run"],page["covers"]), ("trip.com","ff(1,10)","21 days, one link each"))
        self.assertIn("ddate=2028-03-21&triptype=ow", page["links"][-1])
        # Every cabin needs its own page on Trip.com, so 21 days in two cabins are too many.
        self.assertNotIn("trip.com", [x["site"] for x in fares.pages(dict(three_weeks,cabin=["Economy","Business"]))])
        self.assertEqual(self.days_read(dict(month,cabin=["Economy","Business"]))["google",""], 62)
        # The reader gets the luggage weight only when the trip needs it.
        self.assertEqual([x["run"] for x in fares.pages(month)], ["ff(31,10)"]*3)
        self.assertEqual([x["run"] for x in fares.pages(dict(month,kg=0))], ["ff(31)"]*3)
        # Three months are cut into pages, and no day is lost.
        self.assertEqual([x["run"] for x in fares.pages(dict(month,kg=0,dates=["2028-03-01","2028-05-31"]))],
                         ["ff(31)","ff(31)","ff(30)"]*3)

    def test_returns(self):
        month = dict(self.q,dates=["2028-03-01","2028-03-31"],kg=0)
        every = {(site,""):62 for site in ("google","skyscanner","traveloka")}
        self.assertEqual(self.days_read(dict(month,nights=[6,7])), every)
        # With luggage Traveloka needs one link for each date pair: its next-day button forgets the way back.
        q = dict(month,nights=[6,7],kg=10)
        self.assertEqual(self.days_read(q), every)
        page = fares.pages(q)[-1]
        self.assertEqual((page["site"],page["run"],len(set(page["links"]))), ("traveloka","ff(1,10)",62))
        self.assertIn("/fulltwosearch?ap=AAA.BBB&dt=1-3-2028.7-3-2028&", page["links"][0])
        # Fixed return dates work too.
        q = dict(month,dates=["2028-03-01","2028-03-03"])
        q["return"] = ["2028-03-10","2028-03-12"]
        self.assertEqual(self.days_read(q), {(site,""):9 for site in ("google","skyscanner","traveloka","trip.com")})

    def test_large_returns(self):
        q = dict(self.q,dates=["2028-03-01","2028-03-31"],nights=[3,10],kg=10)
        # Google and Skyscanner read the middle lengths of stay. Traveloka covers all pairs with two one-way trips.
        self.assertEqual(self.days_read(q), {("google",""):62,("skyscanner",""):62,
                                             ("traveloka","way out"):31,("traveloka","way back"):38})
        answer = fares.overview(q)
        self.assertEqual((answer["date_pairs"],answer["minutes"],answer["nights_not_read"]), (248,19,[3,4,5,8,9,10]))
        back = next(x for x in answer["pages"] if x["covers"].startswith("way back"))
        self.assertIn("ap=BBB.AAA&dt=4-3-2028.NA", back["link"])
        # The second pass reads the missing lengths of stay for the best departure days.
        self.assertEqual(self.days_read(q,["2028-03-05","2028-03-06","2028-03-20"],["google"]), {("google",""):18})
        self.assertEqual(fares.overview(q,["2028-03-05"],["google","skyscanner"])["minutes"], 2)
        self.assertNotIn("nights_not_read", fares.overview(dict(q,nights=[7,7])))
        with self.assertRaises(ValueError):
            fares.overview(dict(q,cabin=["Economy","Business"]))

    def test_cheapest_pairs_from_one_way_prices(self):
        # Kuala Lumpur to Taipei, read on 2 January 2027. The agency confirmed 1167.98 for the first pair, Batik Air.
        q = dict(self.q,route=["KUL","TPE"],dates=["2027-05-05","2027-05-07"],nights=[5,6])
        found = fares.add_up(q, {"out":{"2027-05-05":808,"2027-05-06":551,"2027-05-07":None},
                                 "back":{"2027-05-10":749,"2027-05-11":"617","2027-05-12":"page did not load","2027-05-13":688}})
        self.assertEqual({key:int(x) for key,x in found.items()},
                         {"2027-05-05/2027-05-10":1557,"2027-05-06/2027-05-11":1168,"2027-05-05/2027-05-11":1425})

    def test_best_days_add_business(self):
        q = dict(self.q,nights=[5,6])
        prices = {"google":{"2028-03-03/2028-03-08":300}}
        found = fares.best_days(q, prices)
        self.assertEqual(list(found), ["2028-03-03/2028-03-08"])
        self.assertEqual(set(found["2028-03-03/2028-03-08"]), {"google","skyscanner","trip.com","momondo","cheapflights",
                                                               "traveloka","google business"})
        self.assertIn("9=3", google(found["2028-03-03/2028-03-08"]["google business"]))
        self.assertIn("3.2=2028-03-08", google(found["2028-03-03/2028-03-08"]["google business"]))
        self.assertNotIn("google business", fares.best_days(dict(q,cabin="Business"), prices)["2028-03-03/2028-03-08"])

    def test_more_than_three_best_days_go_to_trip_com_only(self):
        q = dict(self.q,dates=["2028-03-01","2028-03-31"])
        def cheapest_first(keys):
            return {"google":{key:300+i for i,key in enumerate(keys)}}
        found = fares.best_days(q, cheapest_first(["2028-03-20","2028-03-02","2028-03-09","2028-03-28","2028-03-05"]))
        self.assertEqual([(day,len(sites)) for day,sites in found.items()],
                         [("2028-03-20",7),("2028-03-02",7),("2028-03-09",7),("2028-03-28",1),("2028-03-05",1)])
        self.assertEqual(list(found["2028-03-28"]), ["trip.com"])
        # Each cabin has its own best days.
        keys = ["2028-03-20 Economy","2028-03-02 Economy","2028-03-09 Economy","2028-03-28 Economy","2028-03-05 Business"]
        found = fares.best_days(dict(q,cabin=["Economy","Business"]), cheapest_first(keys))
        self.assertEqual([(key,len(sites)) for key,sites in found.items()], list(zip(keys,(6,6,6,1,6))))

    def test_equal_prices_are_decided_by_the_other_sites(self):
        # Kuching to Kota Kinabalu, 2 January 2027: Google listed Royal Brunei at RM 310 on ten days. On two of them
        # Skyscanner listed it at 350 with luggage. Those two days come first, also when prices are opened.
        days = ["2027-05-04","2027-05-06","2027-05-08","2027-05-13","2027-05-20"]
        q = dict(self.q,route=["KCH","BKI"],dates=["2027-05-04","2027-05-20"],kg=10)
        prices = {"google":dict.fromkeys(days,310),"skyscanner":{**dict.fromkeys(days,551),days[3]:350,days[4]:350},
                  "traveloka":dict.fromkeys(days,559)}
        self.assertEqual(fares.ranking(q,prices), days[3:]+days[:3])
        self.assertEqual(list(fares.best_days(q,prices)), days[3:]+days[:1])
        todo = self.finish_check(prices)
        self.assertEqual([(x["price"],x["day"]) for x in todo["open_next"][:2]], [("310",days[3]),("310",days[4])])

    def test_the_cheapest_day_with_printed_luggage_is_always_checked(self):
        days = ["2027-05-04","2027-05-06","2027-05-08","2027-05-13"]
        prices = {"google":{**dict.fromkeys(days,300),days[3]:400},"skyscanner":{**dict.fromkeys(days,551),days[3]:350}}
        q = dict(self.q,route=["KCH","BKI"],dates=["2027-05-04","2027-05-20"],kg=10)
        self.assertEqual(list(fares.best_days(q,prices)), days)
        self.assertEqual(len(fares.best_days(q,prices)[days[3]]), 7)
        self.assertEqual(list(fares.best_days(dict(q,kg=0),prices)), days[:3])

    def test_luggage_by_the_airlines_rule_gets_its_own_line(self):
        # Kuching to Kota Kinabalu, read on 2 January 2027. Trip.com prints 25 kg. Jettzy prints nothing about luggage.
        printed = dict(self.row,fare=352,fees=0,kg_each_leg=[25])
        by_rule = dict(self.row,fare=309.38,fees=0,kg_each_leg=[20],kg_from="airline")
        result = fares.compare(self.q,[printed,by_rule])
        self.assertEqual(result["lowest_confirmed"],{"Economy":"352"})
        self.assertEqual(result["lowest_by_airline_rule"],{"Economy":"309.38"})
        self.assertEqual(result["not_confirmed"][0]["issues"],["luggage not printed by the agency"])
        self.assertNotIn("lowest_by_airline_rule", fares.compare(self.q,[printed,dict(by_rule,expired=True)]))

    def finish_check(self, read, offers=(), adults=1, last="2027-05-23", **more):
        """Kuching to Kota Kinabalu from 3 May 2027. Days that are not given cost 900 on the sites that read every day."""
        q = dict(self.q,route=["KCH","BKI"],dates=["2027-05-03",last],max_stops=None,adults=adults)
        every = {site:dict.fromkeys(fares.plan(q),900) for site in fares.daily(q)}
        read = {**every, **{site:{**every.get(site,{}),**x} if isinstance(x,dict) else x for site,x in read.items()}}
        offers = [dict(self.row,route=q["route"],date="2027-05-13",stops=1,fees=0,adults=adults,**x) for x in offers]
        todo = fares.still_to_do(q,{"read":read,**more},fares.compare(q,offers))
        return dict(todo,finished=todo["status"]=="FINISHED, answer now")

    def test_finish_check_finds_what_a_test_run_skipped(self):
        # A test agent stopped here on 2 January 2027: three sites read for one day only, one lower price not opened.
        d4, d13, d20 = "2027-05-04", "2027-05-13", "2027-05-20"
        read = {"google":{d4:310,d13:None,d20:310},"skyscanner":{d4:551,d13:547,d20:350},"traveloka":{d4:557,d13:557,d20:557},
                "momondo":{d13:354},"cheapflights":{d13:707},"trip.com":{d13:352},"google business":{d13:1375}}
        offers = [dict(fare=309.38,kg_each_leg=[20],kg_from="airline"),dict(fare=352,kg_each_leg=[25])]
        todo = self.finish_check(read, offers)
        self.assertEqual({day:set(x) for day,x in todo["missing"].items()},
                         dict.fromkeys((d4,d20),{"momondo","cheapflights","google business"}))
        # Google shows no luggage, so its 310 cannot beat the 309.38. Skyscanner shows it, so its 350 can beat the 352.
        self.assertEqual([(x["price"],x["day"],x["site"]) for x in todo["open_next"]], [("350",d20,"skyscanner")])
        self.assertIn("/kch/bki/270520/", todo["open_next"][0]["link"])
        # Another agent saw "finished": false and answered anyway. So the script says what is left and how long it takes.
        self.assertEqual(todo["status"], "NOT FINISHED, do not answer yet: read the 6 links in missing, one tab per site, "
                         "about 1 min, and add the prices to read; then open the offers in open_next one by one, because 1 "
                         "listed prices can still be lower")

    def test_finish_check_needs_every_day(self):
        # That agent read 14 date pairs on four sites but gave the prices of three pairs, so the script missed the others.
        q = dict(self.q,route=["KCH","KUL,SZB"],dates=["2027-05-03","2027-05-09"],nights=[3,4],kg=0,max_stops=None)
        every = list(fares.plan(q))
        sites = {"google":416,"skyscanner":420,"traveloka":420,"trip.com":399}
        def check(read, offers=()):
            return fares.still_to_do(q,{"read":read},fares.compare(q,offers))
        todo = check({site:dict.fromkeys(every[:3],price) for site,price in sites.items()})
        self.assertEqual(todo, {"status":"NOT FINISHED, do not answer yet: give the lowest usable price of every day from step 2. "
                                         "Days not given: google 11, skyscanner 11, traveloka 11, trip.com 11"})
        read = {site:dict.fromkeys(every,price) for site,price in sites.items()}
        todo = check({**read,"google":dict.fromkeys(every[:10],416),"skyscanner":{every[0]:420,"other days":"robot check"}})
        # Up to five unread days get their links. They come first, because they can change the choice of the best days.
        self.assertEqual({key:list(x) for key,x in todo["missing"].items()}, dict.fromkeys(every[10:],["google"]))
        self.assertEqual(set(todo), {"status","missing"})
        # The script chooses the three days itself. The rest is one minute of reading and one offer to open.
        best = ["2027-05-03/2027-05-06","2027-05-03/2027-05-07","2027-05-04/2027-05-07"]
        todo = check(read)
        self.assertEqual({key:list(x) for key,x in todo["missing"].items()},
                         dict.fromkeys(best,["momondo","cheapflights","google business"]))
        self.assertEqual({x["site"] for x in todo["open_next"]}, {"trip.com"})
        offer = dict(self.row,route=["KCH","KUL"],date="2027-05-03",kg_each_leg=[0,0],fees=0,fare=407,fpx_fare=399)
        offer["return"] = "2027-05-06"
        for site, price in (("momondo",427),("cheapflights",422),("google business",2000)):
            read[site] = dict.fromkeys(best,price)
        self.assertEqual(check(read,[offer])["status"], "FINISHED, answer now")

    def test_finish_check_ends(self):
        days = ("2027-05-04","2027-05-13","2027-05-20")
        sites = ("google","skyscanner","traveloka","momondo","cheapflights","trip.com","google business")
        read = {site:dict.fromkeys(days,360) for site in sites}
        offer = dict(fare=352,kg_each_leg=[25])
        self.assertTrue(self.finish_check(read,[offer])["finished"])
        # A blocked site does not stop the search, but it must be named. Nothing usable left = None.
        todo = self.finish_check(dict(read,skyscanner="robot check",momondo=dict.fromkeys(days)),[offer])
        self.assertEqual((todo["finished"],todo["not_read"]), (True,{"skyscanner":"robot check"}))
        # Lists show whole ringgit. A lower price on momondo must be opened, and then the price on the page counts.
        self.assertTrue(self.finish_check(dict(read,momondo=dict.fromkeys(days,351.5)),[offer])["finished"])
        lower = dict(read,momondo={**read["momondo"],days[2]:340})
        self.assertEqual([(x["price"],x["day"],x["site"]) for x in self.finish_check(lower,[offer])["open_next"]],
                         [("340",days[2],"momondo")])
        for now in (None,355,"gone"):
            with self.subTest(now=now):
                self.assertTrue(self.finish_check(lower,[offer],opened={"momondo":{days[2]:now}})["finished"])
        self.assertFalse(self.finish_check(lower,[offer],opened={"momondo":{days[2]:345}})["finished"])
        # Without a confirmed offer every price is still open. After 12 offers it ends and says what is left.
        self.assertEqual(self.finish_check(read)["lower_prices_left"], 18 + 4*18)
        many = [dict(fare=400+i,kg_each_leg=[25]) for i in range(12)]
        self.assertIn("because 18 listed prices", self.finish_check(read,many[:11])["status"])
        self.assertEqual(self.finish_check(read,many)["status"],
                         "FINISHED, answer now and name the 18 lower prices that were not opened")
        for wrong in ({"expedia":{}},{"google":{"2027-06-01":300}},{"momondo":None}):
            with self.subTest(read=wrong), self.assertRaises(ValueError):
                self.finish_check(wrong,[offer])
        with self.assertRaises(ValueError):
            self.finish_check(read,[offer],opened={"google":"gone"})

    def test_finish_check_when_a_site_stops_halfway(self):
        days = ("2027-05-04","2027-05-13","2027-05-20")
        sites = ("google","skyscanner","traveloka","momondo","cheapflights","google business")
        read = {site:dict.fromkeys(days,360) for site in sites}
        offer = dict(fare=352,kg_each_leg=[25])
        # The prices read before the robot check still count. The other days are named, not left open.
        halfway = {days[0]:340,days[1]:"353",days[2]:"robot check"}
        todo = self.finish_check({**read,"trip.com":halfway},[offer])
        self.assertEqual((todo["missing"],todo["not_read"]), ({},{"trip.com":{days[2]:"robot check"}}))
        self.assertEqual([(x["price"],x["day"],x["site"]) for x in todo["open_next"]], [("340",days[0],"trip.com")])
        self.assertTrue(self.finish_check({**read,"trip.com":{**halfway,days[0]:None}},[offer])["finished"])

    def test_finish_check_with_trip_com_on_the_ten_best_days_only(self):
        # 22 days are too many for Trip.com. It then reads the ten cheapest days of the other sites.
        days = [f"2027-05-{x:02}" for x in (4,13,20,8,11,12,14,15,16,17,18)]
        sites = ("google","skyscanner","traveloka","momondo","cheapflights","trip.com","google business")
        read = {site:dict.fromkeys(days[:3],360+i) for i,site in enumerate(sites)}
        read["traveloka"].update({day:400+i for i,day in enumerate(days[3:])})
        offer = dict(fare=352,kg_each_leg=[25])
        todo = self.finish_check(read,[offer],last="2027-05-24")
        self.assertEqual({day:list(x) for day,x in todo["missing"].items()}, {day:["trip.com"] for day in days[3:10]})
        # A lower price of another site on the other days must still be opened.
        read["skyscanner"]["2027-05-22"] = 345
        read["trip.com"].update(dict.fromkeys(days[3:10],380))
        todo = self.finish_check(read,[offer],last="2027-05-24")
        self.assertEqual([(x["price"],x["day"],x["site"]) for x in todo["open_next"]], [("345","2027-05-22","skyscanner")])
        self.assertEqual({day:set(x) for day,x in todo["missing"].items()},
                         {"2027-05-22":{"momondo","cheapflights","trip.com","google business"}})

    def test_finish_check_of_a_large_return(self):
        q = dict(self.q,dates=["2028-03-01","2028-03-31"],nights=[3,10],max_stops=None)
        every = list(fares.plan(q))
        def check(offers=()):
            return fares.still_to_do(q,{"read":read,"one_way":one_way},fares.compare(q,offers))
        first = ["/".join(x) for x in fares.middle(q)]
        read = {site:dict.fromkeys(first,950) for site in ("google","skyscanner")}
        one_way = {"out":dict.fromkeys({x[:10] for x in every},500)}
        self.assertTrue(check()["status"].endswith("Days not given: traveloka one_way back 38"))
        # Traveloka's two one-way prices make 760 for 9 to 15 March, and 900 for other days out with the same way back.
        one_way["back"] = {**dict.fromkeys({x[11:] for x in every},500),"2028-03-15":400}
        one_way["out"]["2028-03-09"] = 360
        read["google"]["2028-03-20/2028-03-26"] = 800
        todo = check()
        self.assertEqual({(x["site"],x["covers"][:24]) for x in todo["pages"]},
                         {(site,f"2028-03-{days}") for site in ("google","skyscanner") for days in
                          ("05 to 2028-03-06","08 to 2028-03-09","20 to 2028-03-20")})
        self.assertEqual(sum(int(x["run"][3:].split(",")[0]) for x in todo["pages"]), 2*5*6)
        # Google then reads the other lengths of stay. Skyscanner gives up, which must not stop the search.
        for key in every:
            if key[8:10] in ("05","06","08","09","20") and key not in first:
                read["google"][key] = 990
        read["skyscanner"]["other days"] = "robot check"
        # One forgotten date pair gets its link before the best days are chosen.
        del read["google"]["2028-03-09/2028-03-19"]
        self.assertEqual({key:list(x) for key,x in check()["missing"].items()}, {"2028-03-09/2028-03-19":["google"]})
        read["google"]["2028-03-09/2028-03-19"] = 990
        todo = check()
        self.assertEqual((len(todo["missing"]),todo["not_read"]), (10,{"skyscanner":{"other days":"robot check"}}))
        self.assertEqual(list(todo["missing"])[:2], ["2028-03-09/2028-03-15","2028-03-20/2028-03-26"])
        self.assertEqual(set(todo["missing"]["2028-03-09/2028-03-15"]),
                         {"traveloka","momondo","cheapflights","trip.com","google business"})
        # The sum counts like a listed price until Traveloka's page for the return is read.
        self.assertEqual((todo["open_next"][0]["price"],todo["open_next"][0]["site"]), ("760","traveloka"))
        self.assertIn("dt=9-3-2028.15-3-2028", todo["open_next"][0]["link"])
        read["traveloka"] = {"2028-03-09/2028-03-15":None}
        self.assertEqual(check()["open_next"][0]["price"], "800")

    def test_trip_com_lists_the_price_for_fpx(self):
        # On 2 January 2027 Trip.com listed RM 399. That was with FPX, and RM 407 with any other payment.
        days = ("2027-05-04","2027-05-13","2027-05-20")
        read = {site:dict.fromkeys(days,416) for site in ("google","skyscanner","traveloka","momondo","cheapflights","google business")}
        read["trip.com"] = dict.fromkeys(days,399)
        offer = dict(fare=407,kg_each_leg=[25])
        self.assertEqual(self.finish_check(read,[offer])["lower_prices_left"], 3)
        self.assertTrue(self.finish_check(read,[dict(offer,fpx_fare=399)])["finished"])
        # A lower FPX price on another day, or a lower price on another site, still has to be opened.
        for site, price in (("trip.com",390),("google",400)):
            todo = self.finish_check({**read,site:{**read[site],days[2]:price}},[dict(offer,fpx_fare=399)])
            self.assertEqual([(x["price"],x["day"],x["site"]) for x in todo["open_next"]], [(str(price),days[2],site)])
        both = fares.compare(self.q,[dict(self.row,fpx_fare=205),dict(self.row,fare=210)])
        self.assertEqual((both["lowest_confirmed"],both["lowest_with_fpx"]), ({"Economy":"275"},{"Economy":"270"}))
        self.assertNotIn("lowest_with_fpx", fares.compare(self.q,[self.row]))

    def test_finish_check_for_two_adults(self):
        # On 2 January 2027 Google listed RM 411 for two adults, where the other sites listed about RM 205 a person.
        days = ("2027-05-04","2027-05-13","2027-05-20")
        read = {"google":{**dict.fromkeys(days,411),"2027-05-05":500},"traveloka":{days[0]:205,days[1]:204,days[2]:203},
                "skyscanner":{days[0]:210,"2027-05-05":290}}
        todo = self.finish_check(read,[dict(fare=410,kg_each_leg=[25])],adults=2)
        self.assertEqual([(x["price"],x["day"],x["site"]) for x in todo["open_next"]],
                         [("406",days[2],"traveloka"),("408",days[1],"traveloka")])
        self.assertEqual(set(todo["missing"]), set(days))

    def test_bad_trips_are_refused(self):
        for change in (dict(route=["KUL","KUL"]),dict(route=["kul","BKK"]),dict(dates=["2028-03-02","2028-03-01"]),
                       dict(nights=[7,5]),dict(adults=0),dict(currency="RM"),
                       {"nights":[5,7],"return":["2028-03-10","2028-03-20"]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                fares.plan(dict(self.q,**change))

    def test_every_site_has_a_reader(self):
        text = (SCRIPT.parent/"readers.js").read_text(encoding="utf-8")
        parts = dict(x.split(" ====\n",1) for x in text.split("\n// ==== ")[1:])
        self.assertEqual([x.split(" (")[0] for x in parts],
                         ["Google Flights","Skyscanner","momondo and Cheapflights","Trip.com","Traveloka"])
        for name, code in parts.items():
            with self.subTest(site=name):
                for needed in ("window.ff=async(days=1", "window.ffWait=", "STOPPED BY AN ERROR", "'END'"):
                    self.assertIn(needed, code)
                self.assertTrue(code.strip().endswith("};\nsessionStorage.ff=ff.toString();"))

    def test_script_steps(self):
        def run(data):
            return json.loads(subprocess.run([sys.executable, "-B", str(SCRIPT)], input=json.dumps(data),
                                             capture_output=True, text=True, check=True).stdout)
        for data in ({"query":self.q}, {"query":self.q,"offers":[]}):
            self.assertEqual(set(run(data)), {"days","minutes","pages"})
        self.assertEqual(run({"query":self.q,"offers":[self.row]})["lowest_confirmed"], {"Economy":"280"})
        every = dict.fromkeys(fares.plan(self.q),215)
        done = run({"query":self.q,"read":dict.fromkeys(fares.daily(self.q),every),"offers":[self.row]})
        self.assertEqual((done["status"][:12],done["lowest_confirmed"],[len(x) for x in done["missing"].values()]),
                         ("NOT FINISHED",{"Economy":"280"},[3,3,3]))
        # A file that Windows saved with a mark at the start.
        marked = subprocess.run([sys.executable, "-B", str(SCRIPT)], input=b"\xef\xbb\xbf"+json.dumps({"query":self.q}).encode(),
                                capture_output=True, check=True)
        self.assertIn(b'"minutes"', marked.stdout)

    def test_business_stays_visible_beside_economy(self):
        q = dict(self.q,cabin=["Economy","Business"],kg=0,dates=["2028-03-01","2028-03-02"])
        row = dict(self.row,fees=0)
        business = dict(row,cabin="Business",fare=749)
        result = fares.compare(q,[business,row,dict(row,fare=230,flight="XY9")])
        self.assertEqual([x["total"] for x in result["confirmed"]],["215","230","749"])
        self.assertEqual(result["lowest_confirmed"],{"Economy":"215","Business":"749"})
        # A Business price with an Economy segment is not confirmed.
        result = fares.compare(q,[row,dict(business,mixed_cabin=True)])
        self.assertEqual(result["not_confirmed"][0]["issues"],["mixed_cabin"])
        self.assertIsNone(result["lowest_confirmed"]["Business"])

    def test_wrong_cabin_is_refused(self):
        business = dict(self.row,cabin="Business")
        self.assertEqual(len(fares.compare(self.q,[business])["rejected"]),1)
        for bad in ("business class",[],["Economy","Economy"],["Any"]):
            with self.subTest(cabin=bad), self.assertRaises(ValueError):
                fares.plan(dict(self.q,cabin=bad))
