# Autopost

Publishes posts from `calendar.csv` to Facebook (brand page, blog) and Instagram (@example_brand).
Full guide: module 52 (`instructions-library/facebook/52-autoposting.md`).

In short:
- `python3 autopost.py list`: the calendar with statuses
- `python3 autopost.py check`: checks the calendar and access to your pages
- `python3 autopost.py test <id>`: a safe test of one row, nothing becomes public
- `python3 autopost.py run --dry-run`: what would be published now
- `bash install.sh` / `bash uninstall.sh`: turn the timer on or off (every 5 minutes)
- `settings.env`: `MODE=dry-run` (safe) or `MODE=live` (publishes rows with status `approved`)

## First run
Copy `settings.env.example` to `settings.env` and `calendar.example.csv` to `calendar.csv`, then go through module 52. Both copies are in `.gitignore`.
