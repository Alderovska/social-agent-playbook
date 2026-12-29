---
module: 33-organic-insights
status: перевірено 2026-12-04, повторно 2026-12-09 (Graph API v27.0)
time: ~10 хв
who: менеджер клієнта
---

# 33. Статистика органіки

## Навіщо
Claude збирає регулярний звіт по сторінці та Instagram: охоплення, перегляди, взаємодії, найкращі пости.

## Передумови
- Модулі 21–23. Дозволи: `read_insights`, `pages_read_engagement`, `instagram_manage_insights`.

## Робочі метрики (перевірено)
**Сторінка:** `GET <page-id>/insights?metric=…&period=day&date_preset=last_28d`
- `page_media_view`, `page_total_media_view_unique` (замість вимкнених `page_impressions*`)
- `page_views_total`, `page_post_engagements`, `page_follows`, `page_daily_follows_unique`

**Пост Facebook:** `GET <post-id>/insights?metric=post_media_view,post_total_media_view_unique,post_clicks,post_reactions_by_type_total`

**Instagram-акаунт:** `GET <ig-user-id>/insights?metric=reach,views,accounts_engaged,total_interactions,profile_links_taps&period=day&metric_type=total_value&since=<unix>&until=<unix>` (до 30 днів за запит)
Профіль: `GET <ig-user-id>?fields=username,followers_count,media_count`

**Публікація Instagram:** `GET <media-id>/insights?metric=reach,views,likes,comments,saved,shares,total_interactions`

## Кроки
1. «Зроби звіт по сторінці та Instagram за 28 днів: охоплення, перегляди, взаємодії, топ-3 пости, порівняння з попереднім періодом».
2. Перевірте цифри з Meta Business Suite → Insights на одній-двох метриках.
3. Зробіть звіт регулярним (модуль 50).

## Перевірка «працює»
Перевірено 12.2026: reach, views, accounts_engaged, interactions за 28 днів повертаються; метрики окремих постів, Reels і сторінок теж.
- Для `period=days_28` сторінка повертає ряд по днях, де кожне значення вже сума за 28 днів, що закінчуються цим днем. У звіт беріть **останнє** значення, не суму ряду.
- Для постів Facebook `post_impressions*` теж вимкнені; працюють `post_media_view` (перегляди) і `post_total_media_view_unique` (унікальні глядачі).

## Типові помилки
| Симптом | Причина | Що робити |
|---|---|---|
| «must be a valid insights metric» | Метрику вимкнено | Список вище; актуальні метрики — в документації Graph API |
| `follows_and_unfollows` порожня | Потрібен `breakdown=follow_type` | Додати параметр або не використовувати |
| Нулі по сторінці | Сторінка неактивна | Перевірте в Business Suite |
