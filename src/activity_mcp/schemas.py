from typing import Annotated

from pydantic import Field

from .config import MAX_MINUTES, MIN_MINUTES

Minutes = Annotated[
    int,
    Field(
        ge=MIN_MINUTES,
        le=MAX_MINUTES,
        description=(
            f"Size of the time window in minutes, counted back from now. "
            f"Must be between {MIN_MINUTES} and {MAX_MINUTES}."
        ),
    ),
]