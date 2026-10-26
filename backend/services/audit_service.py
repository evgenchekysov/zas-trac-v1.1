"""
ZAS‑TRAC — Audit Service
========================

ДАННЫЙ ФАЙЛ ЯВЛЯЕТСЯ АРХИТЕКТУРНЫМ КОНТРАКТОМ
ДЛЯ ХРАНЕНИЯ ИСТОРИИ БИЗНЕС‑СОБЫТИЙ СИСТЕМЫ.

Audit Service является реализацией ADR‑010
Audit Storage & Event Persistence.

--------------------------------------------------
НАЗНАЧЕНИЕ
--------------------------------------------------

Audit Service отвечает за:

- сохранение исторических фактов системы;
- запись бизнес‑событий;
- формирование истории заявок;
- формирование истории оборудования;
- формирование истории ответственности;
- предоставление данных для аналитики;
- предоставление данных для SLA;
- предоставление данных для расследования инцидентов.

Audit Service НЕ отвечает за:

- выполнение бизнес‑операций;
- изменение статусов;
- изменение приоритетов;
- изменение ответственности;
- отправку уведомлений;
- принятие решений.

--------------------------------------------------
ОСНОВНЫЕ ОПРЕДЕЛЕНИЯ
--------------------------------------------------

Event

Event — исторический факт,
который уже произошёл.

Примеры:

ticket_created
ticket_done
ticket_closed
session_started
session_stopped
ticket_priority_changed
owner_assigned

Event является фактом.

Event не является командой.

--------------------------------------------------
Audit
--------------------------------------------------

Audit является исторической памятью системы.

Audit отвечает на вопрос:

"Что произошло?"

Audit не является Timeline.

Audit не является рабочим экраном.

Audit является внутренним источником истории.

--------------------------------------------------
Audit и System Log
--------------------------------------------------

Audit хранит:

- историю бизнеса;
- историю работ;
- историю заявок.

System Log хранит:

- историю платформы;
- ошибки;
- технические события.

Пример Audit события:

ticket_done

Пример System Log события:

db_error

Audit и System Log являются разными подсистемами.

--------------------------------------------------
ИНВАРИАНТЫ
--------------------------------------------------

1. Append Only

Audit Event создаётся один раз.

Удаление запрещено.

Редактирование запрещено.

Изменение существующего Event запрещено.

Исправление выполняется созданием нового Event.

--------------------------------------------------

2. Исторический снимок

Каждый Event обязан содержать
достаточный объём данных для чтения
без восстановления исторического состояния системы.

Примеры:

user_name

asset_name

priority

ticket_status

--------------------------------------------------

3. Человекочитаемость

Каждый Event обязан содержать:

event_message

Пример:

"Иванов начал работу по заявке №24"

--------------------------------------------------

4. Audit обязателен

Успешная запись Audit Event
является обязательной частью
успешного завершения бизнес‑операции.

Если запись Event невозможна:

операция считается незавершённой.

Пользователь получает ошибку
и обязан повторить действие.

--------------------------------------------------

5. Источник истины

Для времени работы:

Work Session является источником истины.

Для истории действий:

Audit является источником истины.

--------------------------------------------------
СТРУКТУРА AUDIT EVENT
--------------------------------------------------

Каждая запись Audit обязана содержать:

event_type

ticket_id
user_id
asset_qr

ticket_status
priority

user_name
asset_name

event_message

event_data

created_at

--------------------------------------------------
КАТЕГОРИИ СОБЫТИЙ
--------------------------------------------------

Ticket Events

ticket_created
ticket_joined
ticket_left
ticket_assigned
ticket_reassigned
ticket_in_progress
ticket_paused
ticket_auto_paused
ticket_resumed
ticket_done
ticket_closed
ticket_asset_changed

--------------------------------------------------

Session Events

session_started
session_stopped
session_auto_stopped

--------------------------------------------------

Priority Events

ticket_priority_changed
priority_review_requested
priority_review_approved
priority_review_rejected
priority_locked

--------------------------------------------------

Ownership Events

owner_assigned
owner_reassigned
owner_removed
dispatcher_assigned

--------------------------------------------------

Asset Events

asset_linked
asset_criticality_changed
asset_out_of_service
asset_returned_to_service

--------------------------------------------------

SLA Events

response_sla_warning
response_sla_breached

--------------------------------------------------
НЕ ЯВЛЯЮТСЯ AUDIT EVENT
--------------------------------------------------

Не записываются в Audit:

- комментарии пользователя;
- служебные заметки;
- технические пояснения;
- ошибки платформы;
- ошибки авторизации;
- ошибки API;
- ошибки Telegram;
- ошибки базы данных.

Они относятся к System Log.

--------------------------------------------------
ЧТО Audit Service НЕ ДЕЛАЕТ
--------------------------------------------------

Audit Service НЕ:

- меняет Ticket;
- меняет Priority;
- меняет Ownership;
- стартует Session;
- останавливает Session;
- вызывает Telegram;
- агрегирует аналитику;
- делает выводы;
- принимает решения.

Audit Service:

- записывает Event;
- возвращает результат записи.

--------------------------------------------------
ГЛАВНЫЙ ПРИНЦИП
--------------------------------------------------

Люди выполняют работу.

Work Session фиксирует работу.

Ticket фиксирует состояние процесса.

Audit фиксирует историю.

--------------------------------------------------
КОНЕЦ АРХИТЕКТУРНОГО КОНТРАКТА
--------------------------------------------------
"""

from db.audit_repo import AuditRepo


class AuditService:

    def __init__(self):
        self.repo = AuditRepo()

    async def log_event(
        self,
        event_type: str,
        user_id: str | None = None,
        ticket_id: int | None = None,
        asset_qr: str | None = None,

        ticket_status: str | None = None,
        priority: str | None = None,

        user_name: str | None = None,
        asset_name: str | None = None,

        event_message: str | None = None,
        event_data: dict | None = None,
    ):
        """
        Создаёт Audit Event.

        При ошибке записи выбрасывает исключение.

        Согласно ADR‑010:
        отсутствие записи Audit Event
        означает незавершённую бизнес‑операцию.
        """

        return await self.repo.create_event(
            event_type=event_type,

            ticket_id=ticket_id,
            user_id=user_id,
            asset_qr=asset_qr,

            ticket_status=ticket_status,
            priority=priority,

            user_name=user_name,
            asset_name=asset_name,

            event_message=event_message,
            event_data=event_data or {},
        )
    