from db.pool import get_pool
import json

class AuditRepo:

    # -------------------------------------------------
    # CREATE EVENT
    # -------------------------------------------------

    async def create_event(
        self,
        event_type: str,

        ticket_id=None,
        user_id=None,
        asset_qr=None,

        ticket_status=None,
        priority=None,

        user_name=None,
        asset_name=None,

        event_message=None,
        event_data=None,
    ):
        pool = await get_pool()

        async with pool.acquire() as conn:

            row = await conn.fetchrow(
                """
                INSERT INTO audit_events (

                    event_type,

                    ticket_id,
                    user_id,
                    asset_qr,

                    ticket_status,
                    priority,

                    user_name,
                    asset_name,

                    event_message,
                    event_data

                )
                VALUES (

                    $1,

                    $2,
                    $3,
                    $4,

                    $5,
                    $6,

                    $7,
                    $8,

                    $9,
                    $10

                )
                RETURNING *
                """,

                event_type,

                ticket_id,
                user_id,
                asset_qr,

                ticket_status,
                priority,

                user_name,
                asset_name,

                event_message,
                json.dumps(event_data or {}),
            )

            return dict(row)

    # -------------------------------------------------
    # GET HISTORY BY TICKET
    # -------------------------------------------------

    async def get_by_ticket(
        self,
        ticket_id: int,
    ):
        pool = await get_pool()

        async with pool.acquire() as conn:

            rows = await conn.fetch(
                """
                SELECT *
                FROM audit_events
                WHERE ticket_id = $1
                ORDER BY created_at ASC
                """,
                ticket_id,
            )

            return [dict(row) for row in rows]

    # -------------------------------------------------
    # GET HISTORY BY USER
    # -------------------------------------------------

    async def get_by_user(
        self,
        user_id,
    ):
        pool = await get_pool()

        async with pool.acquire() as conn:

            rows = await conn.fetch(
                """
                SELECT *
                FROM audit_events
                WHERE user_id = $1
                ORDER BY created_at DESC
                """,
                user_id,
            )

            return [dict(row) for row in rows]

    # -------------------------------------------------
    # GET HISTORY BY ASSET
    # -------------------------------------------------

    async def get_by_asset(
        self,
        asset_qr: str,
    ):
        pool = await get_pool()

        async with pool.acquire() as conn:

            rows = await conn.fetch(
                """
                SELECT *
                FROM audit_events
                WHERE asset_qr = $1
                ORDER BY created_at DESC
                """,
                asset_qr,
            )

            return [dict(row) for row in rows]

    # -------------------------------------------------
    # LAST EVENTS
    # -------------------------------------------------

    async def get_last_events(
        self,
        limit: int = 100,
    ):
        pool = await get_pool()

        async with pool.acquire() as conn:

            rows = await conn.fetch(
                """
                SELECT *
                FROM audit_events
                ORDER BY created_at DESC
                LIMIT $1
                """,
                limit,
            )

            return [dict(row) for row in rows]