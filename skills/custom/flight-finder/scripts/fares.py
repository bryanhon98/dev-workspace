"""Build search links, say what is left to read or open, and check the offers. Read JSON on stdin. No network access."""
import base64
import json
import re
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal
from functools import lru_cache

# Cabin names on Google, Skyscanner, Trip.com, Traveloka, momondo and Cheapflights.
CABINS = {"Economy": (1, "economy", "y", "ECONOMY", ""),
          "Premium economy": (2, "premiumeconomy", "s", "PREMIUM_ECONOMY", "premium/"),
          "Business": (3, "business", "c", "BUSINESS", "business/"),
          "First": (4, "first", "f", "FIRST", "first/")}
# City codes on Trip.com, Skyscanner and Traveloka, with the airports they cover. Opened on 2027-01-02. "" = not known.
CITIES = {"KUL SZB": ("KUL", "kulm", "XKLA"), "BKK DMK": ("BKK", "bkkt", "BKKA"), "ICN GMP": ("SEL", "sela", "SEL"),
          "NRT HND": ("TYO", "tyoa", "TYOA"), "KIX ITM": ("OSA", "osaa", "OSAA"), "CTS OKD": ("SPK", "spka", "SPKA"),
          "TPE TSA": ("TPE", "tpet", ""), "PVG SHA": ("SHA", "csha", "SHAA"), "PEK PKX": ("BJS", "bjsa", "BJS"),
          "CGK HLP": ("JKT", "", "JKTA"), "LHR LGW STN LTN LCY": ("LON", "lond", "LONA"),
          "CDG ORY": ("PAR", "pari", "PARA"), "FCO CIA": ("ROM", "rome", "ROMA"),
          "MXP LIN BGY": ("MIL", "mila", "MILA"), "JFK EWR LGA": ("NYC", "nyca", "NYC")}
# The cheapest ticket of these airlines has no check-in luggage, so Google leaves them out when luggage must be included.
NO_BAG = "AK D7 FD QZ Z2 XJ TR VJ VZ 5J JQ 3K GK ZG MM 9C IJ UO".split()
# Sites that read every day. Trip.com joins them only when that takes up to FEW pages, one for each day and cabin, because
# on 2027-01-02 it showed a robot check after about 30 searches in 17 minutes.
SITES, FEW = ("google", "skyscanner", "traveloka"), 21
# Every site reads the BEST cheapest days. Trip.com reads the ALSO cheapest days when it has not read every day.
BEST, ALSO = 3, 10
# Their lists show whether luggage is in the price. Google and Cheapflights do not.
SHOW_LUGGAGE = ("skyscanner", "traveloka", "momondo", "trip.com")
# Stop after this many opened offers, even if a listed price is still lower.
ENOUGH = 12
# The airline includes luggage in every Economy ticket, but the agency does not print it.
BY_RULE = "luggage not printed by the agency"
# One day takes about 16 seconds. PAGE = most days that one page reads in a row. MOST = most date pairs of a return that
# every site reads. Above that Google and Skyscanner read only the middle lengths of stay.
SECONDS, PAGE, MOST = 16, 31, 62
# When more days than this are not in "read", their prices were left out. Up to this many get a link.
FORGOT = 5
# Sites for the other ways to buy: one booking for each person, two one-way tickets, or a ticket with paid luggage.
WAY_SITES = ("google", "traveloka", "momondo", "cheapflights", "trip.com")


def cabins(q):
    names = q["cabin"] if isinstance(q["cabin"], list) else [q["cabin"]]
    if not names or len(set(names)) != len(names) or any(x not in CABINS for x in names):
        raise ValueError("Use cabins Economy, Premium economy, Business or First")
    return names


def airports(q):
    """Each end of the route as a list. "KUL,SZB" means either airport, main one first."""
    ends = [end.split(",") for end in q["route"]]
    codes = [code for end in ends for code in end]
    if len(ends) != 2 or len(set(codes)) != len(codes) or not all(re.fullmatch("[A-Z]{3}", x) for x in codes):
        raise ValueError("Check airports")
    return ends


def search_key(q, d, r, cabin):
    """One search: the dates, plus the cabin when the query lists cabins."""
    key = d + ("/"+r if r else "")
    return key + " " + cabin if isinstance(q["cabin"], list) else key


def cabin_of(q, key):
    return key.split(" ", 1)[1] if isinstance(q["cabin"], list) else q["cabin"]


def days(bounds):
    start, end = map(date.fromisoformat, bounds)
    if not 0 <= (end - start).days <= 365:
        raise ValueError("Use ordered dates within a year")
    return [(start + timedelta(days=i)).isoformat() for i in range((end-start).days+1)]


def number(v):
    if type(v) not in (int, float, str):
        raise ValueError("Missing amount")
    amount = Decimal(str(v))
    if not amount.is_finite() or amount < 0:
        raise ValueError("Invalid amount")
    return amount


def pairs(q):
    """Every departure date with its return date, or None for one way. Use return dates or a range of nights."""
    out = days(q["dates"])
    if q.get("nights"):
        low, high = q["nights"]
        if not 0 <= low <= high <= 365 or q.get("return"):
            raise ValueError("Use an ordered range of nights, without return dates")
        found = [(d, (date.fromisoformat(d) + timedelta(days=n)).isoformat()) for n in range(low, high+1) for d in out]
    else:
        back = days(q["return"]) if q.get("return") else [None]
        found = [(d, r) for d in out for r in back if not r or r >= d]
    if not found or len(found)*len(cabins(q)) > 2000:
        raise ValueError("No valid dates, or too many")
    return found


def bags(q):
    """Weights of the check-in bags of the whole party, heaviest first, for the way out and the way back.

    "kg" is for every adult: one number, or one for each way. "bags" lists single bags: [[10], [15, 15]]."""
    legs = 2 if q.get("return") or q.get("nights") else 1
    if "bags" in q:
        found = q["bags"]
    else:
        each = q["kg"] if isinstance(q["kg"], list) else [q["kg"]]*legs
        found = [[kg]*q["adults"] if number(kg) else [] for kg in each]
    if len(found) != legs or any(len(x) > q["adults"] or not all(map(number, x)) for x in found):
        raise ValueError("Give luggage for each way, with at most one bag for each adult")
    return [sorted(map(number, x), reverse=True) for x in found]


def leg_kg(q):
    """Weight that every ticket needs on each way. All 0 when the adults or the two ways do not all have luggage:
    then the days are compared without luggage, and ways_to_buy adds it."""
    found = bags(q)
    if all(len(x) == q["adults"] and len(set(x)) == 1 for x in found):
        return [x[0] for x in found]
    return [Decimal(0)]*len(found)


def uneven(q):
    return any(bags(q)) and not any(leg_kg(q))


def windows(q):
    """Earliest and latest departure of each way in minutes, or None."""
    legs = 2 if q.get("return") or q.get("nights") else 1
    found = []
    for times in q.get("times") or [None]*legs:
        if times and not all(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d|24:00", x) for x in times):
            raise ValueError("Write times as HH:MM")
        found.append([int(x[:2])*60 + int(x[3:]) for x in times] if times else None)
    if len(found) != legs or any(x and (len(x) != 2 or x[0] >= x[1]) for x in found):
        raise ValueError("Give one time window, or null, for each way")
    return found


def clock(minutes):
    return f"{minutes // 60:02}{minutes % 60:02}"


def run(q, site, count):
    """The reading command. Only Traveloka and Trip.com get the departure times here. The other links carry them."""
    kg, window = min(leg_kg(q)), windows(q)[0] if site in ("traveloka", "trip.com") else None
    more = f",'{clock(window[0])}-{clock(window[1])}'" if window else ""
    return f"ff({count}" + (f",{kg}" if kg or more else "") + more + ")"


def airlines(q):
    """Airlines to keep and airlines to leave out. Both empty means every airline."""
    only = q.get("airlines", [])
    return only, NO_BAG if not only and any(leg_kg(q)) else []


def google(q, d, r, cabin):
    """Google's own link format. It opens the finished Cheapest list, so nothing has to be clicked."""
    def varint(n):
        out = b""
        while True:
            n, low = n >> 7, n & 127
            out += bytes([low | (128 if n else 0)])
            if not n:
                return out

    def num(field, n):
        return varint(field << 3) + varint(n)

    def blob(field, data):
        return varint(field << 3 | 2) + varint(len(data)) + data

    def leg(day, start, end, window):
        ends = [blob(f, num(1, 1) + blob(2, x.encode())) for f, xs in ((13, start), (14, end)) for x in xs]
        stops = num(5, q["max_stops"]) if q.get("max_stops") is not None else b""
        # 6 = only these airlines, 7 = every airline except these
        only, without = airlines(q)
        if not q.get("free_bags_only"):
            without = []  # their cheapest price shows on which days a ticket with paid luggage can be cheap
        names = b"".join(blob(6, x.encode()) for x in only) + b"".join(blob(7, x.encode()) for x in without)
        # 8 and 9 = first and last hour of the departure, 10 and 11 = of the arrival. 12:00 as the end is hour 11.
        hours = num(8, window[0]//60) + num(9, -(-window[1]//60) - 1) + num(10, 0) + num(11, 23) if window else b""
        return blob(3, blob(2, day.encode()) + stops + names + hours + b"".join(ends))

    a, b = airports(q)
    times = windows(q)
    data = num(1, 28) + num(2, 2) + leg(d, a, b, times[0]) + (leg(r, b, a, times[1]) if r else b"") + num(8, 1)*q["adults"]
    data += num(9, CABINS[cabin][0]) + num(14, 1) + blob(16, num(1, 2**64 - 1)) + num(19, 1 if r else 2)
    return ("https://www.google.com/travel/flights/search?tfs=" + base64.urlsafe_b64encode(data).decode().rstrip("=")
            + f"&tfu=EgoIABAAGAAgAigB&hl=en&gl=MY&curr={q['currency']}")


def place(end, site):
    """Code of one end of the route, and the wanted airports that this code leaves out. Trip.com only knows cities."""
    group, codes = next(((g.split(), c) for g, c in CITIES.items() if end[0] in g.split()), ([], ("", "", "")))
    if codes[site] and (site == 0 or len(end) > 1):
        return codes[site], [x for x in end if x not in group]
    return end[0], end[1:]


def links(q, d, r, cabin):
    """Direct links for one date or date pair."""
    a, b = airports(q)
    n, money = q["adults"], q["currency"]
    _, sky, trip, loka, path = CABINS[cabin]
    short = [x[2:].replace("-", "") for x in (d, r) if x]
    dmy = ".".join(f"{x.day}-{x.month}-{x.year}" for x in (date.fromisoformat(y) for y in (d, r) if y)) + ("" if r else ".NA")
    bag, direct, times = any(leg_kg(q)), q.get("max_stops") == 0, windows(q)
    takeoff = "takeoff=" + "__".join(",".join(map(clock, x or [0, 1440])) for x in times) if any(times) else ""
    hours = ",".join("-".join(map(str, x or [0, 1439])) for x in times) if any(times) else ""
    kayak = f"flight-search/{','.join(a)}-{','.join(b)}/{d}/{r + '/' if r else ''}{path}{n}adults?sort=price_a"

    def only(*rules):
        """momondo and Cheapflights: cfc=1;bfc=1 keeps tickets with a cabin bag and a check-in bag in the price."""
        rules = [x for x in ("stops=0" if direct else "", *rules, takeoff) if x]
        return "&fs=" + ";".join(rules) if rules else ""

    return {
        "google": google(q, d, r, cabin),
        "skyscanner": (f"https://www.skyscanner.com.my/transport/flights/{place(a, 1)[0]}/{place(b, 1)[0]}/{'/'.join(short)}/".lower()
                       + f"?adultsv2={n}&cabinclass={sky}&currency={money}&locale=en-GB&market=MY&rtn={int(bool(r))}"
                       + f"&sortby=cheapest&outboundaltsenabled=false&inboundaltsenabled=false"
                       + ("&fare-attributes=checked-bag" if bag else "")
                       + ("&stops=!oneStop,!twoPlusStops" if direct else "")
                       + (f"&departure-times={hours}" if hours else "")),
        "trip.com": (f"https://my.trip.com/flights/showfarefirst?dcity={place(a, 0)[0]}&acity={place(b, 0)[0]}".lower()
                     + f"&ddate={d}" + (f"&rdate={r}" if r else "") + f"&triptype={'rt' if r else 'ow'}&class={trip}"
                     + f"&quantity={n}&locale=en-MY&curr={money}"),
        "traveloka": (f"https://www.traveloka.com/en-my/flight/full{'two' if r else ''}search?ap={place(a, 2)[0]}.{place(b, 2)[0]}"
                      f"&dt={dmy}&ps={n}.0.0&sc={loka}" + ("&ffc=baggage&fbg=baggage" if bag else "")
                      + ("&fnt=0" if direct else "")),
        "momondo": "https://www.momondo.com/" + kayak + only("cfc=1;bfc=1" if bag else ""),
        # Cheapflights has no luggage choice, so leave out the airlines that never include it.
        "cheapflights": ("https://www.cheapflights.com.my/" + kayak
                         + only("airlines=-" + ",".join(airlines(q)[1]) if airlines(q)[1] else ""))}


def plan(q):
    """Direct links for every date or date pair and cabin in the request."""
    if type(q["adults"]) is not int or not 1 <= q["adults"] <= 9 or not re.fullmatch("[A-Z]{3}", q["currency"]):
        raise ValueError("Check currency and party")
    return {search_key(q, d, r, cabin): links(q, d, r, cabin) for d, r in pairs(q) for cabin in cabins(q)}


def nights(pair):
    """Length of stay. None for one way."""
    d, r = pair
    return (date.fromisoformat(r) - date.fromisoformat(d)).days if r else None


def middle(q):
    """The date pairs that every site reads: all of them, or the middle lengths of stay of a large search."""
    groups = {}
    for pair in pairs(q):
        groups.setdefault(nights(pair), []).append(pair)
    if None in groups:
        return groups[None]
    chosen = []
    for n in sorted(groups, key=lambda n: abs(2*n - min(groups) - max(groups))):
        if chosen and len(chosen) + len(groups[n]) > MOST:
            break
        chosen += groups[n]
    if isinstance(q["cabin"], list) and len(chosen) < len(pairs(q)):
        raise ValueError("Search one cabin at a time for so many date pairs")
    return chosen


def directions(q):
    """The way out and the way back of a return as two one-way searches."""
    dates, (a, b) = pairs(q), q["route"]
    one_way = {k: v for k, v in q.items() if k not in ("nights", "return", "bags")}
    ways = {"way out": ([a, b], sorted({d for d, _ in dates})), "way back": ([b, a], sorted({r for _, r in dates}))}
    return {way: dict(one_way, route=route, dates=[found[0], found[-1]], kg=str(leg_kg(q)[i]), times=[(q.get("times") or [None]*2)[i]])
            for i, (way, (route, found)) in enumerate(ways.items())}


def runs(found):
    """Date pairs cut into runs of following days with the same length of stay, because a page can read those in a row."""
    result = []
    for pair in sorted(found, key=lambda x: (nights(x) or 0, x[0])):
        last = result[-1] if result else []
        if (last and len(last) < PAGE and nights(last[0]) == nights(pair)
                and date.fromisoformat(pair[0]) - date.fromisoformat(last[-1][0]) == timedelta(days=1)):
            last.append(pair)
        else:
            result.append([pair])
    return result


def daily(q):
    """The sites that read every day."""
    return SITES if len(pairs(q))*len(cabins(q)) > FEW else (*SITES, "trip.com")


def pages(q, more=(), sites=()):
    """Pages to open. ff(n) from readers.js then reads n days on each page with the site's next-day arrow.

    more = departure days of a large search for which these sites read the missing lengths of stay."""
    kg, every, first, result = any(leg_kg(q)), pairs(q), middle(q), []
    for site in sites or daily(q):
        if more:
            todo = [("", q, [x for x in every if x[0] in more and x not in first])]
        elif site == "traveloka" and len(first) < len(every):
            # Two one-way prices cover every pair. They are too high for airlines with a cheaper return fare.
            todo = [(way, trip, pairs(trip)) for way, trip in directions(q).items()]
        else:
            todo = [("", q, first)]
        for way, trip, wanted in todo:
            found = plan(trip)
            for cabin in cabins(trip):
                page = {"site": site, "cabin": cabin}
                if site == "trip.com" or site == "traveloka" and kg and wanted[0][1]:
                    # Trip.com has no next-day button. Traveloka's button forgets the luggage on the way back.
                    result.append(dict(page, run=run(trip, site, 1),
                                       covers=f"{len(wanted)} {'date pairs' if wanted[0][1] else 'days'}, one link each",
                                       links=[found[search_key(trip, *x, cabin)][site] for part in runs(wanted) for x in part]))
                    continue
                for part in runs(wanted):
                    covers = [way, f"{part[0][0]} to {part[-1][0]}", f"{nights(part[0])} nights" if part[0][1] else ""]
                    result.append(dict(page, run=run(trip, site, len(part)), covers=", ".join(x for x in covers if x),
                                       link=found[search_key(trip, *part[0], cabin)][site]))
    return result


def overview(q, more=(), sites=()):
    """The pages, the reading time when every site has its own tab, and what the pages leave out."""
    found, time = pages(q, more, sites), dict.fromkeys((*SITES, "trip.com"), 0)
    for page in found:
        time[page["site"]] += SECONDS*(len(page["links"]) if "links" in page else int(re.search(r"\d+", page["run"])[0]))
    answer = {"minutes": -(-max(time.values()) // 60), "pages": found}
    if more:
        return answer
    answer = {"date_pairs" if pairs(q)[0][1] else "days": len(pairs(q)), **answer}
    missing = sorted(set(map(nights, pairs(q))) - set(map(nights, middle(q))), key=int)
    if missing:
        answer["nights_not_read"] = missing
    if not_covered(q):
        answer["airports_not_covered"] = not_covered(q)
    return answer


def is_text(x):
    return isinstance(x, str) and not re.fullmatch(r"[\d.]+", x)


def split(read):
    """The prices of each site, and the reasons why a day, or a whole site, could not be read."""
    prices, not_read = {}, {}
    for site, found in read.items():
        if isinstance(found, str):
            not_read[site] = found
            continue
        reasons = {key: x for key, x in found.items() if is_text(x)}
        prices[site] = {key: x for key, x in found.items() if key not in reasons}
        if reasons:
            not_read[site] = reasons
    return prices, not_read


def gaps(known, wanted):
    """The wanted days that are neither read nor explained by a text."""
    return [] if isinstance(known, str) or "other days" in known else [x for x in wanted if x not in known]


def add_up(q, one_way):
    """Price of each date pair, from the lowest one-way price of each day in both directions."""
    out, back = (split(one_way)[0].get(way, {}) for way in ("out", "back"))
    return {f"{d}/{r}": str(number(out[d]) + number(back[r])) for d, r in pairs(q)
            if out.get(d) is not None and back.get(r) is not None}


def ranking(q, prices):
    """Every search with a usable price, cheapest first, from the sites that read every day.

    When the lowest price is equal, the day on which the next site is cheaper too comes first."""
    listed = {}
    for site in daily(q):
        for key, price in prices.get(site, {}).items():
            if price is not None:
                listed.setdefault(key, []).append(number(price) / (q["adults"] if site == "google" else 1))
    return sorted(listed, key=lambda key: (sorted(listed[key]) + [Decimal("Infinity")], key))


def best_days(q, prices):
    """Links for the cheapest days of each cabin. An Economy search also gets Google's Business list.

    With luggage, the cheapest day of the sites that show the luggage always belongs to them. Google shows none, and its
    price by the airline's rule can be low on many days."""
    searches, found, seen = plan(q), {}, {}
    shown = ranking(q, {site: x for site, x in prices.items() if site in SHOW_LUGGAGE}) if any(leg_kg(q)) else []
    first = {cabin_of(q, key): key for key in reversed(shown)}
    for key in ranking(q, prices):
        cabin = cabin_of(q, key)
        seen[cabin] = seen.get(cabin, 0) + 1
        if seen[cabin] <= BEST or key == first.get(cabin):
            found[key] = dict(searches[key])
            if q["cabin"] == "Economy":
                found[key]["google business"] = google(q, *(key.split("/") + [None])[:2], "Business")
        elif seen[cabin] <= ALSO and "trip.com" not in daily(q):
            found[key] = {"trip.com": searches[key]["trip.com"]}
    return found


def not_covered(q):
    """Wanted airports that a site's link cannot include."""
    gaps = {site: [x for end in airports(q) for x in place(end, i)[1]]
            for i, site in enumerate(("trip.com", "skyscanner", "traveloka"))}
    return {site: codes for site, codes in gaps.items() if codes}


def classify(q, row, searches):
    key = search_key(q, row["date"], row.get("return"), row["cabin"])
    if (key not in searches or len(row["route"]) != 2 or any(x not in end for x, end in zip(row["route"], airports(q)))
            or row["adults"] != q["adults"] or type(row["adults"]) is not int or row["cabin"] not in cabins(q)
            or row.get("kind", "ticket") != "ticket"):
        raise ValueError("Wrong itinerary, passengers or quote type")
    if type(row.get("stops")) is not int or not 0 <= row["stops"] <= (99 if q.get("max_stops") is None else q["max_stops"]):
        raise ValueError("Check stops")
    if row.get("basis") not in ("party", "person") or not re.fullmatch("[A-Z]{3}", row["currency"]):
        raise ValueError("Unknown price basis or currency")
    base = number(row["fare"]) * (q["adults"] if row["basis"] == "person" else 1)
    if not base:
        raise ValueError("Check fare")
    legs = 2 if row.get("return") else 1
    issues = []
    total = base
    if row["currency"] != q["currency"]:
        issues.append("other currency")
    for field in ("seller", "flight", "time", "link"):
        if not row.get(field):
            issues.append(field)
    if row.get("link") and not row["link"].startswith("https://"):
        raise ValueError("Check source")
    for field in ("seller_confirmed", "conditions_met"):
        if row.get(field) is not True:
            issues.append(field)
    for field in ("payment_only", "expired", "price_changed", "self_transfer", "mixed_cabin", "luggage_bundle"):
        if row.get(field) and not (field == "luggage_bundle" and not q.get("free_bags_only")):
            issues.append(field)
    for field, window in zip(("time", "return_time"), windows(q)):
        if window:
            time = re.fullmatch(r"(\d\d):(\d\d)", row.get(field) or "")
            if not time:
                issues.append(field + " unknown")
            elif not window[0] <= int(time[1])*60 + int(time[2]) <= window[1]:
                issues.append(field + " outside the wanted hours")
    if number(q.get("cabin_kg", 0)):
        bags = row.get("cabin_kg_each_leg")
        if not isinstance(bags, list) or len(bags) != legs or any(
                w is None or number(w) < number(q["cabin_kg"]) for w in bags):
            issues.append("cabin weight")
    if row.get("conditional") is not False:
        issues.append("discount eligibility")
    if row.get("fees") is None:
        issues.append("mandatory charges")
        total = None
    else:
        total += number(row["fees"])
    need = leg_kg(q)
    if any(need):
        weights = row.get("kg_each_leg") or []
        if not isinstance(weights, list) or len(weights) != legs or any(
                w is None or number(w) < kg for w, kg in zip(weights, need)):
            issues.append("checked weight")
            total = None
        if row.get("bag_cost") is None:
            issues.append("bag charge")
            total = None
        elif number(row["bag_cost"]) and q.get("free_bags_only"):
            issues.append("luggage is paid extra, not included")
        if row.get("kg_from") == "airline":
            issues.append(BY_RULE)
        if total is not None:
            total += number(row["bag_cost"])
    item = dict(row, quoted_party=str(base), total=str(total) if total is not None else None, issues=issues)
    if total is not None and row.get("fpx_fare") is not None:
        item["total_fpx"] = str(total - base + number(row["fpx_fare"]) * (q["adults"] if row["basis"] == "person" else 1))
    return key, item


def compare(q, rows):
    """Split the offers into confirmed, not confirmed (with the reasons) and rejected (another trip)."""
    searches = plan(q)
    seen, confirmed, open_, rejected = set(), [], [], []
    for i, row in enumerate(rows):
        try:
            _, item = classify(q, row, searches)
            signature = json.dumps(item, sort_keys=True)
            if signature in seen:
                continue
            seen.add(signature)
            (open_ if item["issues"] else confirmed).append(item)
        except (KeyError, ValueError, TypeError, ArithmeticError, AttributeError) as exc:
            rejected.append({"offer": i + 1, "reason": str(exc)})
    confirmed.sort(key=lambda x: Decimal(x["total"]))
    open_.sort(key=lambda x: (x["currency"], Decimal(x["quoted_party"])))

    def lowest(offers, field="total"):
        return {c: min((x[field] for x in offers if x["cabin"] == c), key=Decimal, default=None) for c in cabins(q)}

    answer = {"checked_at": datetime.now().astimezone().isoformat(timespec="minutes"), "lowest_confirmed": lowest(confirmed)}
    with_fpx = [x for x in confirmed if "total_fpx" in x]
    if with_fpx:
        answer["lowest_with_fpx"] = lowest(with_fpx, "total_fpx")
    by_rule = [x for x in open_ if x["issues"] == [BY_RULE]]
    if by_rule:
        answer["lowest_by_airline_rule"] = lowest(by_rule)
    if uneven(q):
        answer["note"] = "lowest_confirmed leaves out the luggage here. The answer is ways_to_buy"
    return {**answer, "confirmed": confirmed, "not_confirmed": open_, "rejected": rejected}


def other_ways(q, key, only_without=False):
    """Searches for the other ways to buy this trip: {name: query}. Empty for one adult, one way, without luggage.

    Lists leave out many tickets with paid luggage. So the lists without luggage are read too, and the agency then
    shows what the same flight costs with luggage."""
    d, r = (key.split("/") + [None])[:2]
    legs, need, found = bags(q), leg_kg(q), {}
    times = q.get("times") or [None]*len(legs)
    base = {k: v for k, v in q.items() if k not in ("nights", "return", "bags", "times")}
    a, b = q["route"]
    shapes = [("one way", [0])] if not r else [("return", [0, 1]), ("way out", [0]), ("way back", [1])]
    for name, ways in shapes:
        trip = dict(base, route=[b, a] if ways == [1] else [a, b], dates=[[d, r][ways[0]]]*2, times=[times[i] for i in ways])
        if len(ways) == 2:
            trip["return"] = [r, r]
        for adults in sorted({q["adults"], 1}, reverse=True):
            kinds = []
            if uneven(q) or not any(need) or not q.get("free_bags_only"):
                kinds.append([Decimal(0)]*len(ways))
            if all(legs[i] for i in ways) and (adults == 1 or not uneven(q)) and not only_without:
                kinds.append([min(legs[i]) for i in ways])
            for kg in kinds:
                if len(ways) == len(legs) and adults == q["adults"] and kg == need and not only_without:
                    continue  # the search of step 2
                label = f"{name} for {adults}" + (" with luggage" if any(kg) else " without luggage" if any(legs) else "")
                found[label] = dict(trip, adults=adults, kg=[str(x) for x in kg])
    return found


def way_searches(q, key, second=None):
    """The other ways to buy on the best day, and without luggage also on the day with the cheapest ticket of all."""
    found = {name: (key, trip) for name, trip in other_ways(q, key).items()}
    if second and second != key:
        found.update({f"{name} on {second}": (second, trip) for name, trip in other_ways(q, second, True).items()})
    return found


def way_links(searches):
    """Links and reading commands for the other ways to buy."""
    found = {}
    for name, (_, trip) in searches.items():
        pages = next(iter(plan(trip).values()))
        found[name] = {site: {"link": pages[site], "run": run(trip, site, 1)} for site in WAY_SITES}
    return found


def ticket(q, row):
    """One opened ticket for some of the adults or for one way: (way out?, way back?, item)."""
    a, b = airports(q)
    both, back = bool(row.get("return")), not row.get("return") and row["route"][0] in b
    d, r = (row["date"], row.get("return")) if not back else (None, row["date"])
    if type(row["adults"]) is not int or not 1 <= row["adults"] <= q["adults"] or not any(
            (not d or d == x) and (not r or r == y) for x, y in pairs(q)):
        raise ValueError("Wrong dates or passengers")
    times = q.get("times") or [None]*len(bags(q))
    trip = {k: v for k, v in q.items() if k not in ("nights", "return", "bags", "times")}
    trip.update(adults=row["adults"], kg=0, dates=[row["date"]]*2, route=q["route"][::-1] if back else q["route"],
                times=times if both else [times[1 if back else 0]])
    if both:
        trip["return"] = [r, r]
    _, item = classify(trip, row, plan(trip))
    weights = row.get("kg_each_leg") or [0]*(1 + both)
    if not isinstance(weights, list) or len(weights) != 1 + both:
        raise ValueError("Give the weight of each way")
    weights = [number(x or 0) for x in weights]
    cost = number(row["bag_cost"]) if row.get("bag_cost") is not None else None
    if any(weights) and cost is None:
        item["issues"].append("bag charge")
    if row.get("kg_from") == "airline" and any(weights):
        item["issues"].append(BY_RULE)
    if q.get("free_bags_only") and (cost or row.get("luggage_bundle")):
        item["issues"].append("luggage is paid extra, not included")
    if item["total"] is not None:
        item["total"] = str(Decimal(item["total"]) + (cost or 0))
    return not back, back or both, dict(item, weights=weights)


def ways_to_buy(q, rows):
    """The cheapest set of confirmed tickets that carries every adult and every bag, and the cheapest single booking."""
    good, not_confirmed, rejected = {}, [], []
    for i, row in enumerate(rows):
        try:
            out, back, item = ticket(q, row)
        except (KeyError, ValueError, TypeError, ArithmeticError, AttributeError) as exc:
            rejected.append({"ticket": i + 1, "reason": str(exc)})
            continue
        if item["issues"]:
            not_confirmed.append({"ticket": i + 1, "total": item["total"], "issues": item["issues"]})
        else:
            good[i] = (out, back, item)
    two_way = len(bags(q)) == 2

    def carry(left, weight, adults):
        """Every adult of a ticket takes the heaviest bag that is still there and fits."""
        left = list(left)
        for _ in range(adults):
            fits = [x for x in left if x <= weight]
            if fits:
                left.remove(max(fits))
        return tuple(left)

    def cheapest(d, r, limit):
        usable = [(i, out, back, x) for i, (out, back, x) in good.items()
                  if (not out or x["date"] == d) and (not back or (x.get("return") or x["date"]) == r)]

        @lru_cache(None)
        def best(out_left, back_left, out_bags, back_bags, bookings):
            if not out_left and not back_left:
                return None if out_bags or back_bags else (Decimal(0), 0, ())
            found = None
            for i, out, back, x in usable if bookings else ():
                n = x["adults"]
                if out and n > out_left or back and n > back_left:
                    continue
                # Fill the way out first, so that every set is tried in one order only.
                if out_left and not out:
                    continue
                rest = best(out_left - n*out, back_left - n*back, carry(out_bags, x["weights"][0], n) if out else out_bags,
                            carry(back_bags, x["weights"][-1], n) if back else back_bags, bookings - 1)
                if rest:
                    option = (rest[0] + Decimal(x["total"]), rest[1] + 1, tuple(sorted((i, *rest[2]))))
                    found = min(found or option, option)
            return found

        weights = [tuple(x) for x in bags(q)]
        return best(q["adults"], q["adults"]*two_way, weights[0], weights[1] if two_way else (), limit)

    def show(found):
        if not found:
            return None
        names = ("adults", "route", "date", "time", "return", "return_time", "flight", "seller", "kg_each_leg", "total", "link")
        return {"total": str(found[0]), "bookings": found[1],
                "tickets": [dict({k: good[i][2][k] for k in names if k in good[i][2]}, buy=found[2].count(i)) for i in sorted(set(found[2]))]}

    def lowest(limit):
        return show(min((x for x in (cheapest(d, r, limit) for d, r in pairs(q)
                                    if any(x["date"] in (d, r) for _, _, x in good.values())) if x), default=None))

    return {"cheapest": lowest(2*q["adults"]), "one_booking": lowest(1), "not_confirmed": not_confirmed, "rejected": rejected}


def ways_left(q, data, found):
    """After the days are done: what is left to read or open for the other ways to buy."""
    if isinstance(q["cabin"], list):
        return None, {}
    (prices, _), first = split(data["read"]), next(iter(found["confirmed"]), None)
    ranked = ranking(q, prices)
    key = search_key(q, first["date"], first.get("return"), q["cabin"]) if first else ranked[0] if ranked else None
    if not key:
        return None, {}
    second = None
    if any(leg_kg(q)) and not q.get("free_bags_only") and len(pairs(q)) > 1:
        no_bag = data.get("no_bag") or {}
        absent = [x for x in prices.get("google", {}) if x not in no_bag]
        if absent:
            return (f"give Google's lowest price without luggage of each day in no_bag, the number after MYR in its lines. "
                    f"Days not given: {len(absent)}"), {}
        priced = {x: number(price) for x, price in no_bag.items() if price is not None and not is_text(price)}
        second = min(priced, key=lambda x: (priced[x], x != key, x), default=None)
    trips = way_searches(q, key, second)
    if not trips:
        return None, {}
    listed, blocked = data.get("ways") or {}, {site for site, x in data["read"].items() if isinstance(x, str)}
    if not isinstance(listed, dict) or any(not isinstance(x, dict) or set(x) - set(WAY_SITES) for x in listed.values()):
        raise ValueError("Check the sites in ways")
    searches = way_links(trips)
    missing = {name: {site: x for site, x in sites.items() if site not in blocked and site not in listed.get(name, {})}
               for name, sites in searches.items()}
    missing = {name: x for name, x in missing.items() if x}
    if missing:
        count = sum(map(len, missing.values()))
        minutes = -(-max(sum(site in x for x in missing.values()) for site in WAY_SITES)*SECONDS // 60)
        return (f"read the {count} links in ways_missing for {key}, one tab per site, about {minutes} min, and add the "
                "prices to ways"), {"ways_missing": missing}
    lowest = {}
    for name, (_, trip) in trips.items():
        totals = [number(x)*(1 if site == "google" else trip["adults"]) for site, x in listed.get(name, {}).items()
                  if x is not None and not is_text(x)]
        if totals:
            lowest[name] = min(totals)
    rows = [*(data.get("tickets") or []), *(data.get("offers") or [])]
    buy = ways_to_buy(q, rows)
    # A failed ticket does not close its search: another site can still be cheaper.
    failed = {x["ticket"] - 1 for x in buy["not_confirmed"] + buy["rejected"]}
    opened = {row.get("way") for i, row in enumerate(rows) if i not in failed}
    best = Decimal(buy["cheapest"]["total"]) if buy["cheapest"] else None

    def person(name):
        return lowest[name] / trips[name][1]["adults"]

    def least(name):
        """The lowest list total of the whole trip when this search is part of it."""
        day, trip = trips[name]
        same = [x for x in lowest if trips[x][0] == day]
        total, n = lowest[name], trip["adults"]
        if "return" in trip or not day.count("/"):
            others = [person(x) for x in same if ("return" in trips[x][1]) == ("return" in trip)]
            return total + min(others)*(q["adults"] - n)
        kind = name.split(" for ")[0]
        mine = [person(x) for x in same if x.startswith(kind)]
        rest = [person(x) for x in same if x.startswith("way ") and not x.startswith(kind)]
        return total + min(mine)*(q["adults"] - n) + min(rest)*q["adults"] if rest else None

    todo = {}
    for name in lowest:
        total = least(name)
        if name not in opened and total is not None and (best is None or total + 1 <= best):
            sites = [site for site, x in listed[name].items() if x is not None and not is_text(x)]
            todo[name] = {"trip_from": str(round(total, 2)), "listed": {site: listed[name][site] for site in sites},
                          "links": {site: searches[name][site]["link"] for site in sites}}
    extra = {"ways_to_buy": buy}
    if todo:
        todo = dict(sorted(todo.items(), key=lambda x: Decimal(x[1]["trip_from"])))
        return (f"open the cheapest offer of the first search in ways_open ({len(todo)} left), with the luggage that is needed, "
                "and add it to tickets with its name in way"), {"ways_open": todo, **extra}
    if uneven(q):
        if not buy["cheapest"]:
            extra["nothing_confirmed"] = "no set of tickets carries every bag. lowest_confirmed has no luggage: do not give it as the answer"
        each = [[10]*q["adults"] if x else [] for x in bags(q)]
        if q["adults"] > 1 and max(max(x, default=0) for x in bags(q)) >= 10:
            extra["with_10_kg_each"] = ways_to_buy({**q, "bags": each}, rows)["cheapest"]
    return None, extra


def still_to_do(q, data, found):
    """What is left before the traveller can get an answer: pages to read, then listed prices that can still be lower.

    data["read"] = {site: {day: lowest usable price in its list, or None when nothing is usable}}. A text in place of a
    price, or of a whole site, says why it could not be read. The day "other days" can carry one text for all the rest.
    data["opened"] = the same for prices that were different after opening them. It does not change the choice of days.
    data["one_way"] = Traveloka's one-way prices for a large search: {"out": {day: price}, "back": {day: price}}.
    data["no_bag"] = {day: Google's lowest price without luggage}, when paid luggage counts too.
    data["ways"] = {name from ways_missing: {site: price, None or text}}. data["tickets"] = the tickets opened for them."""
    searches, read, opened, one_way = plan(q), data["read"], data.get("opened") or {}, data.get("one_way") or {}
    places = (*next(iter(searches.values())), "google business")
    for part in (read, opened):
        for site, x in part.items():
            if site not in places or not (isinstance(x, str) and part is read
                                          or isinstance(x, dict) and set(x) <= {*searches, "other days"}):
                raise ValueError("Check the sites and days in read and opened: " + site)
    (prices, not_read), missing, todo = split(read), {}, "NOT FINISHED, do not answer yet: "

    def unread(site, wanted):
        """Up to FORGOT unread days get a link. More than that were left out: say how many."""
        days_left = gaps(read.get(site, {}), [search_key(q, d, r, cabin) for d, r in wanted for cabin in cabins(q)])
        for key in days_left if len(days_left) <= FORGOT else ():
            missing.setdefault(key, {})[site] = searches[key][site]
        return len(days_left) if len(days_left) > FORGOT else 0

    every, first = pairs(q), middle(q)
    large = len(first) < len(every)
    left = {site: unread(site, first) for site in daily(q) if not (large and site == "traveloka")}
    if large and not isinstance(read.get("traveloka"), str):
        # A sum of two one-way prices stands for Traveloka until its page for the return is read.
        for way, wanted in zip(("out", "back"), map(set, zip(*every))):
            left[f"traveloka one_way {way}"] = len(gaps(one_way.get(way, {}), wanted))
        prices["traveloka"] = {**add_up(q, one_way), **prices.get("traveloka", {})}
    left = [f"{site} {n}" for site, n in left.items() if n]
    if left:
        return {"status": todo + "give the lowest usable price of every day from step 2. Days not given: " + ", ".join(left)}
    ranked = ranking(q, prices)
    if large and not missing:
        more = list(dict.fromkeys(key[:10] for key in ranked))[:5]
        sites = [x for x in ("google", "skyscanner") if unread(x, [p for p in every if p[0] in more and p not in first])]
        if sites:
            return {"status": todo + "read these pages with the other lengths of stay and add their prices to read",
                    **overview(q, more, sites)}
    if missing:
        return {"status": todo + "read the links in missing first and add their prices to read", "missing": missing}
    for key, sites in best_days(q, prices).items():
        for site, link in sites.items():
            if gaps(read.get(site, {}), [key]):
                missing.setdefault(key, {})[site] = link
    lower = []
    for site, listed in prices.items():
        for key, price in {**listed, **opened.get(site, {})}.items() if site != "google business" else ():
            if price is None or is_text(price):
                continue
            cabin = cabin_of(q, key)
            totals = [found["lowest_confirmed"][cabin]]
            if site == "trip.com":
                # Its list shows the price for payment by FPX, which can be lower than the total for everybody else.
                totals.append(found.get("lowest_with_fpx", {}).get(cabin))
            if site not in SHOW_LUGGAGE:
                # Such a price can at best be luggage by the airline's rule again, so it must beat that total too.
                totals.append(found.get("lowest_by_airline_rule", {}).get(cabin))
            limit = min((Decimal(x) for x in totals if x), default=None)
            # Google lists the total for everybody, the other sites the price for one person. All of them list whole
            # ringgit, so less than 1 is no difference.
            people = 1 if site == "google" else q["adults"]
            if limit is None or (number(price) + 1)*people <= limit:
                lower.append((number(price)*people, key, site))
    # Equal prices: the best day first.
    lower.sort(key=lambda x: (x[0], ranked.index(x[1]) if x[1] in ranked else len(ranked), x[2]))
    unopened, steps = [site for sites in missing.values() for site in sites], []
    if unopened:
        minutes = -(-max(map(unopened.count, unopened))*SECONDS // 60)
        steps.append(f"read the {len(unopened)} links in missing, one tab per site, about {minutes} min, and add the prices to read")
    if lower and len(found["confirmed"]) + len(found["not_confirmed"]) < ENOUGH:
        steps.append(f"open the offers in open_next one by one, because {len(lower)} listed prices can still be lower")
    if not steps:
        step, extra = ways_left(q, data, found)
        steps += [step] if step else []
    else:
        extra = {}
    done = "FINISHED, answer now" + (f" and name the {len(lower)} lower prices that were not opened" if lower else "")
    return {"status": todo + "; then ".join(steps) if steps else done, "missing": missing,
            "open_next": [{"price": str(price), "day": key, "site": site, "link": searches[key][site]}
                          for price, key, site in lower[:5]],
            "lower_prices_left": len(lower), **extra, **({"not_read": not_read} if not_read else {})}


if __name__ == "__main__":
    data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))  # Windows can put a mark at the start of a file
    query = data["query"]
    offers = compare(query, data.get("offers") or [])
    if data.get("read"):
        answer = {**still_to_do(query, data, offers), **offers}
    else:
        answer = offers if data.get("offers") else overview(query)
    print(json.dumps(answer, indent=1))
