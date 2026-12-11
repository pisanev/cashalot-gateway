from functools import lru_cache

import yaml

from app.core.config import settings
from app.core.exceptions import (
    FiscalizationError,
)
from app.schemas.config import (
    EntrepreneurConfig,
    EntrepreneursConfig,
)


class EntrepreneurNotFoundError(
    FiscalizationError,
):
    pass


@lru_cache
def load_config() -> EntrepreneursConfig:

    with open(
        settings.entrepreneurs_config_path,
        encoding="utf-8",
    ) as file:

        data = yaml.safe_load(file)

    return EntrepreneursConfig.model_validate(
        data
    )


def get_entrepreneur(
    business_id: str,
) -> EntrepreneurConfig:

    config = load_config()

    try:

        return config.entrepreneurs[
            business_id
        ]

    except KeyError as exc:

        raise EntrepreneurNotFoundError(
            f"Entrepreneur not found: "
            f"{business_id}"
        ) from exc