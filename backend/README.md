# Rent Platform — Backend

Django + DRF. Модели разбиты по приложениям.

## Запуск

### Локально (SQLite)

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Админка: http://127.0.0.1:8000/admin/

### Docker (PostgreSQL)

```bash
cp .env.example .env
# В .env: DATABASE_URL=postgres://rent:rent@db:5432/rent
docker compose up --build
```

## Приложения

| App | Назначение |
|-----|------------|
| `accounts` | User, OwnerProfile, AgentProfile, EmployeeProfile, AdminStaff |
| `subscriptions` | Тарифы, функции, подписки, лимиты, аддоны |
| `organizations` | Филиалы, привязка сотрудников |
| `listings` | Listing (MTI) → ApartmentListing, YachtListing, единицы |
| `scheduling` | Исключения расписания, слоты, блокировки |
| `partnerships` | Партнёрства агент↔владелец, приглашения |
| `deals` | Сделки, арендаторы, акты приёма-передачи |
| `payments` | Подписки, безопасная сделка, комиссия с агента |
| `showcases` | Витрины, заявки на модерацию |
| `support` | Тикеты и чат техподдержки |
| `notifications` | Шаблоны и уведомления |

## Ключевые бизнес-правила в моделях

- Монетизация: **подписки** (`subscriptions`) + опционально **безопасная сделка** (`Deal.payment_method = secure_platform`)
- Комиссия платформы: **только с агента** (`payments.AgentPlatformCommission`), ставка из тарифа агента (`SubscriptionPlan.secure_deal_commission_percent`)
- Объявления: **multi-table inheritance** — `Listing` → `ApartmentListing` / `YachtListing`
- Админ-панель: роли `AdminStaff` — admin, moderator, support
