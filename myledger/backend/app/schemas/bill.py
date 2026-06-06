from datetime import date, datetime
from pydantic import BaseModel


class BillCreate(BaseModel):
    category_id: int
    type: str  # 'income' or 'expense'
    amount: float
    bill_date: date
    note: str | None = None


class BillUpdate(BaseModel):
    category_id: int | None = None
    type: str | None = None
    amount: float | None = None
    bill_date: date | None = None
    note: str | None = None


class BillResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    type: str
    amount: float
    bill_date: date
    note: str | None = None
    created_at: datetime
    updated_at: datetime
    category_name: str | None = None
    category_icon: str | None = None
    category_color: str | None = None

    class Config:
        from_attributes = True


class BillListResponse(BaseModel):
    items: list[BillResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BillQueryParams(BaseModel):
    page: int = 1
    page_size: int = 20
    type: str | None = None  # 'income' / 'expense'
    category_id: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    keyword: str | None = None
