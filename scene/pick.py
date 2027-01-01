"""Chooses which driving clip the README shows, from the time and weather in one city.

    python scene/pick.py                       the scene for right now
    python scene/pick.py --at 2027-07-10T18:30 --code 63 --cloud 100     try a moment

Weather comes from Open-Meteo (open source, free, no key). If it cannot be reached,
the clock alone decides and the sky is taken as clear. Standard library only.
"""
import argparse, json, sys, urllib.request
from datetime import datetime, timedelta, timezone

# Moving city? Change this line.
LATITUDE, LONGITUDE = 18.5204, 73.8567   # Pune

IST = timezone(timedelta(hours=5, minutes=30))
SCENES = {"sunrise", "day", "sunset", "night", "day-cloudy", "twilight-cloudy", "day-rain", "twilight-rain", "night-rain"}


def weather():
    url = (f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}"
           "&current=weather_code,cloud_cover&daily=sunrise,sunset&timezone=Asia%2FKolkata&forecast_days=1")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "readme-scene"}), timeout=20) as r:
        d = json.load(r)
    clock = lambda s: datetime.fromisoformat(s).time()
    return d["current"]["weather_code"], d["current"]["cloud_cover"], clock(d["daily"]["sunrise"][0]), clock(d["daily"]["sunset"][0])


def part_of_day(now, rise, set_):
    m = lambda t: t.hour * 60 + t.minute
    n, r, s = m(now), m(rise), m(set_)
    if r - 30 <= n < r + 60: return "sunrise"
    if r + 60 <= n < s - 60: return "day"
    if s - 60 <= n < s + 30: return "sunset"
    return "night"


def sky(code, cloud):
    if code >= 51: return "rain"                        # drizzle, rain, showers, storms (WMO codes)
    if code in (45, 48) or cloud >= 80: return "cloudy"  # fog counts as grey
    return "clear"


def choose(now, code, cloud, rise, set_):
    part, look = part_of_day(now, rise, set_), sky(code, cloud)
    if look == "clear": return part
    if part == "night": return "night-rain" if look == "rain" else "night"
    return ("day" if part == "day" else "twilight") + "-" + look


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--at"); ap.add_argument("--code", type=int); ap.add_argument("--cloud", type=int)
    a = ap.parse_args()
    now = datetime.fromisoformat(a.at) if a.at else datetime.now(IST)
    code, cloud, rise, set_ = 0, 0, datetime(2000, 1, 1, 6, 15).time(), datetime(2000, 1, 1, 18, 30).time()
    try:
        code, cloud, rise, set_ = weather()
    except Exception as e:
        print(f"weather unavailable, using the clock only: {e}", file=sys.stderr)
    code = code if a.code is None else a.code
    cloud = cloud if a.cloud is None else a.cloud
    print(f"{now:%H:%M} IST, weather code {code}, cloud {cloud}%, sun {rise:%H:%M} to {set_:%H:%M}", file=sys.stderr)
    print(choose(now, code, cloud, rise, set_))
