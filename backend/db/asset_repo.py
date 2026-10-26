from db.pool import get_pool


class AssetRepo:

    async def get(
        self,
        qr_code: str,
    ):
        pool = await get_pool()

        async with pool.acquire() as conn:

            row = await conn.fetchrow(
                """
                SELECT
                    qr_code,
                    name,
                    location,
                    cost_center
                FROM assets
                WHERE qr_code = $1
                """,
                qr_code,
            )

            return dict(row) if row else None

    async def list(self):
        pool = await get_pool()

        async with pool.acquire() as conn:

            rows = await conn.fetch(
                """
                SELECT
                    qr_code,
                    name,
                    location
                FROM assets
                ORDER BY name
                """
            )

            return [dict(row) for row in rows]