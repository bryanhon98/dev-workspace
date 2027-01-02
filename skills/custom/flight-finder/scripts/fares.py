"""Build search links, say what is left to read or open, and check the offers. Read JSON on stdin. No network access."""
import base64
import json
import re
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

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


def airlines(q):
    """Airlines to keep and airlines to leave out. Both empty means every airline."""
    only = q.get("airlines", [])
    return only, NO_BAG if not only and number(q["kg"]) and not q.get("paid_bags") else []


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

    def leg(day, start, end):
        ends = [blob(f, num(1, 1) + blob(2, x.encode())) for f, xs in ((13, start), (14, end)) for x in xs]
        stops = num(5, q["max_stops"]) if q.get("max_stops") is not None else b""
        # 6 = only these airlines, 7 = every airline except these
        only, without = airlines(q)
        names = b"".join(blob(6, x.encode()) for x in only) + b"".join(blob(7, x.encode()) for x in without)
        return blob(3, blob(2, day.encode()) + stops + names + b"".join(ends))

    a, b = airports(q)
    data = num(1, 28) + num(2, 2) + leg(d, a, b) + (leg(r, b, a) if r else b"") + num(8, 1)*q["adults"]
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
    bag, direct = number(q["kg"]), q.get("max_stops") == 0
    kayak = f"flight-search/{','.join(a)}-{','.join(b)}/{d}/{r + '/' if r else ''}{path}{n}adults?sort=price_a"

    def only(*rules):
        """momondo and Cheapflights: cfc=1;bfc=1 keeps tickets with a cabin bag and a check-in bag in the price."""
        rules = [x for x in ("stops=0" if direct else "", *rules) if x]
        return "&fs=" + ";".join(rules) if rules else ""

    return {
        "google": google(q, d, r, cabin),
        "skyscanner": (f"https://www.skyscanner.com.my/transport/flights/{place(a, 1)[0]}/{place(b, 1)[0]}/{'/'.join(short)}/".lower()
                       + f"?adultsv2={n}&cabinclass={sky}&currency={money}&locale=en-GB&market=MY&rtn={int(bool(r))}"
                       + f"&sortby=cheapest&outboundaltsenabled=false&inboundaltsenabled=false"
                       + ("&fare-attributes=checked-bag" if bag else "")
                       + ("&stops=!oneStop,!twoPlusStops" if direct else "")),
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
    number(q["kg"])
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
    one_way = {k: v for k, v in q.items() if k not in ("nights", "return")}
    ways = {"way out": ([a, b], sorted({d for d, _ in dates})), "way back": ([b, a], sorted({r for _, r in dates}))}
    return {way: dict(one_way, route=route, dates=[found[0], found[-1]]) for way, (route, found) in ways.items()}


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
    kg, every, first, result = number(q["kg"]), pairs(q), middle(q), []
    bag = f",{kg}" if kg else ""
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
                    result.append(dict(page, run=f"ff(1{bag})",
                                       covers=f"{len(wanted)} {'date pairs' if wanted[0][1] else 'days'}, one link each",
                                       links=[found[search_key(trip, *x, cabin)][site] for part in runs(wanted) for x in part]))
                    continue
                for part in runs(wanted):
                    covers = [way, f"{part[0][0]} to {part[-1][0]}", f"{nights(part[0])} nights" if part[0][1] else ""]
                    result.append(dict(page, run=f"ff({len(part)}{bag})", covers=", ".join(x for x in covers if x),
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
    shown = ranking(q, {site: x for site, x in prices.items() if site in SHOW_LUGGAGE}) if q.get("kg") else []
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
        if row.get(field) and not (field == "luggage_bundle" and q.get("paid_bags")):
            issues.append(field)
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
    need = number(q["kg"])
    if need:
        weights = row.get("kg_each_leg") or []
        if not isinstance(weights, list) or len(weights) != legs or any(
                w is None or number(w) < need for w in weights):
            issues.append("checked weight")
            total = None
        if row.get("bag_cost") is None:
            issues.append("bag charge")
            total = None
        elif number(row["bag_cost"]) and not q.get("paid_bags"):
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
    return {**answer, "confirmed": confirmed, "not_confirmed": open_, "rejected": rejected}


def still_to_do(q, data, found):
    """What is left before the traveller can get an answer: pages to read, then listed prices that can still be lower.

    data["read"] = {site: {day: lowest usable price in its list, or None when nothing is usable}}. A text in place of a
    price, or of a whole site, says why it could not be read. The day "other days" can carry one text for all the rest.
    data["opened"] = the same for prices that were different after opening them. It does not change the choice of days.
    data["one_way"] = Traveloka's one-way prices for a large search: {"out": {day: price}, "back": {day: price}}."""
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
    done = "FINISHED, answer now" + (f" and name the {len(lower)} lower prices that were not opened" if lower else "")
    return {"status": todo + "; then ".join(steps) if steps else done, "missing": missing,
            "open_next": [{"price": str(price), "day": key, "site": site, "link": searches[key][site]}
                          for price, key, site in lower[:5]],
            "lower_prices_left": len(lower), **({"not_read": not_read} if not_read else {})}


if __name__ == "__main__":
    data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))  # Windows can put a mark at the start of a file
    query = data["query"]
    offers = compare(query, data.get("offers") or [])
    if data.get("read"):
        answer = {**still_to_do(query, data, offers), **offers}
    else:
        answer = offers if data.get("offers") else overview(query)
    print(json.dumps(answer, indent=1))
