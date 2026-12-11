from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.db.models.webhook_event import (
    WebhookEvent,
)


class WebhookEventRepository:

    def __init__(
        self,
        session: AsyncSession,
    ) -> None:
        self.session = session

    async def create(
        self,
        action: str,
        object_name: str,
        object_id: str,
        payload: dict,
    ) -> WebhookEvent:

        event = WebhookEvent(
            action=action,
            object_name=object_name,
            object_id=object_id,
            payload=payload,
        )

        self.session.add(event)

        await self.session.flush()

        return event

    async def find_last(
        self,
        object_id: str,
    ) -> WebhookEvent | None:

        result = await self.session.execute(
            select(WebhookEvent)
            .where(
                WebhookEvent.object_id
                == object_id
            )
            .order_by(
                WebhookEvent.id.desc()
            )
        )

        return result.scalars().first()

    async def mark_processed(
        self,
        object_id: str,
    ) -> None:

        event = await self.find_last(
            object_id
        )

        if event:

            event.processed = True

    async def mark_failed(
        self,
        object_id: str,
        error: str,
    ) -> None:

        event = await self.find_last(
            object_id
        )

        if event:

            event.processing_error = error