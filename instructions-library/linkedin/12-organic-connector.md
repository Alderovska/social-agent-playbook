---
module: 12-organic-connector
status: пройдено на реальному акаунті (грудень 2026)
time: ~10 хв
who: власник профілю
---

# 12. Конектор `linkedin-organic` для Claude

## Навіщо
Реєструє MCP-сервер `automations/linkedin-organic-mcp/` у Claude Code і/або
застосунку Claude, щоб Claude міг викликати `linkedin_*` інструменти.

## Передумови
Модуль 11 пройдено, файл токенів існує і має права 600.

## Кроки
1. У терміналі:
   ```
   cd automations/linkedin-organic-mcp
   bash install.sh ~/.config/linkedin/linkedin-tokens.env main
   ```
2. Перезапустіть сесію Claude Code або застосунок Claude desktop.

## Перевірка «працює»
```
LINKEDIN_TOKENS_FILE=~/.config/linkedin/linkedin-tokens.env python3 \
  ~/.local/share/linkedin-organic-mcp/selftest.py --account main --reads-only
```
Побачите `OK whoami: ...` і `OK check_connection: ...`, рядок `passed N,
failed 0` в кінці. Якщо бачите `FAIL`, перейдіть до модуля 61.

## Що це дає Claude
Шість інструментів з обмеженнями, описаними в `README.md` конектора та
модулі 02 (архітектура): whoami, перевірка з'єднання, читання одного поста,
завантаження картинки, створення поста, видалення поста.

## Безпека і обмеження
- Установник (`install.sh`) не копіює сам файл токенів нікуди — лише
  прописує шлях до нього у налаштуваннях Claude. Файл залишається там, де ви
  його створили.
- `uninstall.sh` прибирає реєстрацію конектора і копію коду з
  `~/.local/share/linkedin-organic-mcp`, але не чіпає файл токенів.

## Типові помилки
| Помилка | Причина | Що робити |
|---|---|---|
| `claude: command not found` при install.sh | Claude Code CLI не встановлено | Скрипт це пропустить і зареєструє лише в застосунку Claude; це нормально, якщо ви не користуєтесь CLI |
| selftest: `FAIL whoami` з 401 | токен прострочений або невірний | повторіть модуль 11 |
| selftest: `FAIL whoami` з 403 | не додано потрібний продукт (модуль 10) | перевірте Products у LinkedIn Developer |

## Запиши в паспорт
Дату встановлення конектора, результат selftest (дата, passed/failed).
