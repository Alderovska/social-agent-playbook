---
module: 21-meta-app-organic
status: перевірено 2026-12-04 (тестовий застосунок)
time: ~15 хв
who: адміністратор портфоліо (з повним доступом до сторінки та Instagram)
---

# 21. Застосунок Meta для органіки

## Навіщо
Офіційного MCP для органіки немає. Щоб Claude публікував пости, працював з коментарями і читав статистику сторінки та Instagram, потрібен власний застосунок Meta з доступом до Graph API.

## Передумови
- Модулі 10–11 пройдено, Instagram прив'язано до сторінки.
- Обліковий запис розробника на https://developers.facebook.com (якщо вже є хоч один застосунок, він точно є).
- Під рукою пароль від Facebook: Meta попросить ввести його ще раз при створенні застосунку.

## Кроки
1. https://developers.facebook.com/apps → зелена кнопка **Create App** (справа вгорі).
2. Може з'явитися вікно «There's a new way to create apps with Meta» → **Create app**.
3. **App details:** назва `<Компанія> Organic Tools` (до 30 символів). Email підставляється автоматично, перевірте, що він робочий → **Next**.
4. **Use cases:** потрібних варіантів **немає** у фільтрі Featured. Зліва виберіть фільтр **Content management** і відмітьте:
   - **Manage messaging & content on Instagram**;
   - **Manage everything on your Page**.
   Внизу має бути «2 use cases added». Threads, Ads, WhatsApp не відмічаємо → **Next**.
5. **Business:** виберіть портфоліо клієнта (не плутайте з іншими портфоліо в списку) → **Next**. Непідтверджене (unverified) портфоліо підходить.
6. **Requirements:** має бути «No requirements identified» → **Next**.
7. **Overview:** перевірте все → **Create app**. Натискаючи, ви погоджуєтесь з Meta Platform Terms.
8. Вікно «Please re-enter your password» → людина вводить **свій** пароль сама (Claude паролі не вводить).
9. Відкриється Dashboard застосунку, закрийте вітальне вікно. Режим лишається Development (у меню «Публікація: Unpublished»).
10. Меню зліва **Use cases** (може бути «Сценарії використання») → **Manage everything on your Page → Customize**. Закрийте підказку «Learn how to customize» (**Done**). Натисніть **Add** біля:
    - `pages_manage_posts`, `pages_manage_engagement`, `pages_read_engagement`, `pages_read_user_content`, `read_insights`.
    `pages_show_list`, `business_management`, `public_profile` уже додані автоматично.
    Для `pages_read_engagement` з'явиться вікно «will affect other use cases» → **Add**.
    Якщо вискочить «Something went wrong» → OK і натисніть Add ще раз (у тесті допомогло з другої спроби).
11. **Use cases → Manage messaging & content on Instagram → Customize → Permissions and features** (пункт зліва). Натисніть **Add** біля:
    - `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_insights`;
    - опційно: `instagram_manage_messages`.
    **Не** беріть дозволи з назвою `instagram_business_*`: вони для входу через Instagram, а нам потрібен вхід через Facebook (один токен на сторінку й Instagram).
    Вкладку «API setup with Facebook login» налаштовувати не треба: для токена через Graph API Explorer достатньо доданих дозволів. (Meta пише, що Instagram login для нових застосунків недоступний, замість нього «Unified login», це нормально.)
12. Ролі: людина, яка створила застосунок, автоматично Administrator. Іншим співробітникам: **App roles → Roles → Add People**.
13. Портфоліо: застосунок з'являється в Business Settings → Accounts → **Apps** автоматично, якщо на кроці 5 вибрали портфоліо.

## App Review: чи потрібен
- Для **власних** сторінок і Instagram клієнта, коли токен генерує людина з роллю в застосунку: **не потрібен**, режим Development достатній (перевірено: читання постів, статистики та Instagram працює).
- Потрібен, якщо застосунок має працювати з активами, якими клієнт не володіє, або для вебхуків (вони вимагають Live-режиму).
- Блок «Become a Tech Provider» на Dashboard стосується лише агенцій, які обслуговують чужі портфоліо через App Review. Для власних активів клієнта його пропускаємо (перевірено 2026-12-09: застосунок в Unpublished, Required actions 0, усе працює).
- Дозволу `pages_messaging` у цьому use case немає. Для повідомлень сторінки потрібен окремий use case з Messenger; додаємо лише коли справді потрібно.

## Перевірка «працює»
- Use cases показує обидва сценарії.
- У кожному use case дозволи з кроків 10–11 мають статус **Ready for testing**, а кнопка Add змінилася на **Actions**.
- App ID записано в паспорт.

## Типові помилки
| Симптом | Причина | Що робити |
|---|---|---|
| Немає потрібного use case | Відкрито фільтр Featured | Фільтр **Content management** або **All** |
| «Something went wrong» при Add | Збій інтерфейсу Meta | OK → Add ще раз; оновіть сторінку |
| Дозвіл недоступний для додавання | Потрібна верифікація бізнесу | Модуль 10, крок 5 |
| Застосунок не видно в портфоліо | Не вибрано портфоліо на кроці 5 | Business Settings → Apps → Add |
| Замість кнопки Create app крутиться коло | Чекає пароль у вікні | Введіть пароль у вікні «re-enter your password» |

## Запиши в паспорт
App ID, назва, портфоліо, режим (Development), список дозволів, дата.
