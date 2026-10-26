from db.pool import get_pool


class UserRepo:

    async def get(
        self,
        user_id: str,
    ):
        pool = await get_pool()

        async with pool.acquire() as conn:

            row = await conn.fetchrow(
                """
                SELECT
                    id,
                    full_name,
                    email
                FROM users
                WHERE id = $1
                """,
                user_id,
            )

            return dict(row) if row else None