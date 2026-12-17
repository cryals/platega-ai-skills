---
name: platega-payments
description: Implement one-time Platega payments, including method selection, transaction creation, buyer metadata, redirect handling, status checks, and payment completion. Use when a user asks to accept an order payment, create a checkout URL, select a Platega payment method, or diagnose a pending or failed transaction.
---

# Platega: разовые платежи

## Выберите поток

| Сценарий | Метод |
| --- | --- |
| Покупатель выбирает метод на форме | `POST /v2/transaction/process` |
| Метод задан магазином | `POST /transaction/process` с `paymentMethod` |
| Проверить исход | `GET /transaction/{id}` |

Это создание **отдельной транзакции**. Для одноразовой или многоразовой ссылки, где покупатель сам вводит сумму, используйте `platega-payment-links`.

## Реализация

1. Создавайте транзакцию на сервере с `X-MerchantId` и `X-Secret`. Передавайте сумму и валюту в `paymentDetails`, описание, URL возврата и обязательный `metadata` согласно выбранной версии метода. Не отправляйте `id` — его создаёт Platega.
2. Передавайте стабильный `metadata.user_email` для одного покупателя во всех его платежах. Если магазин работает через Telegram, документация задаёт формат `{numeric_telegram_id}@telegram.org`; username и идентификатор заказа не подходят. Уточните у мерчанта, требуется ли `metadata.userId` для его категории.
3. Сохраните `transactionId` и связь с внутренним заказом. Если используете `payload`/`orderId`, сохраняйте их назначение отдельно от идентификатора транзакции.
4. Передайте покупателю `redirect` из текущего ответа. Домен формы может меняться: не собирайте URL вручную и не закрепляйте домен.
5. Обновляйте заказ по подтверждённому статусу из callback; для сверки вызывайте `GET /transaction/{id}`. Переход на `return` или `failedUrl` сам по себе не подтверждает результат.
6. Различайте `PENDING`, успешное завершение, отмену и последующие возвраты/споры. Не выдавайте товар повторно при дублирующемся уведомлении.

## Проверка

Покройте минимум успешный платёж, отказ, задержанный callback и повтор того же callback. Сверьте коды `paymentMethod`, обязательность полей и ответ с актуальными схемами документации.

## Источники

В [указателе документации](references/sources.md) откройте «Создание платежной ссылки с заданным методом», «Создание платежной ссылки без заданного метода», «Проверка статуса оплаты платежа», «Адрес платёжной формы», `CreateTransactionRequest`, `CreateTransactionResponse` и `PaymentMethodInt`.
