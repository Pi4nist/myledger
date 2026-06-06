from pydantic import BaseModel


class CategoryCreate(BaseModel):
    name: str
    type: str  # 'income' / 'expense'
    icon: str | None = None
    color: str | None = None


class CategoryUpdate(BaseModel):
    name: str | None = None
    icon: str | None = None
    color: str | None = None
    sort_order: int | None = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    type: str
    icon: str | None = None
    color: str | None = None
    is_preset: bool
    user_id: int | None = None
    sort_order: int

    class Config:
        from_attributes = True
