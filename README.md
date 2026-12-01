# NKO Reporting Service

REST API для учёта проектов НКО и подготовки отчётных сводок по требованиям Фонда президентских грантов (ФПГ).


## Содержание

- [Быстрый старт](#быстрый-старт)
- [Запуск тестов](#запуск-тестов)
- [API](#api)
- [Технологии и почему](#технологии-и-почему)
- [Архитектура](#архитектура)
- [Переменные окружения](#переменные-окружения)
- [Мотивация участия](#мотивация-участия)

## Быстрый старт

Требования: Docker и Docker Compose.

```bash
# 1. Скопировать пример окружения
cp .env.example .env

# 2. Поднять сервисы (Postgres + API)
docker compose up
```

Сервис будет доступен по адресам:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

При старте автоматически выполняются:

1. Миграции Alembic (`alembic upgrade head`).
2. Загрузка справочных и демо-данных (`python -m app.seed`).
3. Запуск Uvicorn.

## Запуск тестов

```bash
docker compose run --rm web pytest -v
```

26 тестов покрывают:

- расчёт отклонения показателей (`tests/test_calculations.py`);
- расчёт полноты отчёта (`tests/test_completeness.py`);
- валидацию Pydantic-схем (`tests/test_schemas.py`);
- правила submit и отказ при неполном отчёте (`tests/test_submit.py`).

Расчётная логика вынесена в `app/calculations/` и тестируется без поднятия HTTP и без БД.

## API

Все эндпоинты имеют префикс `/api/v1`.

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/projects` | Создать проект |
| PUT | `/projects/{project_id}` | Обновить проект (с записью в историю) |
| POST | `/projects/{project_id}/events` | Создать мероприятие |
| POST | `/projects/{project_id}/indicators` | Создать показатель (с расчётом отклонения) |
| POST | `/reports` | Создать черновик отчёта (с расчётом полноты) |
| POST | `/reports/{report_id}/submit` | Утвердить отчёт |

Коды ответов: `201` (создано), `200` (успех), `400` (неполный отчёт), `404` (не найдено), `409` (конфликт/повторный submit), `422` (валидация).

### Пример: создание проекта

```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Тестовый проект",
    "fpg_grant_id": "ФПГ-2024-123",
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "org_size": 5,
    "description": "Описание"
  }'
```

### Пример: создание показателя

```bash
curl -X POST http://localhost:8000/api/v1/projects/1/indicators \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Количество консультаций",
    "indicator_type": "количественный",
    "value": 5.0,
    "target_value": 10.0,
    "unit": "шт",
    "period": "месяц",
    "event_id": 1
  }'
```

Ответ содержит `deviation_pct` и `warning`, если отклонение больше 30% или цель не задана.

## Технологии и почему

| Технология | Почему |
|------------|--------|
| **Python 3.11** | Требование ТЗ, современный синтаксис (`str \| None`, `match`) |
| **FastAPI** | Автоматическая OpenAPI-документация, валидация через Pydantic, высокая скорость разработки |
| **PostgreSQL** | Требование ТЗ, поддержка JSONB для `participants` / `attachments` / `summary` |
| **SQLAlchemy 2.0** | Зрелая ORM, явные модели, поддержка миграций через Alembic |
| **Alembic** | Требование ТЗ, версионирование схемы БД |
| **Pydantic v2** | Валидация на уровне схем, `field_validator` / `model_validator` для бизнес-правил |
| **pydantic-settings** | Чтение `.env` типобезопасно |
| **pytest** | Требование ТЗ, простые и быстрые тесты |
| **Docker Compose** | Требование ТЗ, запуск одной командой |

## Архитектура

```
app/
├── api/              # HTTP-слой: роутеры, статусы, HTTPException
├── services/         # Бизнес-логика: создание, обновление, submit
├── calculations/     # Чистые функции: deviation, completeness (без БД и HTTP)
├── models/           # SQLAlchemy-модели (таблицы)
├── schemas/          # Pydantic-схемы (валидация входа/выхода)
├── database.py       # Подключение к БД, Base, get_db
├── config.py         # Настройки из .env
├── seed.py           # Идемпотентная загрузка справочных/демо-данных
└── main.py           # Точка входа FastAPI, подключение роутеров
```

### Где расчёты

Расчётная логика вынесена в `app/calculations/` и не зависит от БД и HTTP:

- `metrics.py` — `calculate_deviation(value, target_value)` → `DeviationResult(deviation_pct, warning)`.
- `completeness.py` — `calculate_completeness(project, events, indicators)` → `int`.

Эти функции принимают простые объекты (через `Protocol`), поэтому тестируются без поднятия БД. Это требование ТЗ: «расчётная логика должна быть детерминированной функцией и проверяться тестами без поднятия HTTP».

### Где доступ к данным

- `app/models/` — SQLAlchemy-модели: `Project`, `Event`, `Indicator`, `ProjectHistory`, `Report`.
- `app/services/` — сервисы, которые используют `Session` и модели. Например, `report_service._events_in_period` фильтрует мероприятия по датам.
- `app/api/` — роутеры, которые вызывают сервисы и возвращают ответы. Роутеры не содержат бизнес-логики, только HTTP-семантику (404, 409, 422).

### Как устроена история изменений

История изменений проекта хранится в отдельной таблице `project_history`:

- `project_id` — ссылка на проект;
- `field_name` — имя изменённого поля;
- `old_value` / `new_value` — старое и новое значение;
- `changed_at` — timestamp.

При `PUT /projects/{id}` сервис `project_service.update_project`:

1. Берёт только явно переданные поля (`model_dump(exclude_unset=True)`).
2. Для каждого поля сравнивает старое и новое значение.
3. Если они различаются — пишет строку в `project_history` и обновляет поле.

Поля, которые не менялись, в историю не попадают. История не удаляется при редактировании — она только дополняется.

### Обезличивание участников

Персональные данные участников не принимаются и не хранятся. Участник передаётся только как:

- `pseudonym` — псевдоним формата `P-<8 hex-символов>` (например, `P-a1b2c3d4`);
- `category` — категория (например, `beneficiary`, `volunteer`).

Валидация псевдонима — в `app/schemas/event.py` (`PSEUDONYM_PATTERN`). Реальные ФИО отклоняются с `422`.

## Переменные окружения

Скопируйте `.env.example` в `.env` и при необходимости измените:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=nko_db
DATABASE_URL=postgresql://postgres:postgres@db:5432/nko_db
```

| Переменная | Описание |
|------------|----------|
| `POSTGRES_USER` | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL |
| `POSTGRES_DB` | Имя базы данных |
| `DATABASE_URL` | Строка подключения. Внутри Docker хост — `db`, порт — `5432` |

Важно: `DATABASE_URL` должен указывать на `db:5432` (имя сервиса в `docker-compose.yml`), а не на `localhost`. С хоста БД доступна на `localhost:5434` (проброшенный порт).
