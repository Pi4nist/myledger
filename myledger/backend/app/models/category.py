from typing import Optional
from sqlalchemy import String, Boolean, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    type: Mapped[str] = mapped_column(String(10), nullable=False)  # 'income' / 'expense'
    icon: Mapped[Optional[str]] = mapped_column(String(50), default=None)
    color: Mapped[Optional[str]] = mapped_column(String(7), default=None)
    is_preset: Mapped[bool] = mapped_column(Boolean, default=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=True, default=None
    )
    sort_order: Mapped[int] = mapped_column(default=0)

    # 关系
    user = relationship("User", back_populates="categories")
    bills = relationship("Bill", back_populates="category", lazy="dynamic")
