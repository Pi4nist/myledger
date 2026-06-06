from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db, Base
# 确保所有模型在 init_db 之前被导入注册到 Base.metadata
from app.models import user, category, bill, budget  # noqa: F401
from app.routers import auth, users, bills, categories, analysis


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动时初始化数据库"""
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(bills.router)
app.include_router(categories.router)
app.include_router(analysis.router)

# 挂载前端静态文件（必须在 API 路由之后）
frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")


@app.get("/api/health")
def root():
    return {"name": settings.APP_NAME, "version": settings.APP_VERSION, "status": "running"}
