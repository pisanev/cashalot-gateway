# Документ
# Файл

# app/db/models/fiscal_document.py
# Python
# class FiscalDocument(Base):
# Таблица:
# fiscal_documents
# -----------------------------

# Назначение:
# один документ Dilovod = одна запись;
# защита от повторной фискализации;
# хранение связи между Dilovod и Cashalot;
# отслеживание online/offline статуса;
# хранение результатов регистрации чека.
from sqlalchemy import Boolean, Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import FailureType, FiscalStatus
from app.db.database import Base
from app.db.models.base import BaseModel


class FiscalDocument(Base, BaseModel):
    """
    Fiscalization state of Dilovod document.
    """

    __tablename__ = "fiscal_documents"

    #
    # Dilovod
    #

    dilovod_document_id: Mapped[str] = mapped_column(
        String(32),
        unique=True,
        nullable=False,
        index=True,
    )

    dilovod_document_type: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        index=True,
    )

    entrepreneur_id: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
        index=True,
    )

    #
    # Processing
    #

    status: Mapped[FiscalStatus] = mapped_column(
        Enum(
            FiscalStatus,
            name="fiscal_status",
        ),
        nullable=False,
        default=FiscalStatus.PENDING,
        index=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    #
    # Cashalot instance
    #

    fiscal_number_rro: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
    )

    cashalot_instance: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    #
    # Receipt
    #

    receipt_local_number: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )

    receipt_fiscal_number: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )

    #
    # Shift
    #

    shift_id: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
    )

    shift_number: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    #
    # Offline mode
    #

    is_offline: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
        index=True,
    )

    online_confirmed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
        index=True,
    )

    offline_receipt = relationship(
        "OfflineReceipt",
        back_populates="fiscal_document",
        uselist=False,
    )

    #
    # Links
    #

    fsko_receipt_link: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    cashalot_receipt_link: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    # only for FAILED status
    failure_type: Mapped[FailureType | None] = mapped_column(
        Enum(
            FailureType,
            name="failure_type",
        ),
        nullable=True,
    )