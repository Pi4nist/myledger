import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.user import User
from app.models.bill import Bill
from app.models.category import Category
from app.schemas.bill import (
    BillCreate,
    BillUpdate,
    BillResponse,
    BillListResponse,
)
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/bills", tags=["账单"])


def _bill_to_response(bill: Bill) -> BillResponse:
    return BillResponse(
        id=bill.id,
        user_id=bill.user_id,
        category_id=bill.category_id,
        type=bill.type,
        amount=bill.amount,
        bill_date=bill.bill_date,
        note=bill.note,
        created_at=bill.created_at,
        updated_at=bill.updated_at,
        category_name=bill.category.name if bill.category else None,
        category_icon=bill.category.icon if bill.category else None,
        category_color=bill.category.color if bill.category else None,
    )


@router.get("", response_model=BillListResponse)
def list_bills(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[str] = Query(None, description="income / expense"),
    category_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    keyword: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """账单列表（分页 + 筛选）"""
    query = (
        db.query(Bill)
        .options(joinedload(Bill.category))
        .filter(Bill.user_id == current_user.id, Bill.is_deleted == False)
    )

    if type:
        query = query.filter(Bill.type == type)
    if category_id:
        query = query.filter(Bill.category_id == category_id)
    if start_date:
        query = query.filter(Bill.bill_date >= start_date)
    if end_date:
        query = query.filter(Bill.bill_date <= end_date)
    if keyword:
        query = query.filter(Bill.note.contains(keyword))

    total = query.count()
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    bills = (
        query.order_by(Bill.bill_date.desc(), Bill.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return BillListResponse(
        items=[_bill_to_response(b) for b in bills],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.post("", response_model=BillResponse, status_code=status.HTTP_201_CREATED)
def create_bill(
    req: BillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """新增账单"""
    # 验证分类存在
    category = db.query(Category).filter(Category.id == req.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")

    bill = Bill(
        user_id=current_user.id,
        category_id=req.category_id,
        type=req.type,
        amount=req.amount,
        bill_date=req.bill_date,
        note=req.note,
    )
    db.add(bill)
    db.commit()
    db.refresh(bill)
    # 重新查询以加载关系
    bill = db.query(Bill).options(joinedload(Bill.category)).filter(Bill.id == bill.id).first()
    return _bill_to_response(bill)


@router.get("/{bill_id}", response_model=BillResponse)
def get_bill(
    bill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """账单详情"""
    bill = (
        db.query(Bill)
        .options(joinedload(Bill.category))
        .filter(Bill.id == bill_id, Bill.user_id == current_user.id, Bill.is_deleted == False)
        .first()
    )
    if not bill:
        raise HTTPException(status_code=404, detail="账单不存在")
    return _bill_to_response(bill)


@router.put("/{bill_id}", response_model=BillResponse)
def update_bill(
    bill_id: int,
    req: BillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """编辑账单"""
    bill = (
        db.query(Bill)
        .filter(Bill.id == bill_id, Bill.user_id == current_user.id, Bill.is_deleted == False)
        .first()
    )
    if not bill:
        raise HTTPException(status_code=404, detail="账单不存在")

    if req.category_id is not None:
        bill.category_id = req.category_id
    if req.type is not None:
        bill.type = req.type
    if req.amount is not None:
        bill.amount = req.amount
    if req.bill_date is not None:
        bill.bill_date = req.bill_date
    if req.note is not None:
        bill.note = req.note

    db.commit()
    db.refresh(bill)
    bill = db.query(Bill).options(joinedload(Bill.category)).filter(Bill.id == bill.id).first()
    return _bill_to_response(bill)


@router.delete("/{bill_id}")
def delete_bill(
    bill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除账单（软删除）"""
    bill = (
        db.query(Bill)
        .filter(Bill.id == bill_id, Bill.user_id == current_user.id, Bill.is_deleted == False)
        .first()
    )
    if not bill:
        raise HTTPException(status_code=404, detail="账单不存在")

    bill.is_deleted = True
    db.commit()
    return {"message": "账单已删除"}
