"""数据分析服务层 — 使用 Pandas + NumPy 进行统计分析"""
from datetime import date, timedelta
from calendar import monthrange
from typing import Dict, List, Optional

import pandas as pd
import numpy as np
from sqlalchemy.orm import Session

from app.models.bill import Bill
from app.models.category import Category
from app.schemas.analysis import (
    OverviewResponse,
    CategoryPieItem,
    MonthlyTrendItem,
    DailyHeatmapItem,
    RankingItem,
    ComparisonData,
    ComparisonResponse,
)


def _get_bills_df(db: Session, user_id: int) -> pd.DataFrame:
    """获取用户所有有效账单的 DataFrame"""
    bills = (
        db.query(Bill)
        .filter(Bill.user_id == user_id, Bill.is_deleted == False)
        .all()
    )
    if not bills:
        return pd.DataFrame(columns=["id", "category_id", "type", "amount", "bill_date", "note"])

    data = [
        {
            "id": b.id,
            "category_id": b.category_id,
            "type": b.type,
            "amount": b.amount,
            "bill_date": b.bill_date,
            "note": b.note or "",
        }
        for b in bills
    ]
    df = pd.DataFrame(data)
    df["bill_date"] = pd.to_datetime(df["bill_date"])
    df["month"] = df["bill_date"].dt.strftime("%Y-%m")
    return df


def _get_category_map(db: Session, user_id: int) -> Dict[int, dict]:
    """获取分类 ID -> 分类信息映射"""
    cats = (
        db.query(Category)
        .filter((Category.is_preset == True) | (Category.user_id == user_id))
        .all()
    )
    return {
        c.id: {"name": c.name, "icon": c.icon, "color": c.color, "type": c.type}
        for c in cats
    }


# ==================== 月度总览 ====================

def get_overview(db: Session, user_id: int, month: Optional[str] = None) -> OverviewResponse:
    """获取月度收支总览"""
    df = _get_bills_df(db, user_id)
    cat_map = _get_category_map(db, user_id)

    if month is None:
        month = date.today().strftime("%Y-%m")

    month_df = df[df["month"] == month] if not df.empty else df

    total_income = month_df[month_df["type"] == "income"]["amount"].sum() if not month_df.empty else 0.0
    total_expense = month_df[month_df["type"] == "expense"]["amount"].sum() if not month_df.empty else 0.0
    bill_count = len(month_df)

    # 日均消费
    if month:
        y, m = month.split("-")
        days_in_month = monthrange(int(y), int(m))[1]
        today = date.today()
        if month == today.strftime("%Y-%m"):
            days_passed = today.day
        else:
            days_passed = days_in_month
    else:
        days_passed = 30
    avg_daily = round(total_expense / days_passed, 2) if days_passed > 0 else 0.0

    return OverviewResponse(
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        balance=round(total_income - total_expense, 2),
        bill_count=bill_count,
        avg_daily_expense=avg_daily,
        budget_usage=None,
    )


# ==================== 分类占比饼图 ====================

def get_category_pie(db: Session, user_id: int, month: Optional[str] = None) -> List[CategoryPieItem]:
    """获取支出分类占比"""
    df = _get_bills_df(db, user_id)
    cat_map = _get_category_map(db, user_id)

    if month is None:
        month = date.today().strftime("%Y-%m")

    expense_df = df[(df["month"] == month) & (df["type"] == "expense")] if not df.empty else df
    if expense_df.empty:
        return []

    grouped = expense_df.groupby("category_id")["amount"].sum().reset_index()
    total = grouped["amount"].sum()

    result = []
    for _, row in grouped.iterrows():
        cid = int(row["category_id"])
        cat = cat_map.get(cid, {"name": "未知", "icon": None, "color": None})
        result.append(
            CategoryPieItem(
                category_id=cid,
                category_name=cat["name"],
                category_icon=cat["icon"],
                category_color=cat["color"],
                amount=round(row["amount"], 2),
                percentage=round(row["amount"] / total * 100, 1) if total > 0 else 0.0,
            )
        )
    return sorted(result, key=lambda x: x.amount, reverse=True)


# ==================== 月度趋势图 ====================

def get_monthly_trend(db: Session, user_id: int, months: int = 12) -> List[MonthlyTrendItem]:
    """获取近 N 个月收支趋势"""
    df = _get_bills_df(db, user_id)
    if df.empty:
        return []

    # 生成月份序列
    today = date.today()
    month_list = []
    for i in range(months - 1, -1, -1):
        d = today.replace(day=1) - timedelta(days=1)
        d = d.replace(day=1)
        d = d.replace(year=d.year - i // 12, month=((d.month - 1 - i) % 12) + 1)
        m = today.replace(day=1)
        for j in range(i):
            if m.month == 1:
                m = m.replace(year=m.year - 1, month=12)
            else:
                m = m.replace(month=m.month - 1)
        month_list.append(m.strftime("%Y-%m"))

    result = []
    for m in month_list:
        month_df = df[df["month"] == m]
        income = month_df[month_df["type"] == "income"]["amount"].sum()
        expense = month_df[month_df["type"] == "expense"]["amount"].sum()
        result.append(
            MonthlyTrendItem(
                month=m,
                income=round(income, 2),
                expense=round(expense, 2),
                balance=round(income - expense, 2),
            )
        )
    return result


# ==================== 日消费热力图 ====================

def get_daily_heatmap(db: Session, user_id: int, year: Optional[int] = None, month: Optional[int] = None) -> List[DailyHeatmapItem]:
    """获取日消费热力图数据"""
    df = _get_bills_df(db, user_id)
    today = date.today()

    if year is None:
        year = today.year
    if month is None:
        month = today.month

    if df.empty:
        return []

    month_df = df[
        (df["bill_date"].dt.year == year) & (df["bill_date"].dt.month == month)
    ]
    if month_df.empty:
        return []

    daily = month_df.groupby(month_df["bill_date"].dt.strftime("%Y-%m-%d")).agg(
        amount=("amount", "sum"),
        count=("id", "count"),
    ).reset_index()

    daily.columns = ["date", "amount", "count"]
    return [
        DailyHeatmapItem(
            date=row["date"],
            amount=round(row["amount"], 2),
            count=int(row["count"]),
        )
        for _, row in daily.iterrows()
    ]


# ==================== 排行榜 ====================

def get_ranking(db: Session, user_id: int, month: Optional[str] = None, top_n: int = 10) -> List[RankingItem]:
    """获取消费排行榜（分类维度）"""
    df = _get_bills_df(db, user_id)
    cat_map = _get_category_map(db, user_id)

    if month is None:
        month = date.today().strftime("%Y-%m")

    expense_df = df[(df["month"] == month) & (df["type"] == "expense")] if not df.empty else df
    if expense_df.empty:
        return []

    grouped = expense_df.groupby("category_id").agg(
        total_amount=("amount", "sum"),
        count=("id", "count"),
    ).reset_index()

    total = grouped["total_amount"].sum()
    grouped = grouped.sort_values("total_amount", ascending=False).head(top_n)

    result = []
    for _, row in grouped.iterrows():
        cid = int(row["category_id"])
        cat = cat_map.get(cid, {"name": "未知", "icon": None, "color": None})
        result.append(
            RankingItem(
                category_name=cat["name"],
                category_icon=cat["icon"],
                category_color=cat["color"],
                total_amount=round(row["total_amount"], 2),
                count=int(row["count"]),
                percentage=round(row["total_amount"] / total * 100, 1) if total > 0 else 0.0,
            )
        )
    return result


# ==================== 同比环比 ====================

def get_comparison(db: Session, user_id: int, current_month: Optional[str] = None) -> ComparisonResponse:
    """获取收支同比环比数据"""
    df = _get_bills_df(db, user_id)

    if current_month is None:
        current_month = date.today().strftime("%Y-%m")

    y, m = current_month.split("-")
    y, m = int(y), int(m)

    # 上月
    if m == 1:
        prev_month = f"{y - 1}-12"
    else:
        prev_month = f"{y}-{m - 1:02d}"

    # 去年同月
    last_year_month = f"{y - 1}-{m:02d}"

    def _calc(df, month):
        if df.empty:
            return {"income": 0.0, "expense": 0.0}
        mdf = df[df["month"] == month]
        return {
            "income": mdf[mdf["type"] == "income"]["amount"].sum(),
            "expense": mdf[mdf["type"] == "expense"]["amount"].sum(),
        }

    cur = _calc(df, current_month)
    prev = _calc(df, prev_month)
    last_year = _calc(df, last_year_month)

    def _compare(cur_val, prev_val):
        change = cur_val - prev_val
        pct = round(change / prev_val * 100, 1) if prev_val != 0 else 0.0
        return ComparisonData(
            current_amount=round(cur_val, 2),
            previous_amount=round(prev_val, 2),
            change_amount=round(change, 2),
            change_percentage=pct,
        )

    return ComparisonResponse(
        income=_compare(cur["income"], prev["income"]),
        expense=_compare(cur["expense"], prev["expense"]),
    )
