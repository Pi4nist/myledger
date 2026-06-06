"""初始化系统预设分类（通过 Python 脚本执行）"""
from app.database import SessionLocal, init_db
# 需要导入所有模型以确保 relationship 正确解析
from app.models.user import User  # noqa: F401
from app.models.category import Category
from app.models.bill import Bill  # noqa: F401
from app.models.budget import Budget  # noqa: F401

PRESET_CATEGORIES = [
    # 支出
    {"name": "餐饮美食", "type": "expense", "icon": "🍽️", "color": "#EF4444", "sort_order": 1},
    {"name": "交通出行", "type": "expense", "icon": "🚗", "color": "#F97316", "sort_order": 2},
    {"name": "购物消费", "type": "expense", "icon": "🛒", "color": "#EAB308", "sort_order": 3},
    {"name": "住房物业", "type": "expense", "icon": "🏠", "color": "#22C55E", "sort_order": 4},
    {"name": "医疗健康", "type": "expense", "icon": "💊", "color": "#06B6D4", "sort_order": 5},
    {"name": "教育学习", "type": "expense", "icon": "📚", "color": "#3B82F6", "sort_order": 6},
    {"name": "休闲娱乐", "type": "expense", "icon": "🎮", "color": "#8B5CF6", "sort_order": 7},
    {"name": "通讯网络", "type": "expense", "icon": "📱", "color": "#EC4899", "sort_order": 8},
    {"name": "人情往来", "type": "expense", "icon": "🎁", "color": "#F43F5E", "sort_order": 9},
    {"name": "其他支出", "type": "expense", "icon": "📌", "color": "#6B7280", "sort_order": 10},
    # 收入
    {"name": "工资薪酬", "type": "income", "icon": "💰", "color": "#10B981", "sort_order": 1},
    {"name": "奖金分红", "type": "income", "icon": "🎉", "color": "#14B8A6", "sort_order": 2},
    {"name": "投资收益", "type": "income", "icon": "📈", "color": "#6366F1", "sort_order": 3},
    {"name": "兼职副业", "type": "income", "icon": "💼", "color": "#8B5CF6", "sort_order": 4},
    {"name": "退款报销", "type": "income", "icon": "💳", "color": "#06B6D4", "sort_order": 5},
    {"name": "其他收入", "type": "income", "icon": "📌", "color": "#6B7280", "sort_order": 6},
]


def init_preset_categories():
    """初始化系统预设分类（幂等操作）"""
    db = SessionLocal()
    try:
        existing = db.query(Category).filter(Category.is_preset == True).count()
        if existing > 0:
            print(f"预设分类已存在（{existing} 条），跳过初始化")
            return

        for cat_data in PRESET_CATEGORIES:
            category = Category(
                name=cat_data["name"],
                type=cat_data["type"],
                icon=cat_data["icon"],
                color=cat_data["color"],
                is_preset=True,
                user_id=None,
                sort_order=cat_data["sort_order"],
            )
            db.add(category)

        db.commit()
        print(f"已初始化 {len(PRESET_CATEGORIES)} 条预设分类")
    except Exception as e:
        db.rollback()
        print(f"初始化分类失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    init_preset_categories()
