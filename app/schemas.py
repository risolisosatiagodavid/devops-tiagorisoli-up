from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

NAME_MAX_LENGTH = 255
PRICE_MAX = 1_000_000_000
QUANTITY_MAX = 1_000_000_000

ItemName = Annotated[str, Field(min_length=1, max_length=NAME_MAX_LENGTH)]
ItemPrice = Annotated[float, Field(ge=0, le=PRICE_MAX, allow_inf_nan=False)]
ItemQuantity = Annotated[int, Field(ge=0, le=QUANTITY_MAX)]


class Item(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: ItemName
    price: ItemPrice
    quantity: ItemQuantity


class ItemUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: ItemName | None = None
    price: ItemPrice | None = None
    quantity: ItemQuantity | None = None

    @model_validator(mode="after")
    def reject_explicit_null(self) -> "ItemUpdate":
        nulls = [
            field
            for field in self.model_fields_set
            if getattr(self, field) is None
        ]
        if nulls:
            raise ValueError(
                f"Los campos no admiten null: {', '.join(sorted(nulls))}"
            )
        return self

    name: ItemName | None = None
    price: ItemPrice | None = None
    quantity: ItemQuantity | None = None

    @model_validator(mode="after")
    def reject_explicit_null(self) -> "ItemUpdate":
        # Omitir un campo significa "no cambiar"; enviarlo como null no es válido
        # porque todas las columnas son NOT NULL.
        nulls = [
            field
            for field in self.model_fields_set
            if getattr(self, field) is None
        ]
        if nulls:
            raise ValueError(
                f"Los campos no admiten null: {', '.join(sorted(nulls))}"
            )
        return self
