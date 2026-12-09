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

Needs macOS and a `config.local.json` (see `config.example.json`) naming the chat and mapping
message handles to players.

- `./refresh.sh` extracts results through yesterday, commits and pushes. It does nothing if a
  refresh was already pushed today (`--force` overrides). Every run rebuilds the full history,
  so days missed while the laptop was off are filled in by the next run.
- `./install_job.sh` installs a launchd agent that runs `refresh.sh` at login and at 06:30,
  12:30 and 18:30. Log: `~/Library/Logs/pips-leaderboard.log`.
- The scheduled job needs Full Disk Access to read the Messages database: add `/bin/bash` under
  System Settings → Privacy & Security → Full Disk Access.

## Local preview

```sh
python3 -m http.server 8765
# open http://localhost:8765
```
