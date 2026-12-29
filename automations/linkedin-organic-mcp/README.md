# linkedin-organic: MCP-конектор для особистого профілю LinkedIn

Аналог `automations/meta-organic-mcp/`, але для LinkedIn. Публікує пости на
**особистому профілі** людини (не на сторінці компанії) через офіційний Posts
API LinkedIn ("Share on LinkedIn").

**Статус: перевірено частково на одному акаунті (грудень 2026).** Працюють
whoami, перевірка з'єднання і публікація тексту. `linkedin_get_post`
повертає 403. Картинка, посилання-картка і видалення не перевірені. Через
403 повний `selftest.py` покаже FAIL на кроці «get after create»; після нього
перевірте на профілі, що тестовий пост справді зник.

## Головна відмінність від Facebook-конектора

Facebook/Instagram-конектор (`meta-organic`) за замовчуванням створює
**неопублікований** пост або невидимий контейнер, тому "тест" нічим не
ризикує. **У LinkedIn такого стану немає**: Posts API вміє лише або нічого
не створювати, або одразу публічно опублікувати. Тому:
- без `confirm=true` жоден інструмент запису не звертається до LinkedIn
  взагалі (чистий dry-run, не прихована чернетка);
- з `confirm=true` пост одразу видно всім (або колу контактів, якщо
  `visibility=CONNECTIONS`);
- видалити можна (`linkedin_delete_post`), але пост встиг побувати публічним.

## Що вміє (6 інструментів)
| Інструмент | Що робить | Пише? |
|---|---|---|
| `linkedin_whoami` | Person URN та ім'я з токена (OpenID userinfo) | ні |
| `linkedin_check_connection` | Чинність і термін дії токена, scope (потрібні client id+secret у файлі) | ні |
| `linkedin_get_post` | Один власний пост за URN. **На self-serve застосунку повертає 403** | ні |
| `linkedin_upload_image` | Завантажити картинку (файл або публічний URL) для посту | так (не публічно) |
| `linkedin_create_post` | Створити пост: текст, картинка або посилання-картка | так |
| `linkedin_delete_post` | Видалити власний пост за URN | так (незворотно) |

**Чого немає навмисно:** списку власних постів і статистики (лайки,
перегляди, коментарі). Для цього LinkedIn вимагає Community Management API —
партнерський доступ із ручним схваленням, не self-serve. Деталі:
`instructions-library/linkedin/62-limits-and-api-changes.md`.

## Передумови
- Застосунок у LinkedIn Developers з продуктами "Sign In with LinkedIn using
  OpenID Connect" і "Share on LinkedIn" (модуль 10).
- Токен, отриманий через `get_token.py` (модуль 11) — файл
  `~/.config/<ви>/linkedin-tokens.env` (права 600).
- Mac з Python 3.9+.

## Встановлення
```
cd automations/linkedin-organic-mcp
bash install.sh ~/.config/<ви>/linkedin-tokens.env main
```
Перезапустіть застосунок Claude або нову сесію Claude Code.

## Перевірка
```
LINKEDIN_TOKENS_FILE=~/.config/<ви>/linkedin-tokens.env python3 \
  ~/.local/share/linkedin-organic-mcp/selftest.py --account main --reads-only
```
Безпечно: лише читання і dry-run створення поста. Повний тест (без
`--reads-only`) реально публікує і одразу видаляє тестовий пост — прочитайте
застереження в `selftest.py` перед запуском.

Детальні кроки: `instructions-library/linkedin/00-map.md`.
