#!/usr/bin/env python3
"""Fetch BoilerJuice daily heating-oil price history and write a local JSON
the Heating-card chart reads from /local/heating-oil/data.json.

One polite request per region per run (intended: once a day). Data is
BoilerJuice's published daily 1,000 L Kerosene28 price (ex 5% VAT); the
inc-VAT series is derived client-side (x1.05) so we don't re-fetch it.
"""
import json, time, urllib.request, urllib.error, os, sys

BASE = "https://www.boilerjuice.com/uk/ajax/price_chart"
DAYS = 1500          # ~4 years -> covers every range button client-side
REGIONS = [          # (area code, key, label)
    (0, "uk",        "UK Average"),
    (1, "england",   "England"),
    (2, "wales",     "Wales"),
    (3, "scotland",  "Scotland"),
    (4, "nireland",  "Northern Ireland"),
]
OUT = "/config/www/heating-oil/data.json"

MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}


def iso(datestr):
    # "May 20 2026" -> "2026-05-20"
    mon, day, year = datestr.split()
    return f"{year}-{MONTHS[mon]:02d}-{int(day):02d}"


def fetch(area):
    url = f"{BASE}?area={area}&oilType=1&days={DAYS}&vat=0&ex=0"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    })
    raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    # endpoint returns a Google Charts DataTable in Ruby-hash syntax
    data = json.loads(raw.replace("=>", ":").replace("nil", "null"))
    rows = []
    for r in data["rows"]:
        c = r["c"]
        d, v = c[0]["v"], c[-1]["v"]
        if d is None or v is None:
            continue
        rows.append([iso(d), round(float(v), 2)])
    if not rows:
        raise ValueError("no rows parsed")
    return rows


def main():
    series, current = {}, {}
    for area, key, label in REGIONS:
        rows = fetch(area)
        series[key] = {"label": label, "rows": rows}
        current[key] = rows[-1][1]
        time.sleep(1)  # be polite between requests
    out = {
        "updated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "source": "BoilerJuice daily 1,000L Kerosene28, ex 5% VAT",
        "current": current,
        "series": series,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    os.replace(tmp, OUT)   # atomic; old file survives if a fetch failed above
    print(f"wrote {OUT}: {len(series)} regions, latest UK {current.get('uk')}p")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"heating_oil_fetch failed: {e}", file=sys.stderr)
        sys.exit(1)
