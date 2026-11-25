# Pips Leaderboard

A leaderboard for three friends who trade daily NYT Pips (Hard) times in a group text.

Live page: https://jake-flatsix.github.io/Pips_Leaderboard/

## How it works

- `extract.py` reads the local Apple Messages database (read-only) and writes `data/results.json`.
  Only first names, puzzle numbers, solve times and post times are written. No message text,
  phone numbers or chat identifiers leave the machine.
- `index.html` is a single static page that loads `data/results.json` and computes every stat in
  the browser, so the range buttons (all time, last 30 days, by month) recalculate everything.

## Scoring rules

- Hard puzzles only, starting at puzzle #253 (when all three joined the thread).
- The fastest time each day wins. Ties share the win. Not posting counts as a loss.
- Consistency uses the middle-50% spread of times, so one forgotten timer doesn't sink anyone.

## Refreshing the data

Needs macOS with Full Disk Access for the terminal, and a `config.local.json`
(see `config.example.json`) naming the chat and mapping message handles to players.

```sh
python3 extract.py
git commit -am "Update results" && git push
```

## Local preview

```sh
python3 -m http.server 8765
# open http://localhost:8765
```
