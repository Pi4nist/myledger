from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel


class BillCreate(BaseModel):
    category_id: int
    type: str  # 'income' or 'expense'
    amount: float
    bill_date: date
    note: Optional[str] = None


class BillUpdate(BaseModel):
    category_id: Optional[int] = None
    type: Optional[str] = None
    amount: Optional[float] = None
    bill_date: Optional[date] = None
    note: Optional[str] = None


class BillResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    type: str
    amount: float
    bill_date: date
    note: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    category_name: Optional[str] = None
    category_icon: Optional[str] = None
    category_color: Optional[str] = None

    class Config:
        from_attributes = True


class BillListResponse(BaseModel):
    items: List[BillResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BillQueryParams(BaseModel):
    page: int = 1
    page_size: int = 20
    type: Optional[str] = None  # 'income' / 'expense'
    category_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    keyword: Optional[str] = None
