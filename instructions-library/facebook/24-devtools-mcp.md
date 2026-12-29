---
module: 24-devtools-mcp
status: чернетка
time: ~10 хв
who: той, хто налаштовує застосунок (модуль 21)
---

# 24. Meta Social Technologies MCP (опційно)

## Навіщо
Офіційний MCP для розробників: стан застосунку, дозволи, вебхуки, здоров'я API, пошук у документації Meta. Допомагає Claude самому діагностувати, чому не працює конектор органіки. Доступу до сторінок чи реклами не дає.

## Кроки
1. Claude → Customize → Connectors → «+» → Add custom connector.
2. Назва: `Meta Devtools`. URL: `https://mcp.facebook.com/devtools` → Add → Connect → вхід Facebook.
3. Якщо Claude попросить Client ID, вкажіть App ID з модуля 21.
4. Інструменти, що змінюють налаштування застосунку, переведіть у Needs approval.

## Перевірка «працює»
«Перевір стан мого застосунку <назва з паспорта>: режим, use cases, дозволи».

## Обмеження
На безкоштовному плані Claude можна лише один custom connector: тоді пропустіть цей модуль.

## Запиши в паспорт
Статус «Devtools MCP».
