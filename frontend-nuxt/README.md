# Rent Platform — Frontend (Nuxt 3)

Единое Vue-приложение на Nuxt 3 + TypeScript. Стилистика — design system АГРОГАТОР (зелёная тема, Manrope/Inter).

## Запуск

```bash
npm install
npm run dev
```

Приложение: http://localhost:3000

## Маршруты

| Путь | Описание |
|------|----------|
| `/auth` | Выбор входа / регистрации и роли |
| `/auth/login` | Авторизация |
| `/auth/register?role=owner\|agent` | Регистрация (3 шага) |

## Структура (как в `frontend/apps/auth`)

```
components/
  auth/           — layout, slider, modals
  globalComponents/ — кнопки, модалки, уведомления
  ui/             — кастомные input, select, datepicker, checkbox
pages/auth/       — страницы авторизации
services/         — API-слой
composables/      — уведомления, маска телефона
assets/scss/      — design tokens и стили
types/            — TypeScript типы
```

## API

По умолчанию `NUXT_PUBLIC_API_BASE=http://127.0.0.1:8000`. Пока бэкенд без auth API — login/register работают через заглушку с модалкой успеха.
