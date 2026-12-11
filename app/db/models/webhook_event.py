# События WebHook
# Файл
#
# app/db/models/webhook_event.py
# Python
# class WebHookEvent(Base):
# Таблица:
#
# webhook_events
#
# ---------------------------------
# Назначение:
# хранить каждый входящий WebHook от Dilovod;
# обеспечивать аудит;
# позволять повторную обработку при ошибках;
# разбирать проблемные случаи без обращения к логам;
# быть источником задач для фискализации.

from sqlalchemy import JSON, Boolean, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base
from app.db.models.base import BaseModel


class WebhookEvent(Base, BaseModel):
    """
    Incoming Dilovod webhook event.
    """

    __tablename__ = "webhook_events"



    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    object_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    object_id: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        index=True,
    )

    processed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
        index=True,
    )

    processing_error: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    payload: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )
