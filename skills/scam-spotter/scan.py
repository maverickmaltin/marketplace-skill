#!/usr/bin/env python3
"""The scam spotter's scanner: flags Marketplace buyers whose messages match known scams.

  python3 scan.py --text "I need to make sure you're real, I'll text you a 6 digit code"
  python3 scan.py chats.txt
  python3 scan.py chats.txt --json
  python3 scan.py chats.txt --log ~/.claude/marketplace/buyer-times.csv

chats.txt holds one block per buyer. A block starts with a line like
  ## Jenna K. | Beats Studio3 | 2026-12-16 19:42
(name, then the item and when they first wrote, both optional). Every line after it is
something the buyer wrote. Lines starting with "> " or "Me:" are yours and are skipped.

Rules live in scams.json next to this file. Plain Python 3.9+, nothing to install.
It never sends, opens or clicks anything: it only reads the text it's given.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
MINE = re.compile(r"^\s*(?:>|me:|you:|seller:|i said:)", re.I)
OFFER = re.compile(r"\b(?:take|do|accept|offer|offering|give you|pay you|go for|sell (?:it )?for|let it go for)\s+\$?\s?(\d[\d,]*)"
                   r"|\$\s?(\d[\d,]*)\s*(?:\?|for it|obo|cash\b)", re.I)
TIME_FORMATS = ["%Y-%m-%d %H:%M", "%Y-%m-%d %I:%M %p", "%Y-%m-%d %I:%M%p", "%b %d, %Y %I:%M %p",
                "%b %d, %Y %H:%M", "%b %d %I:%M %p", "%b %d %H:%M", "%Y-%m-%d"]
LABEL = {"scam": "🚩 SCAM", "careful": "⚠️  CAREFUL", "fine": "✅ FINE"}
ORDER = {"scam": 0, "careful": 1, "fine": 2}


def tidy(text):
    """Straighten curly quotes and dashes so the patterns see plain text."""
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'),
                 ("–", "-"), ("—", "-"), (" ", " ")):
        text = text.replace(a, b)
    return text


def load_rules(path=None):
    with open(path or os.path.join(HERE, "scams.json"), encoding="utf-8") as f:
        data = json.load(f)
    for rule in data["rules"]:
        rule["compiled"] = [re.compile(p, re.I) for p in rule["patterns"]]
    return data


def parse_when(raw):
    raw = (raw or "").strip()
    for fmt in TIME_FORMATS:
        try:
            when = datetime.strptime(raw, fmt)
        except ValueError:
            continue
        if "%Y" not in fmt:
            when = when.replace(year=datetime.now().year)
        return when
    return None


def parse_chats(text):
    """Split text into buyer conversations."""
    chats, current = [], None
    for raw in tidy(text).splitlines():
        line = raw.strip()
        if line.startswith("## "):
            parts = [p.strip() for p in line[3:].split("|")]
            current = {"buyer": parts[0] or "Buyer", "item": parts[1] if len(parts) > 1 else "",
                       "when": parts[2] if len(parts) > 2 else "", "lines": [], "mine": []}
            chats.append(current)
            continue
        if not line or (line.startswith("#") and not line.startswith("##")):
            continue
        if current is None:
            current = {"buyer": "Buyer", "item": "", "when": "", "lines": [], "mine": []}
            chats.append(current)
        if MINE.match(line):
            current["mine"].append(line)
            continue
        name = current["buyer"]
        if name and line.lower().startswith(name.lower() + ":"):
            line = line[len(name) + 1:].strip()
        current["lines"].append(line)
    return [c for c in chats if c["lines"]]


def quote_around(line, match, width=140):
    """The sentence the match sits in, trimmed at word breaks to fit one line."""
    start = max(line.rfind(ch, 0, match.start()) for ch in ".?!") + 1
    ends = [i for i in (line.find(ch, match.end()) for ch in ".?!") if i != -1]
    end = min(ends) + 1 if ends else len(line)
    if end - start <= width:
        return line[start:end].strip()
    lo = max(start, min(match.start(), (match.start() + match.end() - width) // 2))
    hi = min(end, lo + width)
    if lo > start:
        lo = line.find(" ", lo) + 1 or lo
    if hi < end:
        hi = line.rfind(" ", lo, hi) if line.rfind(" ", lo, hi) > match.end() else hi
    return ("…" if lo > start else "") + line[lo:hi].strip() + ("…" if hi < end else "")


def check(chat, rules):
    hits = []
    for rule in rules["rules"]:
        for line in chat["lines"]:
            found = next((m for m in (p.search(line) for p in rule["compiled"]) if m), None)
            if found:
                hits.append({"rule": rule["id"], "name": rule["name"], "weight": rule["weight"],
                             "quote": quote_around(line, found), "why": rule["why"], "do": rule["do"],
                             "source": rule["source"]})
                break
    hits.sort(key=lambda h: -h["weight"])
    score = sum(h["weight"] for h in hits)
    t = rules["thresholds"]
    verdict = "scam" if score >= t["scam"] else "careful" if score >= t["careful"] else "fine"
    offer = None
    for line in chat["lines"]:
        m = OFFER.search(line)
        if m:
            offer = "$" + (m.group(1) or m.group(2)).replace(",", "")
    return {"buyer": chat["buyer"], "item": chat["item"], "when": chat["when"], "verdict": verdict,
            "score": score, "messages": len(chat["lines"]), "offer": offer, "hits": hits}


def do_line(do, verdict):
    """Every SCAM ends the same way: stop replying, then block and report (the user does that)."""
    if verdict != "scam" or "block" in do.lower():
        return do
    if "Stop replying." in do:
        return do.replace("Stop replying.", "Stop replying, then block and report them.")
    if "Report the message." in do:
        return do.replace("Report the message.", "Block and report them.")
    return do + " Stop replying, then block and report them."


def panel(results):
    n_msgs = sum(r["messages"] for r in results)
    counts = {k: sum(1 for r in results if r["verdict"] == k) for k in ORDER}
    out = [f"SCAM SPOTTER   {len(results)} buyer{'s' * (len(results) != 1)}, "
           f"{n_msgs} message{'s' * (n_msgs != 1)} read", "",
           f"🚩 SCAM {counts['scam']}    ⚠️  CAREFUL {counts['careful']}    ✅ FINE {counts['fine']}", ""]
    for r in sorted(results, key=lambda r: (ORDER[r["verdict"]], -r["score"])):
        who = r["buyer"] + (f" · {r['item']}" if r["item"] else "")
        if r["verdict"] == "fine":
            extra = f"   (offer: {r['offer']})" if r["offer"] else ""
            out.append(f"{LABEL['fine']}  {who}{extra}")
            continue
        out.append(f"{LABEL[r['verdict']]}  {who}   score {r['score']}")
        top = r["hits"][0]
        out.append(f'   "{top["quote"]}"')
        out.append(f"   {top['name']}. {top['why']}")
        others = [h["name"] for h in r["hits"][1:]]
        if others:
            out.append("   Also: " + "; ".join(others) + ".")
        out.append(f"   Do: {do_line(top['do'], r['verdict'])}")
        out.append("")
    out.append("Nothing was sent, clicked or reported. A FINE buyer isn't a guarantee: meet in public, "
               "take cash or Facebook's checkout, and only count money you can see in your own app.")
    return "\n".join(line.rstrip() for line in out)


def log_times(results, path):
    """Append when each buyer first wrote, for /mp-timing. No names are stored."""
    path = os.path.expanduser(path)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    seen = set()
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            seen = {row.get("key", "") for row in csv.DictReader(f)}
    new = []
    for r in results:
        when = parse_when(r["when"])
        if not when:
            continue
        key = hashlib.sha1(f"{r['buyer']}|{r['item']}|{when:%Y-%m-%d %H:%M}".encode()).hexdigest()[:12]
        if key in seen:
            continue
        seen.add(key)
        new.append({"when": when.strftime("%Y-%m-%d %H:%M"), "weekday": when.strftime("%a"),
                    "hour": when.hour, "item": r["item"], "key": key})
    write_header = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["when", "weekday", "hour", "item", "key"])
        if write_header:
            w.writeheader()
        w.writerows(new)
    return len(new), len(results) - len(new)


def main():
    ap = argparse.ArgumentParser(description="Flag Marketplace buyers whose messages match known scams.")
    ap.add_argument("file", nargs="?", help="a chats file (see the top of this script), or - for stdin")
    ap.add_argument("--text", help="one buyer's message(s), in quotes")
    ap.add_argument("--json", action="store_true", help="print JSON instead of the panel")
    ap.add_argument("--log", help="append when each buyer first wrote to this CSV (for /mp-timing)")
    ap.add_argument("--rules", help="a different scams.json")
    args = ap.parse_args()

    if args.text:
        text = args.text
    elif args.file == "-" or (not args.file and not sys.stdin.isatty()):
        text = sys.stdin.read()
    elif args.file:
        with open(os.path.expanduser(args.file), encoding="utf-8") as f:
            text = f.read()
    else:
        ap.error("give a chats file, - for stdin, or --text")

    rules = load_rules(args.rules)
    chats = parse_chats(text)
    if not chats:
        sys.exit("No buyer messages found. Paste them in, or start each buyer with a '## Name | Item' line.")
    results = [check(c, rules) for c in chats]
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print(panel(results))
    if args.log:
        added, other = log_times(results, args.log)
        note = f" ({other} already logged or undated)" if other else ""
        print(f"\nLogged {added} new message time{'s' * (added != 1)}{note} to {args.log}", file=sys.stderr)


if __name__ == "__main__":
    main()
