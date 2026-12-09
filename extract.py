#!/usr/bin/env python3
"""Extract NYT Pips results from the local Apple Messages database.

Reads ~/Library/Messages/chat.db read-only and writes data/results.json containing
only derived data: player first name, puzzle number, date, solve time and post time.
No message text, phone numbers or chat identifiers are written.

Usage: python3 extract.py [--through-yesterday]

--through-yesterday leaves out today's puzzle, so a day is only published once it is over.
"""
import collections
import datetime
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CHAT_DB = os.path.expanduser("~/Library/Messages/chat.db")
CONFIG = os.path.join(ROOT, "config.local.json")
OUT = os.path.join(ROOT, "data", "results.json")

PUZZLE_ONE = datetime.date(2025, 8, 18)  # Pips #1
APPLE_EPOCH = 978307200  # 2001-01-01 in unix seconds
RESULT_RX = re.compile(r"^\s*Pips #(\d+) Hard \S+\s*\n\s*(\d+:\d\d(?::\d\d)?)")


def decode_attributed_body(blob):
    """Pull the plain string out of an NSAttributedString typedstream blob."""
    if not blob:
        return None
    i = blob.find(b"NSString")
    if i < 0:
        return None
    i = blob.find(b"+", i)
    if i < 0:
        return None
    i += 1
    length = blob[i]
    i += 1
    if length == 0x81:
        length = int.from_bytes(blob[i:i + 2], "little")
        i += 2
    elif length == 0x82:
        length = int.from_bytes(blob[i:i + 4], "little")
        i += 4
    return blob[i:i + length].decode("utf-8", errors="replace")


def to_seconds(clock):
    parts = [int(p) for p in clock.split(":")]
    seconds = 0
    for p in parts:
        seconds = seconds * 60 + p
    return seconds


def main():
    if not os.path.exists(CONFIG):
        sys.exit("Missing config.local.json (see config.example.json)")
    with open(CONFIG) as f:
        cfg = json.load(f)
    players = cfg["players"]
    first_puzzle = cfg.get("first_puzzle", 1)
    today_puzzle = (datetime.date.today() - PUZZLE_ONE).days + 1
    last_puzzle = today_puzzle - 1 if "--through-yesterday" in sys.argv else today_puzzle

    try:
        db = sqlite3.connect(f"file:{CHAT_DB}?mode=ro", uri=True)
        db.execute("SELECT 1 FROM message LIMIT 1")
    except sqlite3.DatabaseError as e:
        sys.exit(f"Cannot read {CHAT_DB} ({e}). Grant Full Disk Access to the program "
                 "running this script (System Settings > Privacy & Security).")
    rows = db.execute(
        """SELECT m.is_from_me, m.handle_id, m.date, m.text, m.attributedBody
           FROM message m JOIN chat_message_join cm ON cm.message_id = m.ROWID
           WHERE cm.chat_id = ? AND m.associated_message_type = 0
           ORDER BY m.date""",
        (cfg["chat_id"],),
    ).fetchall()

    results, seen = [], set()
    stats = collections.Counter()
    for from_me, handle, date, text, body in rows:
        if text is None:
            text = decode_attributed_body(body)
            if text is None:
                continue
            from_body = True
        else:
            from_body = False
        m = RESULT_RX.match(text)
        if not m:
            if "Pips #" in text:
                stats["unparsed (non-Hard or odd format)"] += 1
            continue
        key = "me" if from_me else str(handle)
        if key not in players:
            stats["unknown sender"] += 1
            continue
        puzzle = int(m.group(1))
        if puzzle < first_puzzle:
            stats["before first_puzzle"] += 1
            continue
        if puzzle > last_puzzle:
            stats["after cutoff (today or later)"] += 1
            continue
        name = players[key]
        if (name, puzzle) in seen:
            stats["duplicate"] += 1
            continue
        seen.add((name, puzzle))
        if from_body:
            stats["recovered from attributedBody"] += 1
        posted = datetime.datetime.fromtimestamp(date / 1e9 + APPLE_EPOCH)
        results.append({
            "puzzle": puzzle,
            "date": (PUZZLE_ONE + datetime.timedelta(days=puzzle - 1)).isoformat(),
            "player": name,
            "seconds": to_seconds(m.group(2)),
            "posted": posted.strftime("%Y-%m-%dT%H:%M"),
        })

    results.sort(key=lambda r: (r["puzzle"], r["posted"]))
    out = {
        "generated": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M"),
        "players": list(players.values()),
        "first_puzzle": first_puzzle,
        "last_puzzle": last_puzzle,
        "results": results,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, separators=(",", ":"))
        f.write("\n")

    per_player = collections.Counter(r["player"] for r in results)
    print(f"Wrote {len(results)} results to {os.path.relpath(OUT, ROOT)}")
    if results:
        print(f"  puzzles #{results[0]['puzzle']}-#{results[-1]['puzzle']}"
              f" ({results[0]['date']} to {results[-1]['date']})")
    for name in players.values():
        print(f"  {name}: {per_player[name]}")
    for label, n in sorted(stats.items()):
        print(f"  {label}: {n}")


if __name__ == "__main__":
    main()
