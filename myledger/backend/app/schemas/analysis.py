from pydantic import BaseModel


class OverviewResponse(BaseModel):
    total_income: float
    total_expense: float
    balance: float
    bill_count: int
    avg_daily_expense: float
    budget_usage: float | None = None  # 预算使用百分比


class CategoryPieItem(BaseModel):
    category_id: int
    category_name: str
    category_icon: str | None = None
    category_color: str | None = None
    amount: float
    percentage: float


class MonthlyTrendItem(BaseModel):
    month: str
    income: float
    expense: float
    balance: float


class DailyHeatmapItem(BaseModel):
    date: str
    amount: float
    count: int


class RankingItem(BaseModel):
    category_name: str
    category_icon: str | None = None
    category_color: str | None = None
    total_amount: float
    count: int
    percentage: float


class ComparisonData(BaseModel):
    current_amount: float
    previous_amount: float
    change_amount: float
    change_percentage: float


class ComparisonResponse(BaseModel):
    income: ComparisonData
    expense: ComparisonData
