---
name: platega-refunds
description: Implement full and partial Platega transaction refunds, including eligibility checks, refundable amounts, idempotency, callback outcomes, and error handling. Use when a user asks to cancel a payment, return all or part of an order, handle a rejected refund, or reconcile refunded balances.
---

# Platega: возвраты

## Выберите операцию

| Цель | Метод |
| --- | --- |
| Узнать, можно ли вернуть платёж и какова стоимость | `GET /transaction/{id}/cancel-supported` |
| Вернуть всю сумму | `POST /transaction/{id}/cancel` без суммы и тела |
| Вернуть часть суммы | `POST /transaction/{id}/cancel-partial` с `amount` и `Idempotency-Key` |

## Выполнение

1. Получите текущие данные транзакции и выполните проверку возможности возврата. Без `amount` проверяется полный возврат, с `amount` — указанный частичный. Проверка не двигает деньги.
2. Для полного возврата вызовите отдельный метод без поля `amount`. Для частичного передайте положительную сумму в валюте исходного платежа с не более чем двумя знаками после запятой и не больше `refundableAmount`.
3. Сохраняйте один `Idempotency-Key` на одну намеренную частичную операцию. При сетевом повторе используйте его же и то же тело; другой размер возврата — новая операция и новый ключ.
4. Не приравнивайте успешный приём запроса к окончательному результату у провайдера. Учитывайте callback по завершённой операции, `refundId` и `refundStatus`. Отклонённый полный возврат может не сопровождаться callback — сверяйте состояние через API.
5. Обновляйте учёт по `refundedAmount`/`refundableAmount`; поле `amount` в callback всегда показывает исходную сумму платежа.

## Особые случаи

- Для частичного возврата у документации встречается пример пути с конкретным UUID. В коде подставляйте реальный ID транзакции, а не UUID из примера.
- При конфликте повторного ключа не создавайте новый возврат автоматически: выясните, была ли операция уже выполнена.
- Отмена подписки и возврат платежа — разные действия.

## Источники

В [указателе документации](references/sources.md) откройте три страницы раздела «Возвраты», «Колбэки — общая информация» и `CallbackRefundPart`/`CallbackRefundStatus`.
