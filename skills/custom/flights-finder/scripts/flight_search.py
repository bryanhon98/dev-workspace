#!/usr/bin/env python3
"""Read-only flight price check across several engines, in MYR, in parallel.

Each engine is loaded ONCE in its own page. The script reads the text the page itself
shows. It does not call private endpoints, replay cookies or tokens, or hide that it is
automated. On a CAPTCHA or bot check it reports "blocked".

Usage:
  python skills/custom/flights-finder/scripts/flight_search.py KUL BKK 2027-02-11
  python ...flight_search.py KUL BKK 2027-02-11 --return-date 2027-02-21 --adults 2
  python ...flight_search.py KUL PEK 2027-02-04 --cabin business --engines cheapflights,kayak
Options:
  --return-date YYYY-MM-DD   round trip (every engine builds a return link)
  --adults N                 1 to 9 adults (default 1)
  --cabin economy|premium|business|first
  --map ENGINE:CODE=VALUE    give an engine's own city value for a code, e.g. --map kiwi:SIN=singapore-singapore
  --headed / --chrome / --profile / --wait   see the options in --help

Each result has "search_confirmed". The script looks for the dates, the number of
travellers and the cabin in the page text. If one is missing, the status is "unconfirmed":
the price may belong to a different search, so do not report it as a checked fare.
This is a weak text check, not proof. Bags cannot be set or read here.
Setup (run once yourself):
  python -m pip install playwright
  python -m playwright install chromium
"""
import argparse
import asyncio
import json
import re
import sys
from datetime import date

CABINS = ("economy", "premium", "business", "first")
# Verified in tests (see flights-finder). Add a city only after checking its codes.
SKYSCANNER_CITY = {"KUL": "kulm", "BKK": "bkkt", "KCH": "kch", "PEK": "bjsa"}
KIWI_SLUG = {"KUL": "kuala-lumpur-malaysia", "BKK": "bangkok-thailand",
             "KCH": "kuching-malaysia", "PEK": "beijing-china"}
# Google takes plain city names, so this map is safe to extend. Airport codes alone hide AirAsia and Batik.
GOOGLE_CITY = {"KUL": "Kuala Lumpur", "BKK": "Bangkok", "DMK": "Bangkok", "KCH": "Kuching", "PEK": "Beijing",
               "SIN": "Singapore", "HKG": "Hong Kong", "TPE": "Taipei", "NRT": "Tokyo", "HND": "Tokyo",
               "ICN": "Seoul", "DPS": "Bali", "CGK": "Jakarta", "MNL": "Manila", "SGN": "Ho Chi Minh City",
               "HAN": "Hanoi", "PEN": "Penang", "BKI": "Kota Kinabalu", "LGK": "Langkawi", "JHB": "Johor Bahru",
               "SYD": "Sydney", "LHR": "London", "PVG": "Shanghai", "CAN": "Guangzhou", "HKT": "Phuket"}
AIRLINES = ["AirAsia X", "Thai AirAsia", "Indonesia AirAsia", "AirAsia", "Batik Air", "Malaysia Airlines",
            "Firefly", "Thai Vietjet Air", "Thai Airways", "Scoot", "Singapore Airlines",
            "China Southern", "Cathay Pacific", "Malindo Air"]
BLOCK_WORDS = ("captcha", "are you a human", "person or a robot", "are you a robot", "not a robot",
               "access denied", "unusual traffic", "verify you are", "press & hold", "press and hold",
               "just a moment", "checking your browser", "performing security verification",
               "security service to protect")
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
MONTH_END = re.compile(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s*$")
# Comma-grouped numbers first (needs at least one ",ddd"), then plain digits: "RM 1210" must stay 1210.
PRICE = re.compile(r"(?:RM|MYR)\s?((?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?)")
CABIN_WORD = {"premium": "premium economy", "business": "business", "first": "first"}
SKYSCANNER_CABIN = {"economy": "economy", "premium": "premiumeconomy", "business": "business", "first": "first"}


def blocked_trigger(text, url=""):
    """Return the bot-check phrase found in the page text or URL, else None."""
    low = text.lower()
    hit = next((w for w in BLOCK_WORDS if w in low), None)
    return hit or ("captcha in url" if "captcha" in url.lower() else None)


def date_seen(text, iso):
    """True if the page text shows the date as '11 Feb', 'Feb 11', '11th February' or the ISO form."""
    _, m, d = iso.split("-")
    mon, day, low = MONTHS[int(m) - 1], int(d), text.lower()
    if iso in low:
        return True
    pat = rf"(?:\b0?{day}(?:st|nd|rd|th)?\s*{mon}[a-z]*\b|\b{mon}[a-z]*\.?\s*0?{day}(?:st|nd|rd|th)?\b)"
    if re.search(pat, low) is not None:
        return True
    mm = int(m)  # numeric forms such as "Thu 11/2", "11/02" or "11.02" (day first, as in Malaysia)
    return re.search(rf"(?<![0-9/.]){day:02d}\s*[/.]\s*0?{mm}(?![0-9])|(?<![0-9/.]){day}\s*[/.]\s*0?{mm}(?![0-9])", low) is not None


def date_in_url(url, iso):
    """The page address still carries the date we asked for (the site did not redirect to another search)."""
    y, m, d = iso.split("-")
    return bool(url) and (iso in url or f"{y[2:]}{m}{d}" in url or f"{y}{m}{d}" in url)


def travellers_seen(text, adults):
    if adults == 1:
        return True  # one adult is the default and many sites do not print it
    if re.search(rf"\b{adults}\s*(?:adults?|travell?ers?|passengers?|guests?)\b", text.lower()):
        return True
    return party_size_evidence(text, adults)  # some pages show "RM 683" and "RM 1,366 total" instead of a count


def cabin_seen(text, cabin):
    return cabin == "economy" or CABIN_WORD[cabin] in text.lower()


def echo_check(text, day, ret, adults, cabin, url=""):
    """Does the page repeat the search we asked for? A weak check: it catches a wrong date or party size.
    A date also counts as seen when the final page address still carries it (no redirect to another search)."""
    checks = {"dates": date_seen(text, day) or date_in_url(url, day),
              "travellers": travellers_seen(text, adults), "cabin": cabin_seen(text, cabin)}
    if ret:
        checks["return_date"] = date_seen(text, ret) or date_in_url(url, ret)
    return checks


def is_settled(reads, waited, need=4, min_wait=12):
    """True when the lowest price has been the same for the last `need` reads and at least `min_wait` seconds passed.
    Google and others stream results in, so a price that held for only a few seconds can still be wrong."""
    return waited >= min_wait and len(reads) >= need and reads[-1] is not None and len(set(reads[-need:])) == 1


def price_basis(snippet):
    low = snippet.lower()
    if re.search(r"per person|per traveller|per traveler|/person|\bpp\b", low):
        return "per_person"
    return "total" if "total" in low else "unknown"


def urls(engine, o, d, day, ret=None, adults=1, cabin="economy", maps=None):
    y, m, dd = day.split("-")
    mapped = (maps or {}).get(engine, {})
    back = "/" + ret if ret else ""
    cabin_seg = "" if cabin == "economy" else cabin + "/"  # unverified path form: the echo check guards it
    if engine in ("cheapflights", "kayak"):
        host = ("https://www.cheapflights.com.my/flight-search/" if engine == "cheapflights"
                else "https://www.kayak.com.my/flights/")
        return f"{host}{o}-{d}/{day}{back}/{cabin_seg}{adults}adults?sort=price_a"
    if engine == "skyscanner":
        a, b = mapped.get(o, SKYSCANNER_CITY.get(o)), mapped.get(d, SKYSCANNER_CITY.get(d))
        if not a or not b:
            return None
        rt = ret.replace("-", "")[2:] + "/" if ret else ""
        extra = "&rtn=1&outboundaltsenabled=false&inboundaltsenabled=false" if ret else ""
        return (f"https://www.skyscanner.com.my/transport/flights/{a}/{b}/{y[2:]}{m}{dd}/{rt}"
                f"?adultsv2={adults}&cabinclass={SKYSCANNER_CABIN[cabin]}&currency=MYR{extra}")
    if engine == "kiwi":
        a, b = mapped.get(o, KIWI_SLUG.get(o)), mapped.get(d, KIWI_SLUG.get(d))
        if not a or not b:
            return None
        return (f"https://www.kiwi.com/en/search/results/{a}/{b}/{day}/{ret or 'no-return'}/"
                f"?adults={adults}&cabinClass={cabin}")  # unverified query form: the echo check guards it
    if engine == "google":
        a, b = mapped.get(o, GOOGLE_CITY.get(o)), mapped.get(d, GOOGLE_CITY.get(d))
        if not a or not b:
            return None  # Google drops AirAsia and Batik on bare airport codes: use city names only
        trip = f"returning+{ret}" if ret else "one+way"
        cab = "premium+economy" if cabin == "premium" else cabin
        pax = f"{adults}+passenger" + ("s" if adults > 1 else "")
        return ("https://www.google.com/travel/flights?q=Flights+from+"
                f"{a.replace(' ', '+')}+to+{b.replace(' ', '+')}+on+{day}+{trip}+{cab}+{pax}&hl=en&curr=MYR")
    return None


def parse_prices(text):
    """All plausible fare prices as (price, position, labelled_total). Skips fees, dates, progress bars and promos."""
    found = []
    for mt in PRICE.finditer(text):
        amount = float(mt.group(1).replace(",", ""))
        price = int(amount) if amount.is_integer() else amount
        if price < 50:  # ignore fees and stray numbers
            continue
        before = text[max(0, mt.start() - 40):mt.start()].lower()
        if "travel on" in before or "any dates" in before:  # hint for another date, not a fare
            continue
        if text[mt.end():mt.end() + 1] == "%":  # "MYR 75% complete" is a progress bar
            continue
        if before.rstrip().endswith("+"):  # add-on fee such as "+RM55"
            continue
        if MONTH_END.search(before):  # date-strip price for another day, e.g. "Sat 13 Feb RM293"
            continue
        if before.rstrip().endswith(("save", "saving", "off")):  # promo text, not a fare
            continue
        found.append((price, mt.start(), text[mt.end():mt.end() + 12].lower().lstrip().startswith("total")))
    return found


def party_size_evidence(text, adults):
    """True if a price labelled 'total' equals another price times the number of adults (e.g. RM 683 and RM 1,366 total)."""
    found = parse_prices(text)
    totals = [p for p, _, is_total in found if is_total]
    singles = [p for p, _, is_total in found if not is_total]
    return any(abs(t - s * adults) <= 2 for t in totals for s in singles)


def parse(text, adults=1):
    """Return (cheapest_price_myr, airline, snippet). Heuristic: lowest plausible RM price on the page.
    With more than one adult, prices the page labels 'total' win over per-person prices."""
    found = [(p, pos) for p, pos, _ in parse_prices(text)]
    if adults > 1:
        labelled = [(p, pos) for p, pos, is_total in parse_prices(text) if is_total]
        found = labelled or found
    if not found:
        return None, None, ""
    low = min(p for p, _ in found)
    airline_at = None
    first_pos = None
    for price, pos in found:  # prefer an occurrence of the lowest price that has an airline just before it
        if price != low:
            continue
        first_pos = pos if first_pos is None else first_pos
        window = text[max(0, pos - 200):pos]
        hits = [(window.rfind(n), n) for n in AIRLINES if n in window]
        if hits:
            airline_at = (max(hits)[1], pos)
            break
    pos = airline_at[1] if airline_at else first_pos
    snippet = " ".join(text[max(0, pos - 160):pos + 60].split())
    return low, (airline_at[0] if airline_at else None), snippet


async def run_engine(browser, engine, o, d, day, wait_s, ret=None, adults=1, cabin="economy", maps=None):
    url = urls(engine, o, d, day, ret, adults, cabin, maps)
    if url is None:
        return {"engine": engine, "status": "skipped", "note": "no verified link or code for this city; use --map"}
    ctx = browser if hasattr(browser, "pages") else await browser.new_context(
        locale="en-MY", viewport={"width": 1280, "height": 900})
    page = await ctx.new_page()
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        reads, waited, lowest_seen = [], 0, None
        while waited < wait_s:  # prices stream in: stop only when the lowest price has held for several reads
            await page.wait_for_timeout(2000)
            waited += 2
            text = await page.inner_text("body")
            hit = blocked_trigger(text, page.url)
            if hit:
                return {"engine": engine, "status": "blocked", "trigger": hit,
                        "page_text_start": " ".join(text.split())[:160],
                        "note": "bot check shown; not worked around"}
            price, airline, _ = parse(text, adults)
            reads.append(price)
            if price is not None:
                lowest_seen = price if lowest_seen is None else min(lowest_seen, price)
            if is_settled(reads, waited):
                break
        text = await page.inner_text("body")
        hit = blocked_trigger(text, page.url)  # a bot check can appear after the last loop read
        if hit:
            return {"engine": engine, "status": "blocked", "trigger": hit,
                    "page_text_start": " ".join(text.split())[:160],
                    "note": "bot check shown; not worked around"}
        for _ in range(2):  # no price yet: wait on the same page, up to 2 x 10 s, never a reload
            if parse(text, adults)[0] is not None:
                break
            await page.wait_for_timeout(10000)
            text = await page.inner_text("body")
            hit = blocked_trigger(text, page.url)
            if hit:
                return {"engine": engine, "status": "blocked", "trigger": hit,
                        "page_text_start": " ".join(text.split())[:160],
                        "note": "bot check shown; not worked around"}
        price, airline, snippet = parse(text, adults)
        if price is None:
            usd = "$" in text and "RM" not in text
            return {"engine": engine, "status": "no_price",
                    "note": "prices shown in another currency" if usd else "no MYR price found",
                    "page_text_start": " ".join(text.split())[:160]}
        checks = echo_check(text, day, ret, adults, cabin, page.url)
        confirmed = all(checks.values())
        note = "heuristic: lowest RM price on the page; check airline and bags on the seller page"
        if lowest_seen is not None and lowest_seen < price:
            note = (f"a lower price ({lowest_seen}) was seen while the page loaded and then disappeared; "
                    "treat this result with care. " + note)
        if not confirmed:
            note = ("page text does not repeat: " + ", ".join(k for k, v in checks.items() if not v)
                    + ". The price may belong to a different search; confirm in the page before using it.")
        return {"engine": engine, "status": "ok" if confirmed else "unconfirmed", "cheapest_price_myr": price,
                "airline": airline, "price_basis": price_basis(snippet), "search_confirmed": confirmed,
                "settled": is_settled(reads, waited), "lowest_seen_myr": lowest_seen,
                "checks": checks, "context_snippet": snippet, "note": note}
    except Exception as exc:  # report, never retry in a loop
        return {"engine": engine, "status": "error", "note": type(exc).__name__}
    finally:
        await page.close()
        if not hasattr(browser, "pages"):
            await ctx.close()


def parse_maps(items):
    maps = {}
    for item in items or []:
        try:
            left, value = item.split("=", 1)
            engine, code = left.split(":", 1)
        except ValueError:
            sys.exit(f"--map needs ENGINE:CODE=VALUE, got: {item}")
        maps.setdefault(engine.strip().lower(), {})[code.strip().upper()] = value.strip()
    return maps


def main_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origin")
    ap.add_argument("destination")
    ap.add_argument("date", help="YYYY-MM-DD departure")
    ap.add_argument("--engines", default="cheapflights,kiwi,google",
                    help="default skips kayak (same prices as cheapflights in testing) and skyscanner (blocks this script)")
    ap.add_argument("--return-date", default=None, help="YYYY-MM-DD for a round trip")
    ap.add_argument("--adults", type=int, default=1, help="1 to 9 adults")
    ap.add_argument("--cabin", choices=CABINS, default="economy")
    ap.add_argument("--map", action="append", metavar="ENGINE:CODE=VALUE", help="engine's own value for a city code")
    ap.add_argument("--headed", action="store_true", help="show a normal browser window instead of hidden")
    ap.add_argument("--chrome", action="store_true", help="use your installed Google Chrome")
    ap.add_argument("--profile", action="store_true", help="keep cookies between runs in .flight_browser_profile/")
    ap.add_argument("--wait", type=int, default=40, help="max seconds to wait for prices")
    a = ap.parse_args(argv)
    if not 1 <= a.adults <= 9:
        ap.error("--adults must be 1 to 9")
    if date.fromisoformat(a.date) < date.today():
        ap.error("departure date is in the past")
    if a.return_date and date.fromisoformat(a.return_date) < date.fromisoformat(a.date):
        ap.error("return date is before departure")
    a.maps = parse_maps(a.map)
    return a


async def main():
    a = main_args()
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        sys.exit("Playwright is not installed. Run: python -m pip install playwright ; python -m playwright install chromium")
    async with async_playwright() as p:
        opts = {"channel": "chrome"} if a.chrome else {}
        if a.profile:  # one shared context (and its cookies) for all engines
            browser = await p.chromium.launch_persistent_context(
                ".flight_browser_profile", headless=not a.headed, locale="en-MY", **opts)
        else:
            browser = await p.chromium.launch(headless=not a.headed, **opts)
        engines = [e.strip() for e in a.engines.split(",") if e.strip()]
        results = await asyncio.gather(*[
            run_engine(browser, e, a.origin.upper(), a.destination.upper(), a.date, a.wait, a.return_date,
                       a.adults, a.cabin, a.maps) for e in engines])
        await browser.close()
    by_price = lambda r: r["cheapest_price_myr"]  # noqa: E731
    ok = sorted([r for r in results if r["status"] == "ok"], key=by_price)
    unconfirmed = sorted([r for r in results if r["status"] == "unconfirmed"], key=by_price)
    rest = [r for r in results if r["status"] not in ("ok", "unconfirmed")]
    print(json.dumps({"route": f"{a.origin.upper()}-{a.destination.upper()}", "date": a.date,
                      "return_date": a.return_date, "adults": a.adults, "cabin": a.cabin,
                      "bags": "not set or read by this script",
                      "results": ok + unconfirmed + rest}, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
