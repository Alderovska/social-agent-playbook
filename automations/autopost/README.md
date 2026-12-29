# Autopost

Автопостинг з `calendar.csv` у Facebook (сторінка бренду, блог) та Instagram (@example_brand).
Повна інструкція: модуль 52 бібліотеки (`instructions-library/facebook/52-autoposting.md`).

Коротко:
- `python3 autopost.py list` — календар зі статусами
- `python3 autopost.py check` — перевірка календаря і доступу до сторінок
- `python3 autopost.py test <id>` — безпечний тест рядка (нічого не стає публічним)
- `python3 autopost.py run --dry-run` — що було б опубліковано зараз
- `bash install.sh` / `bash uninstall.sh` — увімкнути / вимкнути таймер (кожні 5 хв)
- `settings.env`: `MODE=dry-run` (безпечно) або `MODE=live` (публікує рядки зі статусом `approved`)

## Перший запуск
Скопіюйте `settings.env.example` у `settings.env` і `calendar.example.csv` у `calendar.csv`, потім пройдіть модуль 52 (`instructions-library/facebook/52-autoposting.md`). Обидва файли в `.gitignore`.
