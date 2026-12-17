#!/usr/bin/env python3
"""Plan when to post a Marketplace listing, and what to do if it sits.

  python3 when.py --item "Beats Studio3"
  python3 when.py --item "oak dresser" --price 400 --lowest 320 --ics dresser.ics
  python3 when.py --item "kids bike" --free "weekdays 18-21, sat 9-13" --tz America/Chicago

Facebook doesn't publish when Marketplace buyers browse, so this starts from when people
have free time to browse and come get things (evenings, weekend mornings, a day before the
weekend for big items), skips holidays, and checks the item's season. Once your own buyers'
message times are logged (~/.claude/marketplace/buyer-times.csv, written by the scam
spotter), it plans from those instead.

--ics writes calendar reminders you can double-click to add. Plain Python 3.9+.
"""
import argparse
import csv
import math
import os
import re
import sys
import uuid
from collections import Counter
from datetime import date, datetime, time, timedelta

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    ZoneInfo = None

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
BIG = ["couch", "sofa", "sectional", "dresser", "table", "bed", "mattress", "bookshelf", "bookcase",
       "cabinet", "wardrobe", "armoire", "futon", "recliner", "fridge", "refrigerator", "freezer", "washer",
       "dryer", "stove", "oven", "dishwasher", "treadmill", "elliptical", "piano", "grill", "patio",
       "trampoline", "crib", "desk", "tv stand", "hutch", "loveseat", "headboard", "bunk", "kayak",
       "mower", "home gym", "squat rack", "pool table", "hot tub", "shed", "armchair", "chair"]
SEASONS = [
    (["christmas tree", "ornament", "christmas lights", "inflatable", "nativity", "christmas"],
     [10, 11, 12], [1, 2, 3, 4, 5, 6, 7, 8], "Christmas things sell from October to mid-December"),
    (["costume", "halloween"], [9, 10], [11, 12, 1, 2, 3], "Halloween things sell in September and October"),
    (["snow", "ski", "snowboard", "heater", "sled", "snowblower", "fireplace", "winter coat", "parka"],
     [9, 10, 11, 12], [3, 4, 5, 6, 7], "winter gear sells in fall and early winter"),
    (["air conditioner", "ac unit", "window unit", "fan", "dehumidifier", "pool", "cooler"],
     [5, 6, 7], [10, 11, 12, 1, 2], "cooling and summer things sell from May to July"),
    (["treadmill", "dumbbell", "weights", "kettlebell", "elliptical", "rowing", "rower", "peloton",
      "exercise", "home gym", "squat rack", "yoga", "spin bike"],
     [1, 2], [11, 12], "fitness gear sells best in January and February"),
    (["bike", "bicycle", "grill", "bbq", "patio", "lawn", "mower", "kayak", "paddle", "canoe", "tent",
      "camping", "trampoline", "garden", "outdoor", "scooter", "golf"],
     [3, 4, 5, 6], [11, 12, 1], "outdoor things sell best in spring and early summer"),
    (["desk", "laptop", "dorm", "backpack", "calculator", "mini fridge", "textbook", "office chair"],
     [7, 8, 1], [], "school things sell best in July, August and January"),
    (["toy", "lego", "playstation", "ps5", "ps4", "xbox", "nintendo", "switch", "headphones", "airpods",
      "beats", "ipad", "tablet", "game", "drone", "camera", "kindle", "watch", "speaker", "doll"],
     [11, 12], [], "gift-type things sell best in November and December"),
    (["couch", "sofa", "dresser", "table", "bed", "mattress", "bookshelf", "nightstand", "sectional",
      "cabinet", "wardrobe", "futon", "furniture", "chair", "dining", "loveseat"],
     [5, 6, 7, 8, 9], [], "furniture sells best in moving season (May to September) and around the 1st of the month"),
]


def local_zone(name=None):
    if name and ZoneInfo:
        return ZoneInfo(name)
    real = os.path.realpath("/etc/localtime")
    if "zoneinfo/" in real and ZoneInfo:
        try:
            return ZoneInfo(real.split("zoneinfo/", 1)[1])
        except Exception:
            pass
    return datetime.now().astimezone().tzinfo


def zone_name(tz):
    return getattr(tz, "key", None) or datetime.now(tz).strftime("%Z")


def holidays_for(year, us=True):
    def nth(month, weekday, n):
        d = date(year, month, 1)
        d += timedelta(days=(weekday - d.weekday()) % 7)
        return d + timedelta(weeks=n - 1)

    def last(month, weekday):
        d = date(year, month + 1, 1) - timedelta(days=1)
        return d - timedelta(days=(d.weekday() - weekday) % 7)

    days = {date(year, 1, 1): "New Year's Day", date(year, 12, 24): "Christmas Eve",
            date(year, 12, 25): "Christmas", date(year, 12, 31): "New Year's Eve"}
    if us:
        days.update({last(5, 0): "Memorial Day", date(year, 7, 4): "the Fourth of July",
                     nth(9, 0, 1): "Labor Day", nth(11, 3, 4): "Thanksgiving"})
    return days


def has(text, words):
    return any(re.search(r"\b" + re.escape(w) + r"s?\b", text) for w in words)


def parse_free(spec):
    """'weekdays 18-21, sat 9-13' -> {weekday: [(start_hour, end_hour)]}"""
    out = {}
    if not spec:
        return out
    for part in spec.split(","):
        m = re.match(r"\s*([a-z ]+?)\s+(\d{1,2})(?::\d\d)?\s*-\s*(\d{1,2})", part.strip().lower())
        if not m:
            continue
        who, a, b = m.group(1), int(m.group(2)), int(m.group(3))
        days = (range(0, 5) if "weekday" in who else range(5, 7) if "weekend" in who else
                range(7) if who in ("every day", "daily", "any day") else
                [i for i, d in enumerate(DAYS) if d.lower() in who])
        for d in days:
            out.setdefault(d, []).append((a, b))
    return out


def own_pattern(path):
    path = os.path.expanduser(path or "~/.claude/marketplace/buyer-times.csv")
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) < 15:
        return {"count": len(rows)}
    blocks = Counter()
    for r in rows:
        try:
            hour = int(r["hour"])
            day = DAYS.index(r["weekday"][:3].title())
        except (KeyError, ValueError):
            continue
        blocks[(day, hour // 3 * 3)] += 1
    return {"count": len(rows), "top": blocks.most_common(3)}


def candidates(start, tz, big, holidays, free, mine):
    """Score posting times over the next 8 days."""
    out = []
    now = datetime.now(tz) if start == datetime.now(tz).date() else None
    for offset in range(8):
        day = start + timedelta(days=offset)
        if day in holidays:
            continue
        wd = day.weekday()
        if mine and mine.get("top"):
            slots = [(time(h, 0), 10 * n, f"your buyers write most on {DAYS[d]} {h % 12 or 12}"
                      f"{'am' if h < 12 else 'pm'} to {(h + 3) % 12 or 12}{'am' if h + 3 < 12 or h + 3 == 24 else 'pm'}")
                     for (d, h), n in mine["top"] if d == wd]
        else:
            slots = []
            if wd < 5:
                score = 3 + (2 if wd in (3, 4) else 0) + (2 if big and wd in (3, 4) else 0) - (1 if big and wd in (0, 1) else 0)
                why = ("buyers browse after work, and it's fresh for the weekend" if wd in (3, 4)
                       else "buyers browse after work")
                if big and wd in (3, 4):
                    why = "buyers browse after work, and big things get picked up on the weekend"
                slots.append((time(18, 30), score, why))
            else:
                score = 3 if wd == 5 else 2
                slots.append((time(9, 0), score, "a weekend morning, when people have time to come get it"))
        for t, score, why in slots:
            when = datetime.combine(day, t, tzinfo=tz)
            if now and when < now + timedelta(minutes=20):
                continue
            if free:
                windows = free.get(wd, [])
                if not any(a <= t.hour < b and t.hour + 1 <= b for a, b in windows):
                    continue
            out.append((score, when, why))
    out.sort(key=lambda x: (-x[0], x[1]))
    return out


def shift_off_holiday(d, holidays):
    while d in holidays:
        d += timedelta(days=1)
    return d


def step(price):
    for limit, size in ((20, 1), (100, 5), (500, 10), (2000, 25)):
        if price < limit:
            return size
    return 50


def round_down(price):
    s = step(price)
    return math.floor(price / s + 1e-9) * s


def fmt(dt):
    return dt.strftime("%a %b ") + str(dt.day) + dt.strftime(", ") + (dt.strftime("%I:%M %p").lstrip("0").lower())


def ics_event(start, title, note, tz, minutes=30):
    utc = start.astimezone(ZoneInfo("UTC")) if ZoneInfo and start.tzinfo else start
    end = utc + timedelta(minutes=minutes)
    stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    esc = lambda s: s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
    return "\r\n".join([
        "BEGIN:VEVENT", f"UID:{uuid.uuid4()}@marketplace-skill", f"DTSTAMP:{stamp}",
        f"DTSTART:{utc.strftime('%Y%m%dT%H%M%SZ')}", f"DTEND:{end.strftime('%Y%m%dT%H%M%SZ')}",
        f"SUMMARY:{esc(title)}", f"DESCRIPTION:{esc(note)}",
        "BEGIN:VALARM", "TRIGGER:-PT10M", "ACTION:DISPLAY", f"DESCRIPTION:{esc(title)}", "END:VALARM",
        "END:VEVENT"])


def main():
    ap = argparse.ArgumentParser(description="Plan when to post a Marketplace listing.")
    ap.add_argument("--item", required=True, help="what you're selling")
    ap.add_argument("--kind", choices=["big", "small"], help="big = needs a truck, small = fits in a car")
    ap.add_argument("--price", type=float, help="the list price")
    ap.add_argument("--lowest", type=float, help="the lowest you'll take (private)")
    ap.add_argument("--tz", help="time zone, e.g. America/New_York (defaults to this computer's)")
    ap.add_argument("--from", dest="start", help="YYYY-MM-DD (defaults to today)")
    ap.add_argument("--free", help="when you can answer messages, e.g. 'weekdays 18-21, sat 9-13'")
    ap.add_argument("--times", help="your buyer-times.csv (defaults to ~/.claude/marketplace/buyer-times.csv)")
    ap.add_argument("--no-holidays", action="store_true", help="don't skip US holidays")
    ap.add_argument("--ics", help="write calendar reminders to this .ics file")
    args = ap.parse_args()

    tz = local_zone(args.tz)
    today = datetime.now(tz).date()
    start = datetime.strptime(args.start, "%Y-%m-%d").date() if args.start else today
    item = args.item.strip()
    text = item.lower()
    big = args.kind == "big" if args.kind else has(text, BIG)
    us = zone_name(tz).startswith(("America/", "US/", "Pacific/Honolulu"))
    holidays = {} if args.no_holidays else {**holidays_for(start.year, us), **holidays_for(start.year + 1, us)}
    mine = own_pattern(args.times)
    free = parse_free(args.free)

    picks = candidates(start, tz, big, holidays, free, mine)
    if not picks and free:
        picks = candidates(start, tz, big, holidays, {}, mine)
        free_note = "None of the best times fit the hours you gave, so these assume you can answer then."
    else:
        free_note = ""
    if not picks:
        sys.exit("No posting time found in the next 8 days. Try --no-holidays or a later --from date.")
    best = picks[0]
    backup = next((p for p in picks[1:] if p[1].date() != best[1].date()), None)

    lines = [f"WHEN TO POST   {item} · {'big (needs a truck)' if big else 'small (fits in a car)'} · {zone_name(tz)}",
             f"POST IT        {fmt(best[1])}   ({best[2]})"]
    if backup:
        lines.append(f"BACKUP         {fmt(backup[1])}   ({backup[2]})")
    until = best[1] + timedelta(hours=2)
    lines.append(f"FIRST HOURS    Stay near your phone until about {until.strftime('%I:%M %p').lstrip('0').lower()}. "
                 "New listings get their first messages soon after posting, and buyers often go with whoever answers first.")
    if free_note:
        lines.append(f"NOTE           {free_note}")

    season = next(((peak, slow, line) for words, peak, slow, line in SEASONS if has(text, words)), None)
    if season:
        peak, slow, line = season
        month = start.month
        if "Christmas" in line and month == 12 and start.day > 18:
            lines.append("SEASON         Last call: Christmas things stop selling after about the 20th. Post now and price it to go.")
        elif month in peak:
            lines.append(f"SEASON         In season now: {line}.")
        elif month in slow:
            lines.append(f"SEASON         Slow season: {line}. If you can wait, post then. If not, price it to move.")
        else:
            lines.append(f"SEASON         Fine to post now. For next time: {line}.")

    window_days = [start + timedelta(days=i) for i in range(16)]
    skipped = sorted({h for h in window_days if h in holidays})
    if skipped:
        names = ", ".join(f"{holidays[d]} ({d.strftime('%b')} {d.day})" for d in skipped)
        lines.append(f"HOLIDAYS       Skipped: {names}. Fewer people come out for pickups.")

    post = best[1]
    ladder = []
    d3 = shift_off_holiday(post.date() + timedelta(days=3), holidays)
    d7 = shift_off_holiday(post.date() + timedelta(days=7), holidays)
    d14 = shift_off_holiday(post.date() + timedelta(days=14), holidays)
    at = lambda d: datetime.combine(d, post.timetz()) if post.tzinfo else datetime.combine(d, post.time())
    drop1 = drop2 = None
    if args.price:
        floor = args.lowest or 0
        drop1 = max(floor, round_down(args.price * 0.9))
        drop2 = max(floor, round_down(drop1 * 0.9))
    step1 = (f"No messages yet? Drop it to ${drop1:,.0f}" if drop1 and drop1 < (args.price or 0)
             else "No messages yet? Drop the price about 10%") + ", or swap in a better first photo."
    step2 = ("Renew it if Facebook offers \"Renew listing\" on it, so it shows as new again"
             + (f", and drop to ${drop2:,.0f}." if drop2 and drop1 and drop2 < drop1 else "."))
    final = drop2 or drop1
    step3 = (f"Still nothing at ${final:,.0f}? It's not the price: new photos, a clearer title, or another site."
             if final else "Still nothing? It's not the price: new photos, a clearer title, or try another site.")
    ladder = [(at(d3), step1), (at(d7), step2), (at(d14), step3)]
    lines.append(f"IF IT SITS     {fmt(ladder[0][0]).ljust(19)}   {ladder[0][1]}")
    for when, what in ladder[1:]:
        lines.append(f"               {fmt(when).ljust(19)}   {what}")

    if mine and mine.get("top"):
        (d, h), n = mine["top"][0]
        lines.append(f"YOUR BUYERS    Planned from your own {mine['count']} logged messages: most come on {DAYS[d]} "
                     f"{h % 12 or 12}{'am' if h < 12 else 'pm'}-{(h + 3) % 12 or 12}{'am' if h + 3 < 12 or h + 3 == 24 else 'pm'} ({n}).")
    else:
        have = mine["count"] if mine else 0
        lines.append(f"YOUR BUYERS    {have} message time{'s' * (have != 1)} logged so far. After about 15, "
                     "this plans from when your own buyers actually write.")

    if args.ics:
        path = os.path.expanduser(args.ics)
        events = [ics_event(post, f"Post on Marketplace: {item}" + (f" (${args.price:,.0f})" if args.price else ""),
                            "Post it now, then stay near your phone for the first couple of hours.", tz)]
        events += [ics_event(w, f"{item}: {what.split('?')[0].split(',')[0]}", what, tz) for w, what in ladder]
        body = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//marketplace-skill//when.py//EN",
                            "CALSCALE:GREGORIAN"] + events + ["END:VCALENDAR"]) + "\r\n"
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(body)
        lines.append(f"REMINDERS      {path}: {len(events)} reminders. Double-click it to add them to your calendar.")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
