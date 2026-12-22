from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]
Age = Annotated[int, Field(ge=0, le=120)]
Price = Annotated[float, Field(gt=0, allow_inf_nan=False)]


class UpdateModel(BaseModel):
    # Поле можно пропустить, но записывать null в таблицу нельзя.
    @field_validator("*")
    @classmethod
    def check_value(cls, value):
        if value is None:
            raise ValueError("Поле не может быть null")
        return value


class UserCreate(BaseModel):
    name: Name
    age: Age


class UserUpdate(UpdateModel):
    name: Name | None = None
    age: Age | None = None


class UserResponse(UserCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductCreate(BaseModel):
    name: Name
    price: Price


class ProductUpdate(UpdateModel):
    name: Name | None = None
    price: Price | None = None


class ProductResponse(ProductCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderItemResponse(OrderItemCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class OrderCreate(BaseModel):
    user_id: int = Field(gt=0)
    items: list[OrderItemCreate] = Field(min_length=1)


class OrderUpdate(UpdateModel):
    user_id: int | None = Field(default=None, gt=0)
    items: list[OrderItemCreate] | None = Field(default=None, min_length=1)


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    items: list[OrderItemResponse]
