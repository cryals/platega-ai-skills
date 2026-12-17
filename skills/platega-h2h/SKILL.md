---
name: platega-h2h
description: Implement Platega H2H card payments and H2H QR flows, including transaction creation, public-key encryption, compact JWE, 3-D Secure branches, and final status checks. Use when a user wants card entry without the hosted form, asks about Platega 3DS or JWE, or needs an H2H QR code.
---

# Platega: H2H-платежи

## Приём карты

1. Создайте карточную транзакцию через `POST /transaction/process` с `paymentMethod: 11`; сохраните `transactionId`. В этом потоке `redirect` не открывается.
2. Получите публичный ключ через `GET /h2h/card/encryption-key`. Учитывайте `kid`, алгоритмы и `Cache-Control`; ключ обновляется.
3. На стороне плательщика сформируйте одноразовый compact JWE. Защищённый заголовок содержит `alg`, `enc`, `kid`, `typ` из ключа. Нагрузка содержит `v`, `merchantId`, `transactionId`, `iat`, `exp`, уникальный `jti` и данные карты. Соблюдайте `envelopeTtlSeconds`.
4. Передайте только зашифрованный конверт в `POST /h2h/{transactionId}/card` как `card.encryptedData`. Не направляйте PAN/CVV в собственные логи, аналитику, URL или серверную очередь.
5. Разберите ровно одну ветку ответа: `threeDsStep=method` — скрытая POST-форма, затем `/h2h/{transactionId}/card/3ds/complete`; `challenge` — видимая POST-форма и ожидание; `complete` — ожидание; `redirectUrl` — перенаправление. Для формы передавайте весь словарь `formParameters`, не фиксируйте названия полей. `continuationParameters` не отправляйте на URL банка.
6. Финальный результат получайте из callback или `GET /transaction/{transactionId}`. Прохождение 3DS само по себе не подтверждает оплату.

## QR для H2H

Если задача требует QR или платёжную ссылку для уже созданной H2H-транзакции, используйте `GET /h2h/{id}` и разбирайте фактический ответ по странице метода. Не смешивайте этот запрос с потоком передачи карточного JWE.

## Проверка внедрения

Проверьте границы обработки карточных данных и требования к среде, в которой они вводятся. Для ошибок конверта и 3DS опирайтесь на точные коды документации, а для итогового заказа — на статус транзакции.

## Источники

В [указателе документации](references/sources.md) откройте «Приём карт по H2H», «Получение QR-кода для H2H-транзакции» и «Проверка статуса оплаты платежа».
