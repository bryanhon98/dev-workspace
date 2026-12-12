#!/usr/bin/env python3
"""Read-only flight price check across several engines, in MYR, in parallel.

Each engine is loaded ONCE in its own headless page. The script reads the text the
page itself shows. It does not call private endpoints, replay cookies or tokens,
or hide that it is automated. On a CAPTCHA or bot check it reports "blocked".

Usage:
  python skills/custom/flights-finder/scripts/flight_search.py KUL BKK 2027-02-11
  python skills/custom/flights-finder/scripts/flight_search.py KUL KCH 2027-02-10 --engines cheapflights,kayak
  python skills/custom/flights-finder/scripts/flight_search.py KUL PEK 2027-02-04 --return-date 2027-02-21 --engines cheapflights,skyscanner
Options: --headed shows the window; --chrome uses your installed Chrome; --profile keeps cookies between runs (folder is git-ignored).
Return trips are supported for cheapflights and skyscanner only; other engines are skipped.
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

# Verified in tests (see flights-finder). Add a city only after checking its codes.
SKYSCANNER_CITY = {"KUL": "kulm", "BKK": "bkkt", "KCH": "kch", "PEK": "bjsa"}
KIWI_SLUG = {"KUL": "kuala-lumpur-malaysia", "BKK": "bangkok-thailand",
             "KCH": "kuching-malaysia", "PEK": "beijing-china"}
GOOGLE_CITY = {"KUL": "Kuala Lumpur", "BKK": "Bangkok", "KCH": "Kuching", "PEK": "Beijing"}
AIRLINES = ["AirAsia X", "Thai AirAsia", "Indonesia AirAsia", "AirAsia", "Batik Air", "Malaysia Airlines",
            "Firefly", "Thai Vietjet Air", "Thai Airways", "Scoot", "Singapore Airlines",
            "China Southern", "Cathay Pacific", "Malindo Air"]
BLOCK_WORDS = ("captcha", "are you a human", "person or a robot", "are you a robot", "not a robot",
               "access denied", "unusual traffic", "verify you are", "press & hold", "press and hold",
               "just a moment", "checking your browser")
MONTH_END = re.compile(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s*$")
# Comma-grouped numbers first (needs at least one ",ddd"), then plain digits: "RM 1210" must stay 1210.
PRICE = re.compile(r"(?:RM|MYR)\s?((?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?)")


def blocked_trigger(text, url=""):
    """Return the bot-check phrase found in the page text or URL, else None."""
    low = text.lower()
    hit = next((w for w in BLOCK_WORDS if w in low), None)
    return hit or ("captcha in url" if "captcha" in url.lower() else None)


def urls(engine, o, d, day, ret=None):
    y, m, dd = day.split("-")
    if ret and engine not in ("cheapflights", "skyscanner"):
        return None  # return-trip links not verified for this engine
    if engine == "cheapflights":
        back = "/" + ret if ret else ""  # no nested quotes in the f-string: works before Python 3.12
        return f"https://www.cheapflights.com.my/flight-search/{o}-{d}/{day}{back}/1adults?sort=price_a"
    if engine == "kayak":
        return f"https://www.kayak.com.my/flights/{o}-{d}/{day}?sort=price_a"
    if engine == "skyscanner":
        if o not in SKYSCANNER_CITY or d not in SKYSCANNER_CITY:
            return None
        return (f"https://www.skyscanner.com.my/transport/flights/{SKYSCANNER_CITY[o]}/{SKYSCANNER_CITY[d]}/"
                f"{y[2:]}{m}{dd}/{ret.replace('-', '')[2:] + '/' if ret else ''}?adultsv2=1&cabinclass=economy&currency=MYR" + ("&rtn=1&outboundaltsenabled=false&inboundaltsenabled=false" if ret else ""))
    if engine == "kiwi":
        if o not in KIWI_SLUG or d not in KIWI_SLUG:
            return None
        return f"https://www.kiwi.com/en/search/results/{KIWI_SLUG[o]}/{KIWI_SLUG[d]}/{day}/no-return/"
    if engine == "google":
        if o not in GOOGLE_CITY or d not in GOOGLE_CITY:
            return None  # Google drops AirAsia and Batik on bare airport codes: use city names only
        return ("https://www.google.com/travel/flights?q=Flights+from+"
                f"{GOOGLE_CITY[o].replace(' ', '+')}+to+{GOOGLE_CITY[d].replace(' ', '+')}"
                f"+on+{day}+one+way+economy+1+passenger&hl=en&curr=MYR")
    return None


def parse(text):
    """Return (cheapest_price_myr, airline, snippet). Heuristic: lowest plausible RM price on the page."""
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
        found.append((price, mt.start()))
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


async def run_engine(browser, engine, o, d, day, wait_s, ret=None):
    url = urls(engine, o, d, day, ret)
    if url is None:
        return {"engine": engine, "status": "skipped", "note": "no verified link or code for this city or trip type"}
    ctx = browser if hasattr(browser, "pages") else await browser.new_context(
        locale="en-MY", viewport={"width": 1280, "height": 900})
    page = await ctx.new_page()
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        last, stable, waited = None, 0, 0
        while waited < wait_s:  # never accept before 10 s: results stream in  # prices stream in: stop when the lowest price is stable for 3 reads
            await page.wait_for_timeout(2000)
            waited += 2
            text = await page.inner_text("body")
            hit = blocked_trigger(text, page.url)
            if hit:
                return {"engine": engine, "status": "blocked", "trigger": hit,
                        "page_text_start": " ".join(text.split())[:160],
                        "note": "bot check shown; not worked around"}
            price, airline, _ = parse(text)
            stable = stable + 1 if (price is not None and price == last) else 0
            last = price
            if stable >= 3 and waited >= 10:
                break
        text = await page.inner_text("body")
        hit = blocked_trigger(text, page.url)  # a bot check can appear after the last loop read
        if hit:
            return {"engine": engine, "status": "blocked", "trigger": hit,
                    "page_text_start": " ".join(text.split())[:160],
                    "note": "bot check shown; not worked around"}
        price, airline, snippet = parse(text)
        if price is None:
            usd = "$" in text and "RM" not in text
            return {"engine": engine, "status": "no_price",
                    "note": "prices shown in another currency" if usd else "no MYR price found",
                    "page_text_start": " ".join(text.split())[:160]}
        return {"engine": engine, "status": "ok", "cheapest_price_myr": price, "airline": airline, "context_snippet": snippet,
                "note": "heuristic: lowest RM price on the page; check airline and bags on the seller page"}
    except Exception as exc:  # report, never retry in a loop
        return {"engine": engine, "status": "error", "note": type(exc).__name__}
    finally:
        await page.close()
        if not hasattr(browser, "pages"):
            await ctx.close()


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origin")
    ap.add_argument("destination")
    ap.add_argument("date", help="YYYY-MM-DD, one-way, 1 adult, economy")
    ap.add_argument("--engines", default="cheapflights,kayak,skyscanner,kiwi,google")
    ap.add_argument("--return-date", default=None, help="YYYY-MM-DD (cheapflights and skyscanner only)")
    ap.add_argument("--headed", action="store_true", help="show a normal browser window instead of hidden")
    ap.add_argument("--chrome", action="store_true", help="use your installed Google Chrome")
    ap.add_argument("--profile", action="store_true", help="keep cookies between runs in .flight_browser_profile/")
    ap.add_argument("--wait", type=int, default=25, help="max seconds to wait for prices")
    a = ap.parse_args()
    date.fromisoformat(a.date)
    if a.return_date:
        date.fromisoformat(a.return_date)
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
        results = await asyncio.gather(*[run_engine(browser, e, a.origin.upper(), a.destination.upper(), a.date, a.wait, a.return_date)
                                         for e in engines])
        await browser.close()
    ok = sorted([r for r in results if r["status"] == "ok"], key=lambda r: r["cheapest_price_myr"])
    print(json.dumps({"route": f"{a.origin.upper()}-{a.destination.upper()}", "date": a.date, "return_date": a.return_date,
                      "results": ok + [r for r in results if r["status"] != "ok"]}, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
