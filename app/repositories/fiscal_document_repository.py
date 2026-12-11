from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.enums import FiscalStatus
from app.db.models.fiscal_document import (
    FiscalDocument,
)


class FiscalDocumentRepository:

    def __init__(
        self,
        session: AsyncSession,
    ) -> None:
        self.session = session

    async def get_by_document_id(
        self,
        dilovod_document_id: str,
    ) -> FiscalDocument | None:

        result = await self.session.execute(
            select(FiscalDocument).where(
                FiscalDocument.dilovod_document_id
                == dilovod_document_id
            )
        )

        return result.scalar_one_or_none()

    async def get_locked(
        self,
        dilovod_document_id: str,
    ) -> FiscalDocument | None:

        result = await self.session.execute(
            select(FiscalDocument)
            .where(
                FiscalDocument.dilovod_document_id
                == dilovod_document_id
            )
            .with_for_update()
        )

        return result.scalar_one_or_none()

    async def get_or_create_locked(
        self,
        dilovod_document_id: str,
        dilovod_document_type: str,
    ) -> FiscalDocument:

        try:

            async with (
                self.session.begin_nested()
            ):

                document = FiscalDocument(
                    dilovod_document_id=
                    dilovod_document_id,

                    dilovod_document_type=
                    dilovod_document_type,

                    status=
                    FiscalStatus.PENDING,
                )

                self.session.add(
                    document
                )

                await self.session.flush()

        except IntegrityError:
            # документ уже создан
            pass

        return await self.get_locked(
            dilovod_document_id
        )