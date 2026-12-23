"""List Anki cards by the date you first studied them.

Uses the AnkiConnect add-on, so Anki must be open. "First studied" is the
first real answer in a card's review history; manual entries (Set Due Date,
Forget, Reposition) are ignored, matching Anki's `introduced:` search.
Grade Now counts as a real answer.

Results are grouped by Anki day (shifted by --rollover, default 4am) and can
also be saved as a CSV file.

Deck filters match part of the deck name, subdecks included. The decks in
DEFAULT_EXCLUDED_DECKS are always left out unless --no-default-excludes is
given; edit that list to change them.

Examples:
    python scripts/first_studied.py                      # last 7 days
    python scripts/first_studied.py --days 30 --deck HSK
    python scripts/first_studied.py --exclude "Example Sentences"
    python scripts/first_studied.py --no-default-excludes
    python scripts/first_studied.py --days 365 --csv first_studied.csv
    python scripts/first_studied.py --fields Simplified,Pinyin,Meaning
"""

import argparse
import csv
import html
import json
import re
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta

ANKICONNECT_URL = "http://127.0.0.1:8765"
CHUNK = 500
MANUAL_TYPE = 4  # revlog type for Set Due Date / Forget / Reposition
DEFAULT_EXCLUDED_DECKS = ["English-Deutsch (Sorted by Frequency)", "Refold Mandarin 1k Simplified"]


def invoke(action, **params):
    body = json.dumps({"action": action, "version": 6, "params": params}).encode()
    req = urllib.request.Request(ANKICONNECT_URL, body, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            reply = json.load(resp)
    except OSError as e:
        sys.exit(f"Could not reach AnkiConnect at {ANKICONNECT_URL}. Is Anki open? ({e})")
    if reply.get("error"):
        sys.exit(f"AnkiConnect error in {action}: {reply['error']}")
    return reply["result"]


def chunks(items, size=CHUNK):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def clean(text):
    text = re.sub(r"\[sound:[^\]]*\]", "", text)
    text = re.sub(r"<br\s*/?>|</div>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--days", type=int, default=7, help="look back this many days (default 7)")
    p.add_argument("--deck", help="limit to decks whose name contains this text (e.g. HSK)")
    p.add_argument("--exclude", action="append", default=[], metavar="DECK",
                   help="exclude decks whose name contains this text, with their subdecks (repeatable); "
                        f"always excluded unless --no-default-excludes: {', '.join(DEFAULT_EXCLUDED_DECKS)}")
    p.add_argument("--no-default-excludes", action="store_true",
                   help="don't exclude the default decks")
    p.add_argument("--fields", help="comma-separated note fields to show (default: first field)")
    p.add_argument("--rollover", type=int, default=4,
                   help="hour your Anki day starts, as in Preferences (default 4)")
    p.add_argument("--csv", help="also write the results to this CSV file")
    args = p.parse_args()

    query = f"introduced:{args.days}"
    if args.deck:
        query = f'"deck:*{args.deck}*" {query}'
    excluded = args.exclude + ([] if args.no_default_excludes else DEFAULT_EXCLUDED_DECKS)
    for deck in excluded:
        name = deck.replace("\\", "\\\\").replace('"', '\\"').replace("*", "\\*").replace("_", "\\_")
        query += f' -"deck:*{name}*"'
    card_ids = invoke("findCards", query=query)
    if not card_ids:
        print(f"No cards first studied in the last {args.days} day(s).")
        return

    first_review = {}
    for part in chunks(card_ids):
        for cid, reviews in invoke("getReviewsOfCards", cards=part).items():
            real = [r["id"] for r in reviews if r["type"] != MANUAL_TYPE and r["ease"] != 0]
            if real:
                first_review[int(cid)] = min(real)

    info = {}
    for part in chunks(card_ids):
        for c in invoke("cardsInfo", cards=part):
            info[c["cardId"]] = c

    wanted = [f.strip() for f in args.fields.split(",")] if args.fields else None
    rows = []
    for cid, ms in first_review.items():
        c = info.get(cid)
        if not c:
            continue
        when = datetime.fromtimestamp(ms / 1000)
        anki_day = (when - timedelta(hours=args.rollover)).date()
        fields = sorted(c["fields"].items(), key=lambda kv: kv[1]["order"])
        names = wanted or [fields[0][0]]
        values = [clean(c["fields"][n]["value"]) if n in c["fields"] else "" for n in names]
        rows.append({
            "day": anki_day.isoformat(),
            "time": when.strftime("%Y-%m-%d %H:%M"),
            "deck": c["deckName"],
            "values": values,
            "names": names,
            "card_id": cid,
        })
    rows.sort(key=lambda r: r["time"])

    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    for day, items in by_day.items():
        print(f"\n{day}  ({len(items)} card{'s' if len(items) != 1 else ''})")
        for r in items:
            deck = r["deck"].split("::")[-1]
            print(f"  {r['time'][11:]}  {' | '.join(r['values'])}   [{deck}]")
    print(f"\nTotal: {len(rows)} card(s) first studied in the last {args.days} day(s).")

    if args.csv:
        names = wanted or ["front"]
        with open(args.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["day", "first_review", "deck", *names, "card_id"])
            for r in rows:
                w.writerow([r["day"], r["time"], r["deck"], *r["values"], r["card_id"]])
        print(f"Wrote {args.csv}")


if __name__ == "__main__":
    main()
