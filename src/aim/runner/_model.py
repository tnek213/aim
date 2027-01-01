from typing import ClassVar

from pydantic import BaseModel, ConfigDict


class Model(BaseModel):
    """The base of every value in the runner's interface: immutable and strict about extra
    fields, so a typo in a caller's data fails loudly."""

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True, extra="forbid")
