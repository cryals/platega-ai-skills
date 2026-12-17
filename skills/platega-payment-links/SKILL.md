---
name: platega-payment-links
description: Build Platega one-time or reusable payment links where a buyer enters an allowed amount, including creation, idempotency, webhook matching, listing payments, and deactivation by revision. Use whenever a user mentions Platega payment links, invoices by URL, reusable checkout links, or accepting multiple payments through one link.
---

# Platega: платёжные ссылки

## Поток

1. Проверьте, включены ли ссылки для магазина; многоразовый режим подключается отдельно. Укажите общий URL уведомлений в кабинете: **Настройки → Callback URLs**.
2. Создайте ссылку через `POST /v2/payment-links` с `Idempotency-Key`. `paymentMode` и `currency` обязательны. `usageMode` выбирает одноразовый или многоразовый режим; `paymentMode` — фиксированный метод или выбор на форме. Сверяйте числовые значения в спецификации.
3. Для фиксированной суммы задайте одинаковые `minAmount` и `maxAmount` строками с допустимой точностью. Ограничения метода оплаты действуют дополнительно. `orderId` используйте только там, где он разрешён; для связи уведомлений с заказом сохраняйте `payload`.
4. Сохраните `id`, `revision` и передайте покупателю **поле `url`** из ответа. Не конструируйте адрес самостоятельно.
5. В callback платёж определяется полем `id`, а ссылка — `paymentLinkId`. У многоразовой ссылки один `paymentLinkId` для нескольких платежей: дедупликацию стройте по ID платежа.
6. Для сверки прочитайте `GET /v2/payment-links/{id}` и страницы `GET /v2/payment-links/{id}/transactions`. Израсходованная одноразовая ссылка ещё не означает успешную оплату.
7. Для отключения вызовите `POST /v2/payment-links/{id}/deactivate` с текущей `expectedRevision`. При `PaymentLink:LINK_STATE_CHANGED` перечитайте состояние и повторите с новой версией.

## Ошибки, которые нельзя игнорировать

- Повтор `Idempotency-Key` с другим телом — конфликт, а не повод сменить ключ для того же намерения.
- Одноразовая ссылка расходуется при **создании платежа**, даже если затем платёж не удался.
- `return`/`failedUrl` показывают маршрут покупателя, а не итог оплаты.
- Проверяйте `code` и `traceId` для `INVALID_AMOUNT`, `LINK_UNAVAILABLE`, `LINK_ALREADY_USED` и других ошибок.

## Источники

В [указателе документации](references/sources.md) откройте «Как подключить платёжные ссылки», «Вебхуки по платёжным ссылкам» и четыре API-страницы раздела «Платёжные ссылки».
