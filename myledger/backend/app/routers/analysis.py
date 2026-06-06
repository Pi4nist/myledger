from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.analysis import (
    OverviewResponse,
    CategoryPieItem,
    MonthlyTrendItem,
    DailyHeatmapItem,
    RankingItem,
    ComparisonResponse,
)
from app.services.analysis_service import (
    get_overview,
    get_category_pie,
    get_monthly_trend,
    get_daily_heatmap,
    get_ranking,
    get_comparison,
)
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/analysis", tags=["数据分析"])


@router.get("/overview", response_model=OverviewResponse)
def overview(
    month: Optional[str] = Query(None, description="月份，如 2026-06，默认本月"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """月度收支总览"""
    return get_overview(db, current_user.id, month)


@router.get("/category-pie", response_model=List[CategoryPieItem])
def category_pie(
    month: Optional[str] = Query(None, description="月份，默认本月"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """支出分类占比"""
    return get_category_pie(db, current_user.id, month)


@router.get("/monthly-trend", response_model=List[MonthlyTrendItem])
def monthly_trend(
    months: int = Query(12, ge=1, le=24, description="月份数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """月度收支趋势"""
    return get_monthly_trend(db, current_user.id, months)


@router.get("/daily-heatmap", response_model=List[DailyHeatmapItem])
def daily_heatmap(
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """日消费热力图"""
    return get_daily_heatmap(db, current_user.id, year, month)


@router.get("/ranking", response_model=List[RankingItem])
def ranking(
    month: Optional[str] = Query(None),
    top_n: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """消费排行榜"""
    return get_ranking(db, current_user.id, month, top_n)


@router.get("/comparison", response_model=ComparisonResponse)
def comparison(
    month: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """同比环比分析"""
    return get_comparison(db, current_user.id, month)
