"""Build date-specific searches and compare seller quotes. Read JSON on stdin."""
import json
import re
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal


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


def plan(q):
    a, b = q["route"]
    n = q["adults"]
    if (a == b or not all(re.fullmatch("[A-Z]{3}", x) for x in (a,b,q["currency"]))
            or type(n) is not int or not 1 <= n <= 9):
        raise ValueError("Check airports, currency and party")
    number(q["kg"])
    out = days(q["dates"])
    back = days(q["return"]) if q.get("return") else [None]
    if len(out)*len(back) > 2000:
        raise ValueError("Split long return ranges")
    result = {}
    for d in out:
        for r in back:
            if r and r < d:
                continue
            key = d + ("/"+r if r else "")
            result[key] = {
                "cheapflights": f"https://www.cheapflights.com.my/flight-search/{a}-{b}/{key}/{n}adults?sort=price_a",
                "google": f"https://www.google.com/travel/flights?q=Flights+from+{a}+to+{b}+on+{d}+" +
                          ("returning+"+r if r else "one+way") + f"+{n}+adults&curr={q['currency']}&hl=en",
            }
    if not result:
        raise ValueError("No valid dates")
    return result


def classify(q, row, searches):
    key = row["date"] + ("/"+row["return"] if row.get("return") else "")
    if (key not in searches or any(row[k] != q[k] for k in ("route","adults","cabin"))
            or type(row["adults"]) is not int or row.get("kind") != "ticket"):
        raise ValueError("Wrong itinerary, passengers or quote type")
    if type(row.get("stops")) is not int or not 0 <= row["stops"] <= q.get("max_stops", 99):
        raise ValueError("Check stops")
    if row.get("basis") not in ("party","person") or not re.fullmatch("[A-Z]{3}",row["currency"]):
        raise ValueError("Unknown price basis or currency")
    base = number(row["fare"]) * (q["adults"] if row["basis"] == "person" else 1)
    if not base:
        raise ValueError("Check fare")
    issues = []
    total = base
    if row["currency"] != q["currency"]:
        issues.append("other currency")
    for field in ("seller","flight","time","link","checked_at"):
        if not row.get(field):
            issues.append(field)
    if row.get("link") and not row["link"].startswith("https://"):
        raise ValueError("Check source")
    if row.get("checked_at") and datetime.fromisoformat(row["checked_at"]).tzinfo is None:
        issues.append("timezone")
    for field in ("seller_confirmed","conditions_met"):
        if row.get(field) is not True:
            issues.append(field)
    for field in ("payment_only","expired","price_changed","self_transfer"):
        if row.get(field):
            issues.append(field)
    if number(q.get("cabin_kg",0)):
        bags = row.get("cabin_kg_each_leg")
        if not isinstance(bags,list) or len(bags) != (2 if q.get("return") else 1) or any(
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
        if not isinstance(weights,list) or len(weights) != (2 if q.get("return") else 1) or any(
                w is None or number(w) < need for w in weights):
            issues.append("checked weight")
            total = None
        if row.get("bag_cost") is None:
            issues.append("bag charge")
            total = None
        elif total is not None:
            total += number(row["bag_cost"])
    return key, dict(row, quoted_party=str(base), total=str(total) if total is not None else None,
                     issues=issues)


def compare(q, rows):
    searches = plan(q)
    seen, covered, verified, leads, rejected = set(), set(), [], [], []
    for i, row in enumerate(rows):
        try:
            key, item = classify(q, row, searches)
            signature = json.dumps(item, sort_keys=True)
            if signature in seen:
                continue
            seen.add(signature)
            covered.add(key)
            (leads if item["issues"] else verified).append(item)
        except (KeyError, ValueError, TypeError, ArithmeticError, AttributeError) as exc:
            rejected.append({"index":i, "reason":str(exc)})
    verified.sort(key=lambda x: Decimal(x["total"]))
    leads.sort(key=lambda x: (x["currency"],Decimal(x["quoted_party"])))
    checked = {x["date"] + ("/"+x["return"] if x.get("return") else "") for x in verified}
    return {"without_verified_total":sorted(set(searches)-checked),
            "verified":verified, "leads":leads, "rejected":rejected,
            "without_quotes":sorted(set(searches)-covered)}


if __name__ == "__main__":
    data = json.load(sys.stdin)
    print(json.dumps(compare(data["query"], data["offers"]) if "offers" in data
                     else plan(data["query"]), indent=2))
