---
module: 32-comments-and-messages
status: читання і відповідь в Instagram перевірено (2026-12-04, повторно 2026-12-09); приховування і повідомлення не перевірено
time: ~10 хв
who: менеджер клієнта
---

# 32. Коментарі і повідомлення

## Навіщо
Claude читає коментарі під постами у Facebook та Instagram, готує відповіді і, після вашого «так», відповідає або приховує спам.

## Передумови
- Модулі 21–23. Дозволи: `pages_read_user_content`, `pages_manage_engagement` (Facebook), `instagram_manage_comments` (Instagram).

## Запити
| Що | Запит |
|---|---|
| Коментарі до постів FB | `GET <page-id>/posts?fields=comments.summary(true){id,from,message,created_time}` |
| Відповісти у FB | `POST <comment-id>/comments` `message=…` |
| Приховати у FB | `POST <comment-id>` `is_hidden=true` |
| Коментарі IG | `GET <ig-user-id>/media?fields=comments{id,username,text,timestamp}` |
| Відповісти в IG | `POST <comment-id>/replies` `message=…` |
| Приховати в IG | `POST <comment-id>` `hide=true` |

## Перевірка «працює»
«Покажи коментарі до 5 останніх постів у Facebook та Instagram» → кількість і текст коментарів.
Перевірено 12.2026: в Instagram коментарі читаються разом з username, відповідь публікується і видна в списку як `replies`. Запит до Facebook працює, але читання справжніх коментарів там ще не перевірено. Конектор з модуля 23 показує коментарі разом з відповідями, тож Claude бачить, на що вже відповіли.

## Обмеження
- Автор коментаря у Facebook (`from`) за документацією Meta в режимі Development може не повертатися для сторонніх людей. У тесті коментарів у Facebook не було, тож це ще не перевірено. Якщо автора не видно, потрібна функція Business Asset User Profile Access (і App Review).
- **Повідомлення (Messenger, Direct)** цим застосунком не читаються: потрібен дозвіл `pages_messaging`, якого немає в use case сторінки (перевірено: помилка #200). Для повідомлень додається окремий use case з Messenger і `instagram_manage_messages`, і для них потрібен App Review.

## Безпека
- Кожна відповідь чи приховування лише після «так». Автовідповіді без людини не налаштовуємо.
- Не відповідати на скарги та юридичні питання без менеджера.

## Запиши в паспорт
Хто погоджує відповіді, чи підключені повідомлення.
