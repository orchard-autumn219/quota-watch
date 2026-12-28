# quota-watch

Free AI credits expire quietly. quota-watch is a tiny CLI that keeps a
JSON ledger of every credit grant you claim — amount, unit, expiry date —
and warns you before they lapse, so you spend them instead of losing them.

## Why

New-user grants, startup programs and trial credits all come with a
deadline nobody reminds you about. A plain text ledger plus an
`expiring` check you can run from cron beats a spreadsheet you forget.

## Usage

```bash
# record a grant
python3 quota_watch.py add "Runta" 50 --unit USD --expires 2027-03-28
python3 quota_watch.py add "Make Teams" 80000 --unit credits --expires 2027-03-28

# see everything, sorted by expiry
python3 quota_watch.py list

# anything expiring within 14 days? (exit code 1 if yes, cron-friendly)
python3 quota_watch.py expiring --days 14
```

The ledger lives in `~/.quota-watch.json` by default; override it with
`--file` or the `QUOTA_WATCH_FILE` environment variable.

## Tests

```bash
python3 -m pytest test_quota_watch.py
```

## License

MIT
