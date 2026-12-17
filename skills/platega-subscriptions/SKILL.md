---
name: platega-subscriptions
description: "Implement Platega recurring SBP subscriptions: creation, consent, trial periods, status events, listing, updates, and cancellation. Use for any Platega recurring charge, subscription trial, price or schedule change, H2H subscription activation, or subscription lifecycle question."
---

# Platega: рекуррентные СБП-подписки

## Жизненный цикл

1. Создайте подписку через `POST /transaction/process` с `paymentMethod: 6`, периодичностью и суммой в `paymentDetails`, описанием и `metadata`. Пользователь должен подтвердить согласие; сохраните ID подписки и адрес подтверждения из ответа.
2. Если требуется встроенный пробный период, сначала вызовите `GET /subscription/trial-supported`. Учитывайте `trialSupported`, `maxTrialPeriodDays` и `minTrialAmount`; срок не должен превышать один период подписки. При создании задайте регулярную цену в `amount`, а пробные параметры — `trialPeriodDays` и `trialAmount`.
3. Отправьте пользователя на подтверждение. Для API/H2H-варианта следуйте отдельной странице «Подписки по H2H», включая `POST /subscription/{id}/start` и `confirmationUrl`.
4. Различайте активацию подписки и успешность пробного платежа. Для платного пробного периода проверяйте платёж с `isTrial: true`; для бесплатного возможна активация без платежа.
5. Отслеживайте `SUBSCRIPTION_ACTIVATED`, `SUBSCRIPTION_PAST_DUE`, `SUBSCRIPTION_CANCELLED`, `SUBSCRIPTION_FAILED`. При необходимости сверяйте `GET /subscription/{subscriptionId}` и список `GET /subscription`.
6. Перед изменением проверьте `GET /subscription/{id}/update-supported`. Если поддерживается, `POST /subscription/{id}/update` передаёт только изменяемые поля (`amount`, `nextChargeAt`, `intervalUnit`, `intervalCount`); эффект применяется со следующего списания.
7. Остановите будущие списания через `POST /subscription/{subscriptionId}/cancel`. Отмена подписки не является автоматическим возвратом уже прошедшего платежа.

## Не упускайте

- Для старой подписки `supported: false` означает, что её нельзя обновить этим методом; предложите отмену и новую подписку.
- Клиент тоже может отменить подписку. Обработчик статусов должен учитывать это вне зависимости от собственного API-вызова.
- Если встроенный пробный период недоступен, документация описывает отдельный сценарий с минимальным первым платежом и изменением суммы после активации. Проверяйте доступность обновления до автоматизации такого потока.

## Источники

В [указателе документации](references/sources.md) откройте все страницы раздела «Рекуррентные СБП-подписки», а также `SubscriptionStatus`, `SubscriptionInterval` и `CallbackSubscriptionStatus`.
