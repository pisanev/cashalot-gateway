# Офлайн чеки
# Файл
#
# app/db/models/offline_receipt.py
# Python
# class OfflineReceipt(Base):
# Таблица:
#
# offline_receipts
#
# -----------------------------------------
# Назначение модели:
# отслеживание чеков, зарегистрированных Cashalot в офлайн-режиме;
# периодическая проверка их состояния worker-ом;
# обновление FiscalDocument;
# обновление remark в Dilovod после получения окончательного фискального номера.

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.db.models.base import BaseModel


class OfflineReceipt(Base, BaseModel):
    """
    Offline fiscal receipts waiting
    for online confirmation.
    """

    __tablename__ = "offline_receipts"

    fiscal_document_id: Mapped[int] = mapped_column(
        ForeignKey(
            "fiscal_documents.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        unique=True,
        index=True,
    )
    
    
    
    fiscal_document = relationship(
        "FiscalDocument",
        back_populates="offline_receipt",
    )

    receipt_local_number: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
    )

    receipt_fiscal_number: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )

    shift_id: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
        index=True,
    )

    online_confirmed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
        index=True,
    )

    check_attempts: Mapped[int] = mapped_column(
        nullable=False,
        default=0,
        server_default="0",
    )

    last_check_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    next_check_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_by_offline_session: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
