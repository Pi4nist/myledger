from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/categories", tags=["分类"])


@router.get("", response_model=List[CategoryResponse])
def list_categories(
    type: Optional[str] = Query(None, description="income / expense"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取所有可用分类（系统预设 + 用户自定义）"""
    query = db.query(Category).filter(
        (Category.is_preset == True) | (Category.user_id == current_user.id)
    )
    if type:
        query = query.filter(Category.type == type)
    return query.order_by(Category.sort_order, Category.id).all()


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    req: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """创建自定义分类"""
    category = Category(
        name=req.name,
        type=req.type,
        icon=req.icon,
        color=req.color,
        is_preset=False,
        user_id=current_user.id,
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    req: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """编辑分类（仅限自定义分类）"""
    category = (
        db.query(Category)
        .filter(Category.id == category_id, Category.user_id == current_user.id, Category.is_preset == False)
        .first()
    )
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在或不可编辑")

    if req.name is not None:
        category.name = req.name
    if req.icon is not None:
        category.icon = req.icon
    if req.color is not None:
        category.color = req.color
    if req.sort_order is not None:
        category.sort_order = req.sort_order

    db.commit()
    db.refresh(category)
    return category


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除自定义分类"""
    category = (
        db.query(Category)
        .filter(Category.id == category_id, Category.user_id == current_user.id, Category.is_preset == False)
        .first()
    )
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在或不可删除")

    db.delete(category)
    db.commit()
    return {"message": "分类已删除"}
