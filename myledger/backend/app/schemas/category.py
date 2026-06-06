from typing import Optional

from pydantic import BaseModel


class CategoryCreate(BaseModel):
    name: str
    type: str  # 'income' / 'expense'
    icon: Optional[str] = None
    color: Optional[str] = None


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    sort_order: Optional[int] = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    type: str
    icon: Optional[str] = None
    color: Optional[str] = None
    is_preset: bool
    user_id: Optional[int] = None
    sort_order: int

    class Config:
        from_attributes = True
