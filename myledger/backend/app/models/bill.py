from datetime import date, datetime
from typing import Optional
from sqlalchemy import String, Boolean, Integer, ForeignKey, Date, DateTime, func, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Bill(Base):
    __tablename__ = "bills"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey("categories.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(10), nullable=False)  # 'income' / 'expense'
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    bill_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    note: Mapped[Optional[str]] = mapped_column(String(200), default=None)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # 关系
    user = relationship("User", back_populates="bills")
    category = relationship("Category", back_populates="bills")
