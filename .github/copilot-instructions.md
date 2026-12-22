# Copilot instructions — ZAS-TRAC v1.1

## Current business direction (formal ADR approval pending)

`docs/adr/ADR-011-wts-operational-model-consolidation.md` records the owner-approved WTS direction as **PROPOSED — PENDING OWNER APPROVAL**. Treat it as the current product direction for analysis and planning, but do not claim that code, APIs, roles, or database already implement it. Do not change implementation, API compatibility, or database structure merely because the proposal exists.

- The operational model is Ticket, Participant, and Work Session. Creator (`created_by`) is historical and does not become a Participant automatically. Owner is excluded from operational Beta/WTS behavior; never assign Owner or use Owner for DONE/CLOSED authorization. Preserve historical `owner_id` data and events unless separately approved.
- Dispatcher assignment is distinct from Participant membership and work. Assignment storage for multiple executors is unresolved; do not treat `participants` or `owner_id` as an assignment store and do not design or change the database without explicit approval.
- ASSIGN is allowed from NEW, ASSIGNED, IN_PROGRESS, and PAUSED. The first assignment from NEW changes status to ASSIGNED; additional assignment from ASSIGNED, IN_PROGRESS, or PAUSED does not change status. ASSIGN is forbidden for DONE and CLOSED.
- Participant membership is created on the first successful START. A separate JOIN is not a required work step and is excluded from the working UI. Existing JOIN/LEAVE API routes are not to be removed without a compatibility decision. Historical `ticket_joined` and `ticket_left` events remain.
- START is intended for NEW, ASSIGNED, PAUSED, and IN_PROGRESS; it is forbidden for DONE/CLOSED. Repeating START for the user's active session on the same Ticket returns the existing session. Starting another Ticket switches the user's session; other executors' sessions remain untouched. Priority does not affect START/STOP/SWITCH.
- STOP ends only the current user's session and does not remove Participant membership. A Ticket becomes PAUSED only when no active sessions remain.
- DONE requires IN_PROGRESS, Participant membership, and the initiator's active session on that Ticket. Before confirmed DONE stops sessions, backend must recheck the current active-session composition. If the composition changed after the warning, obtain confirmation again. CLOSED is administrative and intended for Dispatcher/Admin/Super Admin only; backend role/permission mapping remains unresolved.
- ASSIGN is forbidden for DONE and CLOSED.
- At 23:00 at the plant's local time, remaining sessions are a business requirement to stop unless a different work schedule applies. Time zone, exceptions, and mechanism are unresolved; scheduled-stop implementation is out of scope for WTS-05.
- Preserve existing Audit `event_type` names and historical events. Do not invent, rename, or delete events. Snapshot Foundation remains a separate stage.

## Текущая архитектура

- **Backend (`backend/`)** — Python/FastAPI API с PostgreSQL/Supabase и `asyncpg`. `main.py` подключает роутеры; `core/` содержит конфигурацию, зависимости и общие правила; `domain/` — доменные модели и enum; `db/` — репозитории и пул соединений; `services/` — бизнес-операции и workflow-сценарии. В репозитории также остаётся legacy-статика в `backend/static/`.
- **Frontend (`frontend/`)** — React 19 + Vite, JSX и Tailwind CSS. `src/pages/` содержит страницы, `src/components/` — переиспользуемые компоненты, `src/api/` — клиент API и методы ресурсов.
- **Telegram (`tg_bot/`)** — отдельный Aiogram-бот. Документация задаёт боту роль одностороннего канала уведомлений; имеющийся `bot.py` пока содержит базовый polling и `/start`, а не полноценную интеграцию уведомлений.
- **Документация (`docs/`)** — архитектурные ADR и рабочие записи. ADR и документ «Операционная логика v1.1» задают бизнес-контракты; исторические дневники могут описывать более раннее состояние. При расхождениях сверяй нормативные ADR с фактическим кодом и уточняй неоднозначные решения у пользователя, не меняя контракт молча.

## Обязательные правила работы

1. **Не изменяй структуру или схему БД без предварительного согласования с пользователем.** Это включает таблицы, колонки, типы, ограничения, индексы, RLS-политики, миграции и SQL-функции. Не делай предположений о структуре БД по коду — сначала спроси.
2. **Соблюдай разделение на слои:**
   - `routers/` — HTTP, проверка/разбор входа и вызов workflow; не размещай здесь бизнес-правила и прямые операции с репозиториями.
   - `*_workflow.py` — сценарии и оркестрация; по архитектурному контракту здесь централизованы переходы состояния, координация сервисов и фиксация событий.
   - `*_service.py` — доменные операции и локальные бизнес-инварианты; не связывай этот слой с FastAPI/UI.
   - `db/*_repo.py` — только чтение/запись данных; не помещай сюда бизнес-решения.
   - `domain/` — модели и понятия предметной области без зависимости от HTTP и БД.
   - Во frontend держи сетевые вызовы в `src/api/`, UI — в страницах/компонентах; не делай UI источником истины для состояния заявок.
3. **Сохраняй бизнес-инварианты:** `created_by` — исторический автор; Participant фиксирует участие в работах; Work Session фиксирует фактическое время. Owner не используется в операционной логике Beta/WTS. Сессии персональные, не более одной активной на пользователя; `DONE` и `CLOSED` терминальны, `PAUSED` не равен `DONE`. Приоритет — отдельное свойство и не управляет статусами или сессиями.
4. **Идентификация и доступ:** канонический пользователь — Supabase Auth `auth.uid`; не принимай `user_id` как доверенный ввод от frontend/бота. Учитывай заявленное разделение Supabase Auth/RLS и backend. Не вводи собственную систему паролей/JWT/RBAC без отдельного согласования.
5. **События и внешние эффекты:** audit — неизменяемая история бизнес-фактов; уведомления не должны менять бизнес-состояние. Не превращай Telegram в интерфейс управления без явного решения.
6. Перед изменениями изучай связанные ADR, существующие реализации и API-контракты. Не устраняй противоречия между документацией и кодом скрыто: обозначь их и запроси решение, если оно влияет на поведение или данные.
7. Для новых WTS решений сверяйся с ADR-011, учитывая его статус PROPOSED — PENDING OWNER APPROVAL. Не выдавай целевое поведение за реализованное; перед реализацией проверяй связанные endpoints и фактическую схему. Нерешённые вопросы ADR-011 требуют отдельного решения до реализации соответствующего сценария.
