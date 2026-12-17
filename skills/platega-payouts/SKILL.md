---
name: platega-payouts
description: Implement Platega Payout API transfers to cards, crypto wallets, SBP recipients, or Steam accounts with direction-specific access, HMAC-SHA256 signing, idempotency, and saved-recipient lookup. Use for any Platega payout, withdrawal, recipient directory, PG-HMAC signature, or payout 401 error.
---

# Platega: вывод средств

## Сначала определите направление

Payout API подключается по запросу, направления подключаются отдельно. У каждого направления свой секрет. `X-MerchantId` и `X-Secret` обычного платёжного API здесь не используются.

| Направление | Создание | Справочник |
| --- | --- | --- |
| Рублёвая карта | `POST /api/v1/payouts/card-rub` | `GET /api/v1/cards` |
| Криптокошелёк | `POST /api/v1/payouts/crypto` | `GET /api/v1/wallets` |
| СБП | `POST /api/v1/payouts/sbp-rub` | `GET /api/v1/sbp-recipients`, `GET /api/v1/sbp-banks` |
| Steam | `POST /api/v1/payouts/steam-rub` | — |

## Подпись запроса

1. Сериализуйте JSON один раз в байты. Для `POST` создайте новый `Idempotency-Key` на новый вывод; при повторе того же намерения сохраняйте ключ и тело.
2. Вычислите `sha256_hex(body_bytes)` строчными hex-символами. Для `GET` хешируйте пустую строку и оставьте компонент ключа идемпотентности пустым; заголовок `Idempotency-Key` не передавайте.
3. Соберите строку из пяти компонентов через `\n`: `METHOD`, `PATH` без хоста и query string, Unix timestamp в секундах, ключ идемпотентности или пустую строку, хеш тела.
4. Вычислите `Base64(HMAC-SHA256(SECRET, string_to_sign))` и передайте `Authorization: PG-HMAC kid={MERCHANT_ID}, ts={timestamp}, sig={signature}`. Подписывайте именно те байты, которые отправляете; не сериализуйте JSON повторно внутри HTTP-клиента.
5. Учитывайте окно времени ±300 секунд, одноразовость подписи, возможные IP-ограничения и `401` при неверном ключе, подписи или недоступном направлении.

## Получатель и идемпотентность

- Карта: используйте `cardId` сохранённой карты либо `cardNumber`, сумму в `amountRub` и требуемые `payoutMethod: CARD`, `currencyRequested: RUB`.
- Криптовалюта: `walletId` либо пара `walletAddress` с `currency` и `network`; проверьте комиссию и единицы `amount` по странице метода.
- СБП: `sbpRecipientId` либо данные телефона и `bankId` из справочника; не подставляйте произвольный ID банка.
- Steam: используйте `steamAccount` и `amountRub`; допустимость номинала и значения по умолчанию сверяйте с его страницей.
- При повторе запроса с тем же ключом и тем же телом ожидайте результат ранее созданного вывода. Если пришёл `409` во время обработки, повторите с тем же ключом.

## Источники

В [указателе документации](references/sources.md) откройте «Подпись запросов Payout API», страницу создания выбранного направления и соответствующие страницы справочников.
