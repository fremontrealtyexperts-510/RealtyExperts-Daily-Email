#!/usr/bin/env python3
"""
make-report-card-2026-data.py  <yahoo_dir> <october_release.html> <mnd_now> <mnd_year_ago> <btc_now> <out.json>

Builds the figures for make-report-card-2026-chart.py from downloaded files:
  <yahoo_dir>/{MRNA,GSPC,FICO}.json   Yahoo Finance daily closes (chart API)
  bitcoin's base is Coin Metrics' Dec. 31, 2025 close (PriceUSD, UTC day); <btc_now> is CoinGecko's price.
  Trap: Yahoo's bitcoin bars are UTC days. Read in New York time they slide back a day and the Jan. 1
  close (88,731.98) looks like Dec. 31.
"""
import html, json, os, re, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def ytd(path):
    r = json.load(open(path))["chart"]["result"][0]
    rows = [(datetime.fromtimestamp(t, NY).strftime("%Y-%m-%d"), c)
            for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c]
    base = [x for x in rows if x[0] == "2025-12-31"]
    assert len(base) == 1, path
    assert not (r.get("events") or {}).get("splits"), f"split in {path}"
    return (rows[-1][1] / base[0][1] - 1) * 100, rows[-1], base[0]


def main(ydir, release, now, ago, btc, out):
    d, last = {}, set()
    for key, sym in (("moderna", "MRNA"), ("sp500", "GSPC"), ("fico", "FICO")):
        v, l, b = ytd(os.path.join(ydir, sym + ".json"))
        d[key] = v; last.add(l[0]); print(f"{sym}: {b} -> {l} = {v:+.2f}%")
    assert len(last) == 1, last
    day = datetime.strptime(last.pop(), "%Y-%m-%d")
    d["through"] = day.strftime("Dec. ") + str(day.day)
    u = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=PriceUSD&frequency=1d"
         "&start_time=2025-12-31&end_time=2025-12-31")
    base = float(json.load(urllib.request.urlopen(u, timeout=30))["data"][0]["PriceUSD"])
    d["bitcoin"] = (float(btc) / base - 1) * 100
    print(f"BTC: {base:.2f} -> {btc} = {d['bitcoin']:+.2f}%")
    t = open(release, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?i)</t[dh]>", " | ", re.sub(r"(?is)<(script|style).*?</\1>", "", t))
    t = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)))
    m = re.search(r"San Francisco\s*\|\s*[\d.,]+\s*\|\s*-?[\d.]+\s*%\s*\|\s*-?[\d.]+\s*%\s*\|\s*(-?[\d.]+)\s*%", t)
    d["bayarea"] = float(m.group(1))
    d["inflation"] = float(re.search(r"consumer inflation moderated slightly to ([\d.]+)%", t).group(1))
    d["mortgage_now"], d["mortgage_year_ago"] = float(now), float(ago)
    json.dump(d, open(out, "w"), indent=1)
    print(json.dumps(d))


if __name__ == "__main__":
    if len(sys.argv) != 7:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
