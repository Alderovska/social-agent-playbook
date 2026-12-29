---
module: 42-creatives
status: завантаження зображення за посиланням перевірено 12.2026
who: менеджер з реклами
---

# 42. Креативи

## Навіщо
Завантаження зображень і відео, варіації, прев'ю оголошень.

## Передумови
- Модуль 20: Meta Ads MCP підключено в Claude, у потрібного кабінету `is_ads_mcp_enabled: true` (запит «Покажи мої рекламні кабінети»).
- Правила модуля 03: усе нове створюється як чернетка в Ads Manager; публікація (вона одразу запускає показ), бюджет і видалення лише після вашого «так».

## Інструменти
`ads_create_upload_url` / `ads_creative_upload_media` → `ads_finalize_upload` (завантаження), `ads_get_ad_images`, `ads_get_ad_videos`, `ads_create_creative`, `ads_creative_create_image_variations`, `ads_get_ad_preview`.

## Перевірка «працює»
«Завантаж цю картинку в кабінет як TEST-Claude-<дата>» → `ads_creative_upload_media` з `upload_source=URL`, `media_type=IMAGE` → повертає `hash`, розміри, статус ACTIVE. Потім «Покажи зображення в кабінеті» (`ads_get_ad_images`).
Зображення за посиланням завантажується за секунди. У бібліотеці його ніхто не бачить, поки його не використали в оголошенні; витрат немає.

## Видалення
«Видали картинку TEST-Claude-<дата> з бібліотеки» → `ads_delete_local_ad_image` з `image_hash` → `success: true`; `ads_get_ad_images` з назвою більше її не показує. Перевірено 2026-12-05.

## Нюанси
- Посилання має віддавати сам файл. Посилання Google Drive, Dropbox, Canva з входом не підходять.
- Файл з комп'ютера: `ads_create_upload_url` → завантаження → `ads_finalize_upload` (або `LOCAL_FILE`, якщо клієнт Claude підтримує вікно вибору файлу).
- Відео після завантаження обробляється; використовувати лише коли статус `ready`.
